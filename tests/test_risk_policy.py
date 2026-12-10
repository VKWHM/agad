import copy
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
from validate import validate, GovernanceError
from evaluate_approvals import summarize


class PolicyTests(unittest.TestCase):
    def setUp(self):
        self.record = json.loads((ROOT / 'examples/policy-accepted.json').read_text())
        self.contract = self.record['contracts'][0]
        self.policy = self.record['policy']
        self.events = self.record['events']

    def rejects(self):
        with self.assertRaises(GovernanceError):
            validate(self.record)

    def test_standing_authority(self):
        self.assertEqual(validate(self.record), 'accepted')
        self.contract['policy_assessment']['category'] = 'mechanical'
        self.contract['risk'] = 'routine'
        self.policy['rules']['mechanical'] = self.policy['rules'].pop('documentation')
        self.assertEqual(validate(self.record), 'accepted')

    def test_no_matching_policy(self):
        del self.record['policy']
        self.rejects()

    def test_policy_is_not_human_approval(self):
        self.events[0]['actor'] = 'developer'
        self.rejects()

    def test_wrong_policy_id(self):
        self.events[3]['policy_id'] = 'another-policy'
        self.rejects()

    def test_policy_gate_disabled(self):
        self.policy['rules']['documentation']['acceptance'] = False
        self.rejects()

    def test_critical_never_eligible(self):
        self.contract['risk'] = 'critical'
        self.rejects()

    def test_protected_paths(self):
        self.policy['protected_paths'].append('README.md')
        self.rejects()

    def test_governance_path_not_eligible(self):
        self.policy['protected_paths'].remove('AGENTS.md')
        self.policy['rules']['documentation']['paths'] = ['AGENTS.md']
        self.contract['policy_assessment']['paths'] = ['AGENTS.md']
        self.rejects()

    def test_unapproved_path(self):
        self.contract['policy_assessment']['paths'].append('elsewhere.md')
        self.rejects()

    def test_changed_command(self):
        self.contract['policy_assessment']['checks']['docs'] = ['true']
        self.rejects()

    def test_new_business_meaning_cannot_use_standing_contract(self):
        self.contract['requirements'][0]['kind'] = 'confirmed'
        self.rejects()

    def test_architecture_requires_developer(self):
        self.contract['policy_assessment']['architecture_change'] = True
        self.rejects()

    def test_reassessment_required(self):
        del self.events[3]['protected_impact']
        self.rejects()

    def test_candidate_protected_impact_escalates(self):
        self.events[3]['protected_impact'] = True
        self.rejects()

    def test_policy_cannot_skip_review(self):
        del self.events[2]
        self.rejects()

    def test_policy_cannot_disposition_findings(self):
        self.events[2]['findings'] = [{
            'id': 'F1', 'classification': 'risk', 'scenario': 'risk',
            'evidence': 'evidence', 'impact': 'impact', 'question': 'question',
            'requirements': [],
        }]
        self.rejects()

    def test_policy_cannot_replace_review_with_human_waiver(self):
        self.events[2] = {
            'type': 'waive_business_review', 'actor': 'developer',
            'decision': 'waive', 'source': 'dialogue', 'revision': 1,
            'candidate': 'prod-A', 'presented_by': 'architect', 'reason': 'trivial',
            'no_business_change': True, 'no_architecture_change': True,
        }
        self.rejects()

    def test_failed_checks_and_missing_coverage_block_acceptance(self):
        self.events[4]['checks'][0]['status'] = 'fail'
        self.rejects()
        self.events[4]['checks'][0]['status'] = 'pass'
        self.events[4]['covered'] = []
        self.rejects()

    def test_human_gap_cannot_enable_auto_accept(self):
        self.events.insert(4, {
            'type': 'approve_test_gap', 'actor': 'developer', 'revision': 1,
            'candidate': 'prod-A', 'decision': 'gap', 'source': 'dialogue',
            'outcomes': ['R1'], 'reason': 'fixture', 'impact': 'missing', 'revisit': 'fixture restored',
        })
        self.events[5]['covered'] = []
        self.events[5]['gaps'] = {'R1': {'developer_decision': 'gap'}}
        self.rejects()

    def test_acceptance_requires_fresh_delivery_and_equivalence(self):
        self.events[-1]['delivery'] = 'old'
        self.rejects()
        self.events[-1]['delivery'] = 'delivery-A'
        del self.events[-1]['equivalence_evidence']
        self.rejects()

    def test_repair_reapplies_policy_but_not_old_evidence(self):
        old = self.events[:4]
        repair = {'type':'request_repair', 'actor':'architect', 'revision':1,
                  'candidate':'prod-A', 'reason':'format defect',
                  'changes_business_semantics':False, 'outcomes':['R1'], 'evidence':'defect'}
        new = copy.deepcopy(self.events[1:])
        for e in new:
            e['candidate'] = 'prod-B'
        self.record['events'] = old + [repair] + new
        self.assertEqual(validate(self.record), 'accepted')
        new[1]['candidate'] = 'prod-A'
        self.rejects()

    def test_revision_requires_human(self):
        repeat = copy.deepcopy(self.events[0])
        self.record['events'] = self.events[:1] + [{
            'type': 'revise', 'actor': 'architect', 'reason': 'scope change'
        }, repeat]
        self.rejects()

    def test_domain_only_testing_is_eligible(self):
        self.contract['risk'] = 'standard'
        self.contract['change_type'] = 'business'
        self.contract['requirements'][0]['kind'] = 'confirmed'
        self.contract['policy_assessment']['category'] = 'domain'
        rule = self.policy['rules'].pop('documentation')
        rule['contract'] = rule['acceptance'] = False
        self.policy['rules']['domain'] = rule
        self.events[0] = {
            'type': 'approve_contract', 'actor': 'developer', 'revision': 1,
            'decision': 'human-1', 'source': 'dialogue:1', 'presented_by': 'architect',
            'teach_back': 'approved new behavior'
        }
        self.events[-1] = {
            'type': 'accept', 'actor': 'developer', 'revision': 1, 'candidate': 'prod-A',
            'decision': 'human-2', 'source': 'dialogue:2', 'delivery': 'delivery-A',
            'report': 'report-A', 'code_review': 'human:diff'
        }
        self.assertEqual(validate(self.record), 'accepted')
        rule['acceptance'] = True
        self.rejects()

    def test_noncritical_technical_testing_only(self):
        self.contract['risk'] = 'standard'
        self.contract['policy_assessment']['category'] = 'technical'
        self.contract['policy_assessment']['preserves_behavior'] = False
        rule = self.policy['rules'].pop('documentation')
        rule['contract'] = rule['acceptance'] = False
        self.policy['rules']['technical'] = rule
        self.events[0] = {
            'type': 'approve_contract', 'actor': 'developer', 'revision': 1,
            'decision': 'human-1', 'source': 'dialogue:1', 'presented_by': 'architect',
            'teach_back': 'approved noncritical technical behavior'
        }
        self.events[3]['preserves_behavior'] = False
        self.record['events'] = self.events[:5]
        self.assertEqual(validate(self.record), 'tested')
        self.record['events'].append(self.events[-1])
        self.rejects()

    def test_metrics_unknown_is_not_zero(self):
        group = summarize([self.record])['trivial']
        self.assertEqual(group['human_checkpoint_decisions'], 0)
        self.assertEqual(group['policy_applications'], 3)
        self.assertIsNone(group['escaped_defects'])
        self.assertIsNone(group['measured_approval_wait_ms'])
        group = summarize([self.record], {'format-readme': {
            'escaped_defects': 1, 'reverts': 0, 'risk_misclassifications': 1,
        }})['trivial']
        self.assertEqual(group['escaped_defects'], 1)
        self.assertEqual(group['observed_outcomes'], 1)


if __name__ == '__main__':
    unittest.main()
