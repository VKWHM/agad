import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import tomllib
import unittest


ROOT = Path(__file__).resolve().parents[3]
INSTALL = ROOT / 'integrations/claude-code/scripts/install.sh'
CHECKER = ROOT / 'tools/validate.py'


class PreflightTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.env = {**os.environ, 'HOME': temp.name, 'AGAD_REFERENCE_CHECKER': str(CHECKER)}
        subprocess.run([INSTALL, 'project', self.root], check=True, stdout=subprocess.DEVNULL, env=self.env)
        self.script = self.root / '.claude/scripts/agad_preflight.py'
        self.record = tomllib.loads((ROOT / 'examples/accepted.toml').read_text())
        self.change = self.record['change_id']
        self.file = self.root / 'current.json'

    def check(self, action, *args, count=None, event=None, stop=None):
        argv = [sys.executable, '-I', self.script, action, self.change, *args]
        if count is not None:
            self.file.write_text(json.dumps({**self.record, 'events': self.record['events'][:count]}))
            before = self.file.read_bytes()
            argv.extend(['--record', self.file])
        result = subprocess.run(argv, cwd=self.root, env=self.env, text=True, input=json.dumps(event), capture_output=True)
        if count is not None:
            self.assertEqual(self.file.read_bytes(), before)
        if stop:
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(stop, result.stderr)
            self.assertEqual(result.stdout, '')
        else:
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn('not approval', result.stdout)
        return result.stdout

    def test_conversational_waiver_never_approves(self):
        del self.env['AGAD_REFERENCE_CHECKER']
        yes = ['--no-business-change', '--no-architecture-change']
        for risk, kind in [('critical', 'technical'), ('trivial', 'business'), ('routine', 'technical')]:
            self.check('waiver', '2', 'C', '--risk', risk, '--change-type', kind, *yes, stop='independent review')
        brief = ['2', 'C', '--risk', 'trivial', '--change-type', 'technical']
        for flag in yes:
            self.check('waiver', *brief, flag, stop='independent review')
        self.assertIn('no waiver granted', self.check('waiver', *brief, *yes))
        self.check('implement', '2', '--outcome', 'R1', count=1, stop='AGAD_REFERENCE_CHECKER')

    def test_candidate_waiver_cannot_override_record(self):
        args = ['--no-business-change', '--no-architecture-change']
        self.check('waiver', '2', 'production-B', *args, count=2, stop='independent review')
        self.check('waiver', '2', 'production-B', *args, '--risk', 'trivial', count=2, stop='override')
        self.record['contracts'][0].update(risk='trivial', change_type='technical')
        self.check('waiver', '2', 'production-B', *args, count=2)
        self.check('waiver', '2', 'production-C', *args, count=2, stop='Stale candidate')

    def test_implementation_and_repair_scope(self):
        self.check('implement', '2', '--outcome', 'R1', count=0, stop='dialogue')
        self.check('implement', '2', '--outcome', 'R1', count=1)
        self.check('implement', '2', '--outcome', 'R1', '--outcome', 'pending', count=1, stop='pending')
        self.record['events'][2] = dict(type='request_repair', actor='architect', revision=2,
                                        candidate='production-B', reason='Duplicate effect', evidence='repro:1',
                                        changes_business_semantics=False, outcomes=['R3'])
        self.check('implement', '2', '--outcome', 'R1', count=3, stop='outside current assignment')
        self.check('implement', '2', '--outcome', 'R3', count=3)
        self.record['contracts'][0]['requirements'][0]['kind'] = 'unknown'
        self.check('implement', '2', '--outcome', 'R1', count=1, stop='unknown')

    def test_only_dispositioned_authorized_current_candidate_can_test(self):
        args = ['2', 'production-B', '--outcome', 'R1']
        self.check('test', *args, count=3, stop='reviewed')
        self.check('test', *args, count=4)
        self.check('test', '1', *args[1:], count=4, stop='Stale revision')
        self.check('test', '2', 'old', '--outcome', 'R1', count=4, stop='Stale candidate')
        approval = self.record['events'][3]
        self.assertIn('reviewed -> test_authorized', self.check('transition', event=approval, count=3))
        self.check('transition', event={**approval, 'dispositions': {}}, count=3, stop='disposition')
        self.check('transition', event=approval, count=2, stop='requires reviewed')

    def test_formal_block_and_delivery_drift(self):
        report = self.record['events'][4]
        args = ['2', 'production-B', report['delivery'], report['report']]
        self.check('accept', *args, count=5)
        self.check('accept', *args[:2], 'old', args[-1], count=5, stop='Stale delivery')
        self.check('accept', *args[:3], 'old', count=5, stop='Stale delivery')
        report.update(status='blocked', reason='Missing evidence', owner='developer', next_action='Supply')
        self.check('accept', *args, count=5, stop='blocked')
        self.check('test', *args[:2], '--outcome', 'R1', count=5, stop='blocked')

    def test_global_install_replays_toml_without_using_project_code(self):
        self.script.unlink()
        subprocess.run([INSTALL, 'global'], env=self.env, check=True, stdout=subprocess.DEVNULL)
        (self.root / 'validate.py').write_text('raise RuntimeError("project code")')
        self.check('test', '2', 'production-B', '--outcome', 'R1', '--record',
                   ROOT / 'examples/accepted.toml', stop='found accepted')
