"""Offline evaluation of validated AGAD records; no telemetry or policy writes."""
import argparse
import json
from pathlib import Path
from collections import defaultdict
from validate import validate, POLICY_EVENTS, GovernanceError, load_record


def summarize(records, outcomes=None):
    groups = defaultdict(lambda: {
        'runs': 0, 'accepted': 0, 'human_checkpoint_decisions': 0,
        'policy_applications': 0, 'measured_approval_wait_ms': 0,
        'timed_decisions': 0, 'repairs': 0, 'failed_checks': 0,
        'observed_outcomes': 0, 'escaped_defects': 0, 'reverts': 0,
        'risk_misclassifications': 0,
    })
    outcomes = outcomes or {}
    seen = set()
    for record in records:
        state = validate(record)
        change = record['change_id']
        if change in seen:
            raise GovernanceError(f'Duplicate change ID: {change}; provide one final record per change')
        seen.add(change)
        events = record['events']
        last = next((e for e in reversed(events) if e['type'] in ('approve_contract', 'authorize_under_policy')), None)
        risk = next((c['risk'] for c in record['contracts'] if last and c['revision'] == last['revision']), 'unapproved')
        group = groups[risk]
        group['runs'] += 1
        group['accepted'] += state == 'accepted'
        for e in events:
            if e['actor'] == 'developer':
                group['human_checkpoint_decisions'] += 1
                wait = e.get('approval_wait_ms')
                if type(wait) is int and wait >= 0:
                    group['timed_decisions'] += 1
                    group['measured_approval_wait_ms'] += wait
            if e['type'] in POLICY_EVENTS:
                group['policy_applications'] += 1
            if e['type'] == 'request_repair':
                group['repairs'] += 1
            if e['type'] == 'submit_tests':
                group['failed_checks'] += sum(c['status'] == 'fail' for c in e['checks'])
        if change in outcomes:
            obs = outcomes[change]
            if state != 'accepted' or not isinstance(obs, dict) or any(type(obs.get(k)) is not int or obs[k] < 0 for k in ('escaped_defects', 'reverts', 'risk_misclassifications')):
                raise GovernanceError(f'Invalid accepted outcome observation: {change}')
            group['observed_outcomes'] += 1
            for k in ('escaped_defects', 'reverts', 'risk_misclassifications'):
                group[k] += obs[k]
    if set(outcomes) - seen:
        raise GovernanceError('Outcome observations reference unknown change IDs')
    result = dict(groups)
    for group in result.values():
        # Never represent missing post-acceptance observations as zero incidents.
        if not group['observed_outcomes']:
            for k in ('escaped_defects', 'reverts', 'risk_misclassifications'):
                group[k] = None
        if not group['timed_decisions']:
            group['measured_approval_wait_ms'] = None
    return result


def toml_summary(groups):
    """Risk names and metric keys are fixed by validation. Counts are integers."""
    tables = []
    for risk, metrics in groups.items():
        # TOML has no null. Missing observations must remain distinguishable from zero.
        rows = [f'{name} = {count}' for name, count in metrics.items() if count is not None]
        tables.append('\n'.join([f'[{risk}]', *rows]))
    return '\n\n'.join(tables)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('records', nargs='+', type=Path)
    parser.add_argument('--format', choices=('toml', 'json'),
                        help='Summary format (TOML for TOML records, JSON for legacy or mixed inputs)')
    parser.add_argument('--outcomes', type=Path, help='TOML table or legacy JSON object keyed by accepted change_id; value has nonnegative integer escaped_defects, reverts, risk_misclassifications (observed over a consistent follow-up period)')
    args = parser.parse_args()
    try:
        records = [load_record(p) for p in args.records]
        outcomes = load_record(args.outcomes) if args.outcomes else None
        if outcomes is not None and not isinstance(outcomes, dict):
            raise GovernanceError('Outcomes must be an object')
        groups = summarize(records, outcomes)
        output = args.format or ('toml' if all(p.suffix.lower() == '.toml' for p in args.records) else 'json')
        print(toml_summary(groups) if output == 'toml' else json.dumps(groups, indent=2))
    except (GovernanceError, ValueError, OSError) as e:
        parser.exit(1, f'Invalid evaluation input: {e}\n')


if __name__ == '__main__':
    main()
