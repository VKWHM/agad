"""Feed native hook events through the shipped commands in an isolated workspace."""
import hashlib
import json
import os
from pathlib import Path
import re
import shlex
import subprocess
import sys
import tempfile
import unittest


PLUGIN = Path(__file__).resolve().parents[1]


class AssignmentTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.env = {**os.environ, 'HOME': str(self.root), 'CLAUDE_PLUGIN_ROOT': str(PLUGIN)}
        self.env.pop('AGAD_PLAN_DIR', None)
        self.hooks = json.loads((PLUGIN / 'hooks/hooks.json').read_text())['hooks']
        self.role = 'agad:implementer'
        self.agent = 'worker1'
        self.plan = self.root / '.omc/plans'
        self.plan.mkdir(parents=True)
        self.current = self.plan / 'checkout.agad.json'
        self.contract = self.plan / 'checkout-r1.md'
        self.contract.write_text('R1: preserve the checkout outcome.\n')
        self.source = self.root / 'checkout.txt'
        self.source.write_text('initial')
        self.check = ['cat', 'checkout.txt']
        self.record = dict(change='checkout', revision=1, assignment='build1', state='active', risk='critical',
                           contract='.omc/plans/checkout-r1.md', authority='developer:1', planning='feasibility:1',
                           sha256=hashlib.sha256(self.contract.read_bytes()).hexdigest(),
                           grants={'implementer': dict(outcomes=['R1'], files=['checkout.txt'], checks=[self.check])})
        self.publish()

    def publish(self, **changes):
        self.record.update(changes)
        self.current.write_text(json.dumps(self.record))

    def hook(self, event, tool='', *, stop=None, **args):
        payload = dict(hook_event_name=event, session_id='session-1', cwd=str(self.root), agent_id=self.agent,
                       agent_type=self.role, tool_name=tool, tool_input=args)
        match = self.role if event == 'SubagentStart' else tool
        commands = [h['command'] for group in self.hooks[event] if re.search(group['matcher'], match)
                    for h in group['hooks']]
        self.assertEqual(len(commands), 1)
        result = subprocess.run(commands[0], shell=True, cwd=self.root, env=self.env, capture_output=True,
                                input=json.dumps(payload), text=True)
        self.assertEqual(result.returncode, 2 if stop else 0, result.stderr)
        self.assertEqual(result.stdout, '')  # no permission grant, including on success
        if stop:
            self.assertIn(stop, result.stderr)
        return result.returncode == 0

    def bind(self, **kwargs):
        self.hook('PostToolUse', 'Read', file_path=str(self.current), **kwargs)

    def write(self, path, text, stop=None):
        if self.hook('PreToolUse', 'Write', file_path=str(path), content=text, stop=stop):
            path.write_text(text)

    def bash(self, command, stop=None):
        if self.hook('PreToolUse', 'Bash', command=command, stop=stop):
            return subprocess.check_output(command, cwd=self.root, env=self.env, shell=True, text=True)

    def test_hold_revision_change_and_resume_are_distinct(self):
        self.hook('SubagentStart')
        self.write(self.source, 'unbound', 'read the full')
        self.bind()
        self.write(self.source, 'partial')
        self.hook('SubagentStart')
        self.write(self.source, 'bare resume', 'read the full')
        self.bind()
        self.assertEqual(self.bash('cat checkout.txt'), 'partial')
        self.publish(state='hold')
        self.write(self.source, 'pending', 'hold')
        self.bash('cat checkout.txt', 'hold')
        self.publish(state='active', revision=2, assignment='build2', authority='developer:2', planning='plan:2')
        self.write(self.source, 'stale', 'stale')
        self.bind(stop='fresh worker')
        self.assertEqual(self.source.read_text(), 'partial')
        self.agent = 'worker2'
        self.bind()
        self.write(self.source, 'reconciled')
        self.publish(state='closed')
        self.write(self.source, 'late submission', 'closed')
        self.assertEqual(self.source.read_text(), 'reconciled')

    def test_drift_missing_planning_and_partial_read(self):
        self.record.pop('planning')
        self.publish()
        self.bind(stop='planning')
        self.publish(planning='resolved:R1')
        self.bind(limit=1, stop='full assignment')
        self.write(self.source, 'unauthorized', 'read the full')
        self.bind()
        self.contract.write_text('R1 changed without reauthorization')
        self.write(self.source, 'drift', 'contract changed')
        self.assertEqual(self.source.read_text(), 'initial')

    def test_refuse_scope_expansion_and_shell_workarounds(self):
        self.bind()
        manifest = self.root / 'Cargo.toml'
        manifest.write_text('original')
        for path in (manifest, self.root / '.dev.vars.example', self.root / 'checkout.txt.bak', self.contract):
            self.write(path, 'unapproved', 'outside assigned files')
        self.bash('cat checkout.txt; echo overwrite > Cargo.toml', 'exact assigned')
        self.bash('cat checkout.txt --extra', 'exact assigned')
        self.bash('GIT_INDEX_FILE=alt git add -A', 'scratch indexes')
        self.source.unlink()
        self.source.symlink_to(manifest)
        self.write(self.source, 'indirect', 'symlink')
        self.assertEqual(manifest.read_text(), 'original')
        self.assertFalse((self.root / '.dev.vars.example').exists())

    def test_linked_or_overlapping_grants_never_bind(self):
        alias = self.root / 'alias'
        alias.hardlink_to(self.source)
        self.bind(stop='unlinked file')
        alias.unlink()
        self.record['grants']['documentation-steward'] = dict(outcomes=['R1'], files=['checkout.txt'], checks=[])
        self.publish()
        self.bind(stop='overlapping')
        self.write(self.source, 'collision', 'read the full')
        self.assertEqual(self.source.read_text(), 'initial')

    def test_separate_changes_and_verified_policy_can_continue(self):
        self.record.pop('planning')
        self.publish(risk='routine', authority='authorize_under_policy:policy1:evidence1')
        self.bind()
        other = self.plan / 'other.agad.json'
        other.write_text(json.dumps({**self.record, 'change': 'other', 'state': 'hold'}))
        self.write(self.source, 'continuing')
        self.assertEqual(self.source.read_text(), 'continuing')
        self.publish(authority='different-policy')
        self.write(self.source, 'silently rebound', 'stale')
        self.assertEqual(self.source.read_text(), 'continuing')

    def test_policy_test_partition_and_candidate_replacement(self):
        self.role = 'agad:test-engineer'
        self.publish(risk='routine', candidate='candidate1', review='clean:1',
                     grants={'test-engineer': dict(outcomes=['R1'], files=[], checks=[self.check]),
                             'test-worker': dict(outcomes=['R1'], files=['test.txt'], checks=[])})
        self.bind(stop='test_authority')
        self.publish(test_authority='authorize_tests_under_policy:policy1:evidence1')
        self.bind()
        self.assertEqual(self.bash('cat checkout.txt'), 'initial')
        test = self.root / 'test.txt'
        self.write(test, 'duplicate', 'outside assigned')
        self.hook('PreToolUse', 'Agent', subagent_type='agad:test-worker')
        self.agent, self.role = 'worker2', 'agad:test-worker'
        self.bind()
        self.write(test, 'independent')
        self.write(self.source, 'production', 'outside assigned')
        self.bash('cat checkout.txt', 'exact assigned')
        self.publish(candidate='candidate2')
        self.write(test, 'stale', 'stale')
        self.assertEqual(test.read_text(), 'independent')
        self.assertEqual(self.source.read_text(), 'initial')

    def test_planner_no_shell_even_on_missing_search_and_architect_limits(self):
        self.role = 'agad:test-planner'
        self.bash('find .', 'read-only')
        self.write(self.source, 'plan', 'read-only')
        self.hook('PreToolUse', 'Agent', subagent_type='agad:scout', stop='read-only')
        self.role = 'agad:architect'
        self.bash('git write-tree', 'scratch indexes')
        self.write(self.source, 'direct', 'planning records')
        self.hook('PreToolUse', 'Agent', subagent_type='agad:test-worker', stop='Test Engineer')
        self.write(self.plan / 'gate-log.md', 'developer decision')
        self.assertEqual((self.plan / 'gate-log.md').read_text(), 'developer decision')
        self.assertEqual(self.source.read_text(), 'initial')
        self.role = 'other:implementer'
        self.write(self.source, 'unrelated session')
        self.assertEqual(self.source.read_text(), 'unrelated session')

    def test_standalone_installed_hook_commands_in_path_with_spaces(self):
        target = self.root / 'local project'
        subprocess.run([PLUGIN / 'scripts/install.sh', 'project', target], check=True,
                       env=self.env, stdout=subprocess.DEVNULL)
        script = target / '.claude/scripts/agad_guard.py'
        self.hooks = json.loads(subprocess.check_output([sys.executable, '-I', script, '--settings'],
                                                       env=self.env, text=True))['hooks']
        self.role = 'implementer'
        self.hook('SubagentStart')
        self.bind()
        self.write(self.source, 'updated')
        self.assertEqual(self.bash(shlex.join(self.check)), 'updated')
        self.hook('SubagentStart')
        self.bash('cat checkout.txt', 'read the full')
