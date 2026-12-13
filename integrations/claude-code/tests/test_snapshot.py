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

    def git(self, *args):
        subprocess.run(['git', *args], cwd=self.root, check=True, capture_output=True)

    def commit_fixture(self):
        self.git('add', '--all')
        self.git('-c', 'user.name=Fixture', '-c', 'user.email=fixture@example.test',
                 'commit', '-qm', 'Initial fixture')

    def snapshot(self, *extra, revision=1, error=False, stdin=None):
        result = subprocess.run([sys.executable, '-I', self.script, 'payments', str(revision),
                                 '--production', 'src', '--test', 'tests', *extra],
                                cwd=self.root, capture_output=True, text=True, input=stdin)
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

    def test_scope_comparison_distinguishes_existing_and_new_work(self):
        for name in ('existing', 'mutated', 'deletion', 'index-only'):
            (self.root / name).write_text('committed')
        (self.root / '.gitignore').write_text('ignored\n')
        self.commit_fixture()
        for name in ('existing', 'mutated', 'index-only'):
            (self.root / name).write_text('dirty')
        self.git('add', 'index-only')
        (self.root / 'index-only').write_text('committed')
        (self.root / 'existing untracked').write_text('prior')
        (self.root / 'prior deletion').write_text('prior untracked')
        before = self.snapshot()['snapshot']
        args = ('--docs', 'notes')
        baseline = self.snapshot(*args, '--capture-baseline')
        with tempfile.TemporaryDirectory() as evidence:
            baseline_file = Path(evidence) / 'baseline.json'
            baseline_file.write_text(json.dumps(baseline))
            (self.root / 'notes').mkdir()
            (self.root / 'notes/guide.md').write_text('guide')
            report = self.snapshot(*args, '--baseline', baseline_file, '--against', before)
            self.assertEqual(report['status'], 'unchanged')
            self.assertEqual(report['scope_changes']['docs'], ['notes/guide.md'])

            self.file.write_text('staged production')
            self.git('add', 'src/a file')
            self.file.write_text('original')
            (self.root / 'tests').mkdir()
            (self.root / 'tests/check\nnew').write_text('new assertion')
            (self.root / 'mutated').write_text('changed after baseline')
            (self.root / 'deletion').unlink()
            (self.root / 'prior deletion').unlink()
            (self.root / 'new unrelated').write_text('new')
            (self.root / 'ignored').write_text('ignored')
            (self.root / 'index-only').write_text('second staged state')
            self.git('add', 'index-only')
            (self.root / 'index-only').write_text('committed')
            report = self.snapshot(*args, '--baseline', baseline_file, '--against', before)
        # A staged-only production edit is visible to inspection, not the candidate digest.
        self.assertEqual(report['status'], 'tests-changed')
        self.assertEqual(report['scope_changes'], {
            'production': ['src/a file'],
            'tests': ['tests/check\nnew'],
            'docs': ['notes/guide.md'],
            'pre-existing-unrelated': ['existing', 'existing untracked'],
            'out-of-scope': ['deletion', 'index-only', 'mutated', 'new unrelated', 'prior deletion'],
            'unknown': [],
        })

    def test_capture_unborn_repo_and_scope_comparison_leave_git_untouched(self):
        git_dir = self.root / '.git'

        def git_files():
            return {path.relative_to(git_dir): path.read_bytes() for path in git_dir.rglob('*')
                    if path.is_file()}

        before = git_files()
        baseline = self.snapshot('--capture-baseline')
        self.file.unlink()
        report = self.snapshot('--baseline', '-', stdin=json.dumps(baseline))
        self.assertEqual(report['scope_changes']['production'], ['src/a file'])
        self.assertEqual(git_files(), before)

    def test_rejects_invalid_or_mismatched_baselines_and_unsafe_scopes(self):
        self.commit_fixture()
        baseline = self.snapshot('--capture-baseline')
        encoded = json.dumps(baseline)
        for extra in (('--docs', 'notes'), ('--production', 'extra')):
            self.assertIn('does not match', self.snapshot(*extra, '--baseline', '-', stdin=encoded, error=True))
        self.assertIn('does not match', self.snapshot('--baseline', '-', stdin=encoded, revision=2, error=True))
        baseline['context']['worktree'] += '/other'
        self.assertIn('does not match', self.snapshot('--baseline', '-', stdin=json.dumps(baseline), error=True))
        self.file.write_text('new commit')
        self.commit_fixture()
        self.assertIn('does not match', self.snapshot('--baseline', '-', stdin=encoded, error=True))
        self.assertIn('invalid baseline', self.snapshot('--baseline', '-', stdin='{}', error=True))
        self.assertIn('duplicate baseline', self.snapshot('--baseline', '-',
                                                          stdin='{"paths": {}, "paths": {}}', error=True))
        baseline = self.snapshot('--capture-baseline')
        baseline['paths']['../outside'] = 'a' * 64
        self.assertIn('literal', self.snapshot('--baseline', '-', stdin=json.dumps(baseline), error=True))
        self.assertIn('overlapping', self.snapshot('--docs', 'src/docs', '--capture-baseline', error=True))
        self.assertIn('literal', self.snapshot('--docs', '.Git/config', error=True))
        (self.root / '.gitignore').write_text('ignored/\n:private/\n')
        for path in ('ignored/new', ':private/new'):
            self.assertIn('ignored scope', self.snapshot('--docs', path, '--capture-baseline', error=True))
        (self.root / 'link').symlink_to(self.src, target_is_directory=True)
        self.assertIn('symlink', self.snapshot('--docs', 'link/nonexistent', '--capture-baseline', error=True))

    def test_unsupported_unrelated_paths_are_unknown_not_attributed(self):
        hidden = self.root / 'hidden'
        hidden.write_text('committed')
        self.commit_fixture()
        self.git('update-index', '--assume-unchanged', 'hidden')
        baseline = self.snapshot('--capture-baseline')
        hidden.write_text('not visible to git status')
        (self.root / 'unrelated-link').symlink_to(self.file)
        report = self.snapshot('--baseline', '-', stdin=json.dumps(baseline))
        self.assertEqual(report['scope_changes']['unknown'], ['hidden', 'unrelated-link'])
        self.assertEqual(report['scope_changes']['out-of-scope'], [])
        self.git('update-index', '--assume-unchanged', 'src/a file')
        self.assertIn('unsupported path in scope', self.snapshot('--capture-baseline', error=True))

    def test_clean_scope_uses_head_and_not_a_per_file_inventory(self):
        self.commit_fixture()
        baseline = self.snapshot('--capture-baseline')
        self.assertEqual(baseline['paths'], {})
        self.file.write_text('new change')
        report = self.snapshot('--baseline', '-', stdin=json.dumps(baseline))
        self.assertEqual(report['scope_changes']['production'], ['src/a file'])

    def test_staged_deletion_is_visible_even_with_empty_scope_directory(self):
        self.commit_fixture()
        baseline = self.snapshot('--capture-baseline')
        self.git('rm', 'src/a file')
        self.src.mkdir(exist_ok=True)
        report = self.snapshot('--baseline', '-', stdin=json.dumps(baseline))
        self.assertEqual(report['scope_changes']['production'], ['src/a file'])

    def test_capture_refuses_external_clean_filters_without_running_them(self):
        (self.root / '.gitattributes').write_text('src/** filter=fixture\n')
        self.commit_fixture()
        self.git('config', 'filter.fixture.clean', 'touch filter-ran; cat')
        self.file.write_text('dirty')
        self.assertIn('external Git filter', self.snapshot('--capture-baseline', error=True))
        self.assertFalse((self.root / 'filter-ran').exists())
