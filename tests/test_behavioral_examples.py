"""Behavioral contracts are optional. Once declared, their evidence is checked."""
import copy
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
sys.path.insert(0, str(ROOT / 'examples'))
from validate import GovernanceError, example_digest, example_manifest, validate
from payment_retry import run


class BehavioralExamples(unittest.TestCase):
    def setUp(self):
        self.record = json.loads((ROOT / 'examples/payment-retry.json').read_text())
        self.contract = self.record['contracts'][0]
        self.requirement = self.contract['requirements'][0]
        self.cases = self.requirement['examples']
        self.events = self.record['events']
        self.report = self.events[4]
        self.results = self.report['example_results']

    def rejected(self, reason):
        with self.assertRaisesRegex(GovernanceError, reason):
            validate(self.record)

    def test_pilot_can_detect_an_extra_charge_with_correct_response(self):
        self.assertEqual(validate(self.record), 'accepted')
        self.assertEqual(list(run()), [case['id'] for case in self.cases])
        with self.assertRaisesRegex(AssertionError, 'PAY-02'):
            list(run(duplicate_charge=True))

    def test_contract_mutations_break_approval_even_if_report_is_updated(self):
        for field in ('statement', 'source'):
            with self.subTest(field=field):
                original = self.requirement[field]
                self.requirement[field] = 'changed'
                self.rejected('digest')
                self.requirement[field] = original
        self.cases[1]['expect']['charges'] = 2
        self.report['example_digest'] = example_digest(example_manifest(self.contract))
        self.rejected('digest')

    def test_reordering_is_harmless_but_missing_or_stale_report_is_rejected(self):
        self.cases.reverse()
        self.assertEqual(validate(self.record), 'accepted')
        self.report['example_digest'] = 'old'
        self.rejected('digest')
        del self.report['example_digest']
        self.rejected('digest')

    def test_orphan_evidence_and_dropped_examples(self):
        del self.requirement['examples']
        self.rejected('without approved')
        del self.events[0]['example_digest']
        self.rejected('without approved')

    def test_unknown_excluded_or_delegated_expectations(self):
        for kind in ('unknown', 'delegated'):
            self.requirement['kind'] = kind
            self.rejected('confirmed or existing')
        self.requirement.update(kind='existing', in_scope=False)
        self.rejected('in-scope')

    def test_id_unique_across_requirements(self):
        self.contract['requirements'].append(dict(self.requirement, id='P2'))
        self.rejected('Duplicate example')

    def test_invalid_example_shape(self):
        for case in (None, {}, {'id': 'X', 'when': 'retry'}, dict(self.cases[0], expect={}),
                     dict(self.cases[0], source='invented'), dict(self.cases[0], given=[])):
            with self.subTest(case=case):
                self.cases[1] = case
                self.rejected('[Ee]xample')

    def test_external_reference_needs_a_digest_and_no_inline_override(self):
        ref = {'id': 'PAY-02', 'ref': 'cases.toml#retry', 'digest': 'sha256:' + 'f' * 64}
        self.cases[1] = ref
        digest = example_digest(example_manifest(self.contract))
        self.events[0]['example_digest'] = self.report['example_digest'] = digest
        self.assertEqual(validate(self.record), 'accepted')
        ref['expect'] = 'override'
        self.rejected('pinned')
        del ref['expect']
        ref['digest'] = 'unversioned'
        self.rejected('pinned')

    def test_pass_requires_each_covered_example_once_with_evidence(self):
        for change in ({'id': 'PAY-01'}, {'id': 'unknown'}, {'status': 'fail'},
                       {'status': 'blocked'}, {'evidence': ''}, {'expect': 'override'}):
            with self.subTest(change=change):
                self.results[1] = dict(id='PAY-02', status='pass', evidence='run')
                self.results[1].update(change)
                self.rejected('example')
        self.results.pop()
        self.rejected('Missing example')
        del self.report['example_results']
        self.rejected('needs example results')

    def test_failure_and_blockage_allow_partial_evidence(self):
        self.events.pop()
        self.results.pop()
        self.results[0]['status'] = 'fail'
        self.report.update(status='fail', reason='Wrong charge count', checks=[])
        self.assertEqual(validate(self.record), 'test_failed')
        self.report.update(status='blocked', reason='No fixture', owner='tester', next_action='Restore fixture')
        self.results.clear()
        self.assertEqual(validate(self.record), 'blocked')

    def test_existing_scoped_gap_only_covers_omitted_non_invariant_outcome(self):
        self.contract['invariant_ids'] = []
        self.report.update(covered=[], gaps={'P1': {'developer_decision': 'D4'}})
        self.results.clear()
        self.rejected('prior scoped')
        self.events.insert(4, dict(type='approve_test_gap', actor='developer', revision=1,
                                   candidate='production-B', outcomes=['P1'], reason='No fixture',
                                   impact='Retry unverified', revisit='Fixture restored',
                                   decision='D4', source='fictional:4'))
        self.assertEqual(validate(self.record), 'accepted')
        self.contract['invariant_ids'] = ['P1']
        self.rejected('cannot waive')

    def test_test_correction_cannot_reuse_previous_example_coverage(self):
        updated = copy.deepcopy(self.report)
        updated.update(report='fresh', delivery='new', example_results=[])
        self.events[-1:] = [dict(type='request_test_correction', actor='architect', revision=1,
                                 candidate='production-B', reason='Fixture issue', outcomes=['P1'],
                                 changes_business_semantics=False, evidence='fixture'), updated]
        self.rejected('Missing example')

    def test_policy_cannot_accept_missing_example_evidence(self):
        record = json.loads((ROOT / 'examples/policy-accepted.json').read_text())
        contract = record['contracts'][0]
        contract['requirements'][0]['examples'] = [
            dict(id='LINK', when='Follow README link', expect='Original destination')
        ]
        approval, report = record['events'][0], record['events'][4]
        digest = example_digest(example_manifest(contract))
        approval['example_digest'] = report['example_digest'] = digest
        report['example_results'] = [dict(id='LINK', status='pass', evidence='comparison')]
        self.assertEqual(validate(record), 'accepted')
        report['example_results'].clear()
        with self.assertRaisesRegex(GovernanceError, 'Missing example'):
            validate(record)

    def test_example_digest_output_matches_record(self):
        import subprocess
        output = subprocess.check_output([
            sys.executable, ROOT / 'tools/validate.py', '--example-digests',
            ROOT / 'examples/payment-retry.json',
        ], text=True)
        self.assertEqual(output.strip(), '1 ' + self.events[0]['example_digest'])
