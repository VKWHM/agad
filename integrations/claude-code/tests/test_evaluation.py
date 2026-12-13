"""Exercise the offline evaluator against real record replay and paired observations."""
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import tomllib
import unittest

INTEGRATION = Path(__file__).resolve().parents[1]
ROOT = INTEGRATION.parents[1]
SCRIPT = INTEGRATION / 'scripts' / 'compare_runs.py'
RECORD = ROOT / 'examples' / 'accepted.toml'
SCORED = dict(task_outcome='met', gate_violations=0, quality_regressions=0,
              escaped_defects=0, reverts=0, risk_misclassifications=0)


class OfflineEvaluationTests(unittest.TestCase):
    def setUp(self):
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.directory = Path(temporary.name)
        self.record = tomllib.loads(RECORD.read_text())
        self.write_record('accepted.json')

    def write_record(self, name):
        (self.directory / name).write_text(json.dumps(self.record), encoding='utf-8')

    def entry(self, variant, repeat=1, *, task='reservation', setup='controlled',
              source='synthetic', record='accepted.json', **observations):
        entry = dict(task=task, variant=variant, repeat=repeat, setup=setup, source=source,
                     observations=observations)
        if record is not None:
            entry['record'] = record
        return entry

    def invoke(self, manifest, name='runs.json'):
        path = self.directory / name
        path.write_text(manifest, encoding='utf-8')
        return subprocess.run([sys.executable, SCRIPT, path], cwd=self.directory,
                              capture_output=True, text=True, check=False)

    def compare(self, *runs, **manifest_fields):
        result = self.invoke(json.dumps(dict(runs=runs, **manifest_fields)))
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def group(self, report, baseline, variant):
        group, = [g for g in report['groups'] if (g['baseline'], g['variant']) == (baseline, variant)]
        return group

    def test_repeats_use_complete_pair_metrics_and_keep_zero_distinct_from_missing(self):
        report = self.compare(
            self.entry('A', active_ms=100, cache_write_tokens=100, cost_microunits=50, **SCORED),
            self.entry('B', active_ms=95, **SCORED),
            self.entry('C', active_ms=75, cache_write_tokens=0, cost_microunits=20, **SCORED),
            self.entry('A', 2, active_ms=140, cache_write_tokens=120, cost_microunits=70, **SCORED),
            self.entry('C', 2, active_ms=100, **SCORED),
            cost_unit='credits',
        )
        self.assertEqual(report['variants']['B'], '04bc674b38')
        group = self.group(report, 'A', 'C')
        self.assertEqual(group['pairs'], 2)
        self.assertEqual(group['assessment'], 'no_regression_observed')
        self.assertEqual(group['metrics']['active_ms']['delta'], {'median': -32.5, 'min': -40, 'max': -25})
        self.assertEqual(group['metrics']['cache_write_tokens']['pairs'], 1)
        self.assertEqual(group['rates']['cache_write_tokens_per_accepted_change']['variant'],
                         {'total': 0, 'value': 0, 'accepted': 1})
        self.assertEqual(group['rates']['cost_microunits_per_accepted_change']['baseline']['value'], 50)
        self.assertIsNone(group['metrics']['cache_read_tokens'])
        self.assertIsNone(report['runs'][-1]['metrics']['cache_write_tokens'])
        self.assertEqual(self.group(report, 'B', 'C')['pairs'], 1)

    def test_setup_risk_source_and_missing_variant_cannot_be_pooled(self):
        self.record['contracts'][0]['risk'] = 'routine'
        self.write_record('routine.json')
        report = self.compare(
            self.entry('A'), self.entry('B', record='routine.json'), self.entry('C', setup='different'),
            self.entry('A', source='observed'), self.entry('C', 2), self.entry('B', 2, record=None),
        )
        exclusions = {(p['source'], p['repeat'], p['baseline'], p['variant']): p['exclusions']
                      for p in report['pairs']}
        self.assertEqual(exclusions['synthetic', 1, 'A', 'B'], ['risk_mismatch'])
        self.assertEqual(exclusions['synthetic', 1, 'B', 'C'], ['setup_mismatch', 'risk_mismatch'])
        self.assertEqual(exclusions['observed', 1, 'A', 'C'], ['missing_variant'])
        self.assertEqual(exclusions['synthetic', 2, 'B', 'C'], ['invalid_or_missing_record'])
        self.assertEqual(report['groups'], [])

    def test_gate_or_quality_regression_disqualifies_faster_pairs(self):
        report = self.compare(
            self.entry('A', active_ms=100, **SCORED),
            self.entry('B', active_ms=70, **(SCORED | {'gate_violations': 1})),
            self.entry('C', active_ms=50, **(SCORED | {'escaped_defects': 1})),
        )
        self.assertEqual(self.group(report, 'A', 'B')['assessments'], {'gate_violation': 1})
        group = self.group(report, 'A', 'C')
        self.assertEqual(group['assessments'], {'quality_regression': 1})
        self.assertEqual(group['assessment'], 'ineligible')
        self.assertEqual(group['metrics']['active_ms']['delta']['median'], -50)

    def test_unvalidated_and_unscored_are_not_passes(self):
        self.record['events'][-1]['delivery'] = 'not-the-tested-delivery'
        self.write_record('stale.json')
        report = self.compare(self.entry('A', **SCORED), self.entry('B', active_ms=60),
                              self.entry('C', record='stale.json', active_ms=25))
        self.assertIn('current tested delivery', report['runs'][2]['record_issue'])
        self.assertIsNone(report['runs'][2]['metrics']['accepted'])
        self.assertEqual(self.group(report, 'A', 'B')['assessment'], 'unscored')
        self.assertEqual(len(report['groups']), 1)

    def test_rates_cover_spend_on_unaccepted_attempts_and_no_change_is_not_accepted(self):
        self.record['events'] = [dict(type='cancel', actor='developer', reason='Already satisfied',
                                      decision='D0', source='exercise:1')]
        self.write_record('cancelled.json')
        without_change = dict(record='cancelled.json', task='already-done',
                              task_outcome='no_change_needed', gate_violations=0, quality_regressions=0)
        report = self.compare(
            self.entry('A', cost_microunits=40, **SCORED), self.entry('C', cost_microunits=10, **SCORED),
            self.entry('A', cost_microunits=5, **without_change), self.entry('C', cost_microunits=0, **without_change),
            cost_unit='credits',
        )
        group = self.group(report, 'A', 'C')
        self.assertEqual(group['assessments'], {'no_regression_observed': 2})
        rate = group['rates']['cost_microunits_per_accepted_change']
        self.assertEqual(rate['baseline'], {'total': 45, 'accepted': 1, 'value': 45})
        self.assertEqual(rate['variant'], {'total': 10, 'accepted': 1, 'value': 10})

    def test_event_counts_and_partial_waits_remain_visible(self):
        approval, implementation, review, provisional, verification, _ = self.record['events']
        approval['approval_wait_ms'] = 0
        verification.update(status='fail', reason='Contract check failed')
        verification['checks'][0]['status'] = 'fail'
        repair = dict(type='request_repair', actor='architect', revision=2, candidate='production-B',
                      reason='Broken cancellation', outcomes=['R1'], evidence='failure:B',
                      changes_business_semantics=False)
        self.record['events'] = [approval, implementation, review, provisional, verification, repair]
        self.write_record('repair.json')
        report = self.compare(self.entry('A', record='repair.json'), self.entry('C', record='repair.json'))
        run = report['runs'][0]
        self.assertEqual(run['state'], 'authorized')
        for key in ('repairs', 'candidates', 'contract_revisions', 'failed_test_reports', 'failed_checks'):
            self.assertEqual(run['metrics'][key], 1, key)
        self.assertEqual(run['metrics']['measured_approval_wait_ms'], 0)
        self.assertEqual(run['metrics']['timed_decisions'], 1)
        self.assertIsNone(self.group(report, 'A', 'C')['metrics']['measured_approval_wait_ms'])

    def test_toml_manifest_and_record_work_with_legacy_json_records(self):
        manifest = f'''[[runs]]
task = "reservation"
repeat = 1
variant = "A"
setup = "controlled"
source = "synthetic"
record = {json.dumps(str(RECORD))}
[runs.observations]
worker_launches = 0
[[runs]]
task = "reservation"
repeat = 1
variant = "C"
setup = "controlled"
source = "synthetic"
record = "accepted.json"
[runs.observations]
worker_launches = 1
'''
        result = self.invoke(manifest, 'runs.toml')
        self.assertEqual(result.returncode, 0, result.stderr)
        group = self.group(json.loads(result.stdout), 'A', 'C')
        self.assertEqual(group['metrics']['worker_launches']['delta']['median'], 1)

    def test_rejects_ambiguous_samples_and_invalid_observation_values(self):
        for runs, error in (
            ([self.entry('A'), self.entry('A', setup='different')], 'duplicate variant'),
            ([self.entry('A', input_tokens=True)], 'invalid observation input_tokens'),
            ([self.entry('A', cost_microunits=0)], 'requires manifest cost_unit'),
            ([self.entry('A', active_time=1)], 'unknown observation fields'),
        ):
            with self.subTest(error=error):
                result = self.invoke(json.dumps({'runs': runs}))
                self.assertEqual(result.returncode, 1)
                self.assertIn(error, result.stderr)
