"""Compare matched AGAD runs offline; no telemetry, policy writes or winner selection."""
import argparse
from collections import Counter, defaultdict
from itertools import combinations
import json
from pathlib import Path
from statistics import median
import sys

# This operator tool is run from the repository, not the installed plugin.
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'tools'))
from evaluate_approvals import summarize
from validate import GovernanceError, fields, load_record, require, text, validate


VARIANTS = {'A': '297da71f56c9', 'B': '04bc674b38', 'C': 'new work'}
RECORD_METRICS = (
    'accepted', 'human_checkpoint_decisions', 'policy_applications',
    'measured_approval_wait_ms', 'timed_decisions', 'repairs', 'failed_checks',
)
POST_ACCEPTANCE_METRICS = ('escaped_defects', 'reverts', 'risk_misclassifications')
EVENT_COUNTS = {
    'submit_implementation': 'candidates', 'revise': 'revision_events',
    'block': 'block_events', 'resume': 'resume_events',
    'request_test_correction': 'test_corrections', 'approve_test_gap': 'approved_test_gaps',
}
ADDITIONAL_METRICS = (
    *EVENT_COUNTS.values(), 'contract_revisions', 'failed_test_reports', 'blocked_test_reports',
    'blocked_checks', 'failed_examples', 'blocked_examples',
)
OBSERVED_METRICS = (
    *POST_ACCEPTANCE_METRICS, 'quality_regressions', 'gate_violations',
    'preventable_blockers', 'avoidable_repairs', 'human_interruptions',
    'elapsed_ms', 'active_ms', 'wait_ms', 'input_tokens', 'output_tokens',
    'cache_read_tokens', 'cache_write_tokens', 'peak_worker_context_tokens',
    'worker_launches', 'worker_resumptions', 'tool_calls', 'duplicate_commands', 'cost_microunits',
)
TASK_OUTCOMES = ('met', 'not_met', 'no_change_needed')


def observations(entry, cost_unit, label):
    values = entry.get('observations', {})
    require(isinstance(values, dict) and set(values) <= {*OBSERVED_METRICS, 'task_outcome'},
            f'{label}: unknown observation fields or observations are not an object')
    for name, value in values.items():
        valid = value in TASK_OUTCOMES if name == 'task_outcome' else type(value) is int and value >= 0
        require(valid, f'{label}: invalid observation {name}')
    require('cost_microunits' not in values or cost_unit is not None,
            f'{label}: cost_microunits requires manifest cost_unit')
    return values


def describe_run(entry, base_dir, cost_unit, label):
    observed = observations(entry, cost_unit, label)
    run = {key: entry[key] for key in ('task', 'repeat', 'variant', 'setup', 'source')}
    run.update(record=entry.get('record'), change_id=None, state=None, risk=None,
               approved_risk=None, record_issue=None, task_outcome=observed.get('task_outcome'))
    metrics = dict.fromkeys((*RECORD_METRICS, *ADDITIONAL_METRICS))
    metrics.update((name, observed.get(name)) for name in OBSERVED_METRICS)
    run['metrics'] = metrics
    if 'record' not in entry:
        run['record_issue'] = 'No final record supplied'
        return run

    require(text(entry['record']), f'{label}: record must be a path')
    record = load_record(base_dir / entry['record'])
    try:
        state = validate(record)
    except GovernanceError as exc:
        run['record_issue'] = str(exc)
        return run

    (approved_risk, recorded), = summarize([record]).items()
    risk = approved_risk
    if risk == 'unapproved':
        declared_risks = {contract['risk'] for contract in record['contracts']}
        risk = next(iter(declared_risks)) if len(declared_risks) == 1 else None
    run.update(change_id=record['change_id'], state=state, risk=risk, approved_risk=approved_risk)
    require(state == 'accepted' or not any(name in observed for name in POST_ACCEPTANCE_METRICS),
            f'{label}: post-acceptance observations need an accepted record')
    metrics.update((name, recorded[name]) for name in RECORD_METRICS)
    metrics.update(dict.fromkeys(ADDITIONAL_METRICS, 0))
    metrics['contract_revisions'] = len(record['contracts'])
    for event in record['events']:
        kind = event['type']
        if kind in EVENT_COUNTS:
            metrics[EVENT_COUNTS[kind]] += 1
        if kind == 'submit_tests':
            metrics['failed_test_reports'] += event['status'] == 'fail'
            metrics['blocked_test_reports'] += event['status'] == 'blocked'
            metrics['blocked_checks'] += sum(check['status'] == 'blocked' for check in event['checks'])
            examples = event.get('example_results', [])
            metrics['failed_examples'] += sum(example['status'] == 'fail' for example in examples)
            metrics['blocked_examples'] += sum(example['status'] == 'blocked' for example in examples)
    return run


def exclusions(before, after):
    if before is None or after is None:
        return ['missing_variant']
    reasons = []
    if before['setup'] != after['setup']:
        reasons.append('setup_mismatch')
    if before['record_issue'] or after['record_issue']:
        reasons.append('invalid_or_missing_record')
    elif before['risk'] is None or after['risk'] is None:
        reasons.append('unknown_risk')
    elif before['risk'] != after['risk']:
        reasons.append('risk_mismatch')
    return reasons


def assess(before, after):
    a, b = before['metrics'], after['metrics']
    if a['gate_violations'] or b['gate_violations']:
        return 'gate_violation'
    if b['quality_regressions'] or any(
        b[name] is not None and (a[name] is not None or not a['accepted']) and b[name] > (a[name] or 0)
        for name in POST_ACCEPTANCE_METRICS
    ):
        return 'quality_regression'
    if a['accepted'] and not b['accepted']:
        return 'acceptance_regression'
    if after['task_outcome'] == 'not_met':
        return 'unmet_task'
    if {before['task_outcome'], after['task_outcome']} == {'met', 'no_change_needed'}:
        return 'outcome_mismatch'
    if after['task_outcome'] == 'no_change_needed' and b['accepted']:
        return 'outcome_mismatch'
    if any(run['task_outcome'] is None or run['metrics']['gate_violations'] is None
           or run['metrics']['quality_regressions'] is None
           or (run['metrics']['accepted'] and any(run['metrics'][name] is None for name in POST_ACCEPTANCE_METRICS))
           for run in (before, after)):
        return 'unscored'
    if not b['accepted'] and (after['task_outcome'] != 'no_change_needed' or after['state'] != 'cancelled'):
        return 'incomplete'
    return 'no_regression_observed'


def comparable_values(samples, name):
    for before, after in samples:
        a, b = before['metrics'], after['metrics']
        if name == 'measured_approval_wait_ms' and any(
            m['timed_decisions'] != m['human_checkpoint_decisions'] for m in (a, b)
        ):
            continue  # Partial waits remain in run detail, not paired timing results.
        if a[name] is not None and b[name] is not None:
            yield a, b


def distribution(values):
    return {'median': median(values), 'min': min(values), 'max': max(values)}


def describe_group(samples, assessments):
    metrics = {}
    for name in samples[0][0]['metrics']:
        values = [(a[name], b[name]) for a, b in comparable_values(samples, name)]
        metrics[name] = None
        if values:
            a_values, b_values = zip(*values)
            metrics[name] = {
                'pairs': len(values), 'baseline': distribution(a_values), 'variant': distribution(b_values),
                'delta': distribution([b - a for a, b in values]),
            }
    rates = {}
    for name in ('cache_write_tokens', 'cost_microunits'):
        covered = list(comparable_values(samples, name))
        rate = rates[f'{name}_per_accepted_change'] = {'pairs': len(covered)}
        for i, side in enumerate(('baseline', 'variant')):
            accepted = sum(pair[i]['accepted'] for pair in covered)
            total = sum(pair[i][name] for pair in covered) if covered else None
            rate[side] = {'total': total, 'accepted': accepted,
                          'value': total / accepted if accepted else None}
    disqualifiers = assessments.keys() - {'unscored', 'no_regression_observed'}
    status = ('ineligible' if disqualifiers else 'unscored' if assessments['unscored']
              else 'no_regression_observed')
    return {'pairs': len(samples), 'assessment': status, 'assessments': dict(assessments),
            'metrics': metrics, 'rates': rates}


def compare(manifest, base_dir):
    require(isinstance(manifest, dict) and set(manifest) <= {'runs', 'cost_unit'},
            'Manifest must contain runs and optional cost_unit')
    require('cost_unit' not in manifest or text(manifest['cost_unit']), 'cost_unit must be a nonempty string')
    cost_unit = manifest.get('cost_unit')
    entries = manifest.get('runs')
    require(isinstance(entries, list) and entries, 'Manifest needs a nonempty runs array')
    cells = defaultdict(dict)
    for index, entry in enumerate(entries, 1):
        label = f'Run {index}'
        require(fields(entry, ('task', 'variant', 'setup', 'source')) and
                set(entry) <= {'task', 'repeat', 'variant', 'setup', 'source', 'record', 'observations'},
                f'{label}: expected task, repeat, variant, setup, source and optional record/observations')
        repeat = entry.get('repeat')
        require(type(repeat) is int and repeat > 0, f'{label}: repeat must be a positive integer')
        variant, source = entry['variant'], entry['source']
        require(variant in VARIANTS and source in ('synthetic', 'observed'),
                f'{label}: variant must be A, B or C and source must be synthetic or observed')
        cell = cells[source, entry['task'], repeat]
        require(variant not in cell, f'{label}: duplicate variant for source/task/repeat')
        cell[variant] = describe_run(entry, base_dir, cost_unit, label)

    pairs, runs = [], []
    groups = defaultdict(list)
    assessments = defaultdict(Counter)
    for (source, task, repeat), cell in sorted(cells.items()):
        runs.extend(cell[variant] for variant in VARIANTS if variant in cell)
        for baseline, variant in combinations(VARIANTS, 2):
            before, after = cell.get(baseline), cell.get(variant)
            if before is None and after is None:
                continue
            reasons = exclusions(before, after)
            assessment = 'not_comparable'
            if not reasons:
                assessment = assess(before, after)
                key = source, before['setup'], before['risk'], baseline, variant
                groups[key].append((before, after))
                assessments[key][assessment] += 1
            pairs.append(dict(source=source, task=task, repeat=repeat, baseline=baseline,
                              variant=variant, exclusions=reasons, assessment=assessment))
    return {
        'variants': VARIANTS, 'cost_unit': cost_unit, 'runs': runs, 'pairs': pairs,
        'groups': [dict(zip(('source', 'setup', 'risk', 'baseline', 'variant'), key),
                        **describe_group(samples, assessments[key])) for key, samples in sorted(groups.items())],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('manifest', type=Path, help='TOML or JSON runs manifest (output is JSON)')
    args = parser.parse_args()
    try:
        print(json.dumps(compare(load_record(args.manifest), args.manifest.parent), indent=2, allow_nan=False))
    except (ValueError, OSError) as exc:
        parser.exit(1, f'Invalid evaluation input: {exc}\n')


if __name__ == '__main__':
    main()
