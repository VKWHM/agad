import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SCRIPTS = Path(__file__).resolve().parents[1] / 'scripts'


class SnapshotTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        subprocess.run(['git', 'init', '-q'], cwd=self.root, check=True)
        subprocess.run(['bash', SCRIPTS / 'install.sh', 'project', self.root],
                       cwd=self.root, check=True, stdout=subprocess.DEVNULL)
        self.script = self.root / '.claude/scripts/agad_snapshot.py'
        self.src = self.root / 'src'
        self.src.mkdir()
        self.file = self.src / 'a file'
        self.file.write_text('original')
        subprocess.run(['git', 'update-index', '--add', 'src/a file'], cwd=self.root, check=True)

    def snapshot(self, *extra, revision=1, error=False):
        result = subprocess.run([sys.executable, '-I', self.script, 'payments', str(revision),
                                 '--production', 'src', '--test', 'tests', *extra],
                                cwd=self.root, capture_output=True, text=True)
        if error:
            self.assertNotEqual(result.returncode, 0)
            self.assertFalse(result.stdout)
            return result.stderr
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def test_worktree_not_index_and_test_only_drift(self):
        index = self.root / '.git/index'
        before = index.read_bytes()
        baseline = self.snapshot()['snapshot']
        (self.root / 'other').write_text('unrelated')
        self.assertEqual(self.snapshot('--against', baseline)['status'], 'unchanged')
        (self.root / 'tests').mkdir()
        (self.root / 'tests/new').write_text('assertion')
        delivery = self.snapshot('--checkpoint', 'report', '--against', baseline)
        self.assertEqual(delivery['status'], 'tests-changed')
        self.assertEqual(delivery['snapshot'].split(':')[0], baseline.split(':')[0])
        self.file.write_text('unstaged')
        self.assertEqual(self.snapshot('--against', delivery['snapshot'])['status'], 'candidate-changed')
        self.assertEqual(index.read_bytes(), before)

    def test_revision_mode_new_file_and_deletion_invalidate_candidate(self):
        baseline = self.snapshot()['snapshot']
        self.assertEqual(self.snapshot('--against', baseline, revision=2)['status'], 'candidate-changed')
        self.file.chmod(0o755)
        self.assertEqual(self.snapshot('--against', baseline)['status'], 'candidate-changed')
        self.file.chmod(0o644)
        new = self.src / 'new'
        new.write_text('new')
        self.assertEqual(self.snapshot('--against', baseline)['status'], 'candidate-changed')
        new.unlink()
        self.file.unlink()
        self.assertEqual(self.snapshot('--against', baseline)['status'], 'candidate-changed')

    def test_rejects_ambiguous_scope_and_symlinks(self):
        self.assertIn('overlapping', self.snapshot('--test', 'src/nested', error=True))
        self.assertIn('literal', self.snapshot('--test', '../outside', error=True))
        self.assertIn('SHA-256', self.snapshot('--against', 'bad', error=True))
        (self.src / 'link').symlink_to(self.file)
        self.assertIn('not a regular', self.snapshot(error=True))
