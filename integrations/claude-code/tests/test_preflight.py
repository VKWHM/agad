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
        self.file = self.root / 'current.json'
        self.load_example('accepted.toml')

    def load_example(self, filename):
        self.record = tomllib.loads((ROOT / 'examples' / filename).read_text())
        self.change = self.record['change_id']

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

    def assert_transition(self, count, event, before, after):
        output = self.check('transition', count=count, event=event)
        self.assertIn(f'{before} -> {after}; not applied', output)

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

    def test_documentation_policy_replays_all_three_gates(self):
        self.load_example('policy-accepted.toml')
        contract, _, _, testing, _, acceptance = self.record['events']

        self.assert_transition(0, contract, 'dialogue', 'authorized')
        self.check('implement', '1', '--outcome', 'R1', count=1)
        self.assert_transition(3, testing, 'reviewed', 'test_authorized')
        self.check('test', '1', 'prod-A', '--outcome', 'R1', count=4)
        self.check('accept', '1', 'prod-A', 'delivery-A', 'report-A', count=5)
        self.assert_transition(5, acceptance, 'tested', 'accepted')

    def test_policy_testing_requires_fresh_clean_independent_review(self):
        self.load_example('policy-accepted.toml')
        events = self.record['events']
        _, implementation, review, testing, _, _ = events
        events[4:] = [
            dict(type='request_repair', actor='architect', revision=1, candidate='prod-A',
                 reason='A link target changed', evidence='diff:link-target',
                 changes_business_semantics=False, outcomes=['R1']),
            {**implementation, 'candidate': 'prod-B', 'evidence': 'diff:link-restored'},
        ]
        testing = {**testing, 'candidate': 'prod-B', 'evidence': 'impact:prod-B'}
        self.check('transition', count=6, event=testing, stop='requires reviewed')
        self.check('transition', count=6, event=review, stop='Stale or missing candidate')

        events.append({**review, 'candidate': 'prod-B', 'evidence': 'review:prod-B', 'findings': [
            dict(id='F1', classification='risk', scenario='A relative link moved',
                 evidence='review:relative-link', impact='Readers could miss the target',
                 question='Is the target still reachable?', requirements=['R1']),
        ]})
        self.check('transition', count=7, event=testing, stop='aligned independent review with no findings')

        events[-1] = {**review, 'candidate': 'prod-B', 'evidence': 'review:prod-B:links-verified'}
        self.check('transition', count=7, event={**testing, 'candidate': 'prod-A'},
                   stop='Stale or missing candidate')
        self.assert_transition(7, testing, 'reviewed', 'test_authorized')
        events.append(testing)
        self.check('test', '1', 'prod-A', '--outcome', 'R1', count=8, stop='Stale candidate')
        self.check('test', '1', 'prod-B', '--outcome', 'R1', count=8)

    def test_policy_acceptance_rejects_stale_or_incomplete_evidence(self):
        self.load_example('policy-accepted.toml')
        events = self.record['events']
        report, acceptance = events[4:]
        for field in ('delivery', 'report'):
            with self.subTest(field=field):
                self.check('transition', count=5, event={**acceptance, field: 'old'},
                           stop='current tested delivery/report')
        self.check('transition', count=5, event={**acceptance, 'equivalence_evidence': ''},
                   stop='non-semantic equivalence evidence')
        self.check('transition', count=4, event={**report, 'checks': []},
                   stop='every mandatory check to pass')

        events[4:] = [
            dict(type='approve_test_gap', actor='developer', revision=1, candidate='prod-A',
                 decision='human:gap', source='dialogue:gap', outcomes=['R1'],
                 reason='Link checker cannot reach a target', impact='Unverified target',
                 revisit='Once the target is reachable'),
            {**report, 'covered': [], 'gaps': {'R1': {'developer_decision': 'human:gap'}}},
        ]
        self.check('transition', count=6, event=acceptance, stop='full coverage without gaps')

    def test_critical_policy_gates_require_developer(self):
        self.load_example('policy-accepted.toml')
        self.record['contracts'][0]['risk'] = 'critical'
        events = self.record['events']
        contract, _, _, testing, _, _ = events
        self.check('transition', count=0, event=contract, stop='Critical, protected or architectural')
        events[0] = dict(type='approve_contract', actor='developer', revision=1,
                         decision='human:critical', source='dialogue:critical',
                         presented_by='architect', teach_back=contract['teach_back'])
        self.check('transition', count=3, event=testing, stop='Critical, protected or architectural')

    def test_revised_contract_requires_developer(self):
        self.load_example('policy-accepted.toml')
        first = self.record['events'][0]
        self.record['contracts'].append({**self.record['contracts'][0], 'revision': 2})
        self.record['events'][1:] = [dict(type='revise', actor='architect', reason='Clarify wording scope')]
        self.check('transition', count=2, event={**first, 'revision': 2},
                   stop='Revised/resumed contract requires Developer')
        self.assert_transition(2, dict(type='approve_contract', actor='developer', revision=2,
                                       decision='human:revision', source='dialogue:revision',
                                       presented_by='architect', teach_back=first['teach_back']),
                               'dialogue', 'authorized')

    def test_noncritical_domain_policy_authorizes_testing_only(self):
        self.load_example('policy-accepted.toml')
        contract = self.record['contracts'][0]
        contract.update(risk='standard', change_type='business', intent='Order catalog results by name',
                        rationale='Developer confirmed a predictable catalog order',
                        vocabulary={'catalog': 'Browsable product list'},
                        architecture=['Keep sorting in the catalog module'], required_checks=['catalog'])
        contract['requirements'][0].update(kind='confirmed', statement='List products by name',
                                            source='dialogue:catalog')
        paths = ['src/catalog.py', 'tests/test_catalog.py']
        checks = {'catalog': ['python3', '-m', 'unittest', 'tests.test_catalog']}
        contract['policy_assessment'].update(category='domain', paths=paths, checks=checks,
                                               evidence='scope:catalog', preserves_behavior=False)
        self.record['policy']['rules'] = {
            'domain': dict(paths=paths, checks=checks, contract=False, testing=True, acceptance=False),
        }

        events = self.record['events']
        proposal, implementation, review, testing, report, acceptance = events
        self.check('transition', count=0, event=proposal, stop='Policy does not authorize this gate')
        events[0] = dict(type='approve_contract', actor='developer', revision=1,
                         decision='human:catalog', source='dialogue:catalog',
                         presented_by='architect', teach_back='List products by name')
        implementation['evidence'] = 'diff:catalog'
        review['evidence'] = 'review:catalog'
        testing.update(evidence='impact:catalog', preserves_behavior=False)
        report.update(evidence='verification:catalog',
                      checks=[dict(id='catalog', status='pass', evidence='output:catalog')])
        self.assert_transition(3, testing, 'reviewed', 'test_authorized')
        self.check('test', '1', 'prod-A', '--outcome', 'R1', count=4)
        self.check('transition', count=5, event=acceptance, stop='Policy does not authorize this gate')
        human_acceptance = dict(type='accept', actor='developer', revision=1, candidate='prod-A',
                                decision='human:catalog-delivery', source='dialogue:catalog-delivery',
                                delivery='delivery-A', report='report-A')
        self.check('transition', count=5, event=human_acceptance, stop='Human code review required')
        self.assert_transition(5, {**human_acceptance, 'code_review': 'review:catalog-diff'},
                               'tested', 'accepted')

    def test_global_install_replays_toml_without_using_project_code(self):
        self.script.unlink()
        subprocess.run([INSTALL, 'global'], env=self.env, check=True, stdout=subprocess.DEVNULL)
        (self.root / 'validate.py').write_text('raise RuntimeError("project code")')
        self.check('test', '2', 'production-B', '--outcome', 'R1', '--record',
                   ROOT / 'examples/accepted.toml', stop='found accepted')
