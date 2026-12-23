"""Check Claude handoffs against declared evidence. Never grant or record approval."""
import argparse
import json
import os
from pathlib import Path
import runpy
import sys


def waiver(risk, change_type, args):
    if risk != 'trivial' or change_type != 'technical':
        raise ValueError('Only a trivial technical contract permits a waiver offer; obtain independent review')
    if not (args.no_business_change and args.no_architecture_change):
        raise ValueError('Uncertain or changed business behavior or architecture requires independent review')
    return 'eligible to ask the Developer about this candidate only; no waiver granted'


def check_record(args):
    # Never discover executable code in the project under review or take paths from a record.
    checker = Path(os.environ.get('AGAD_REFERENCE_CHECKER', ''))
    if not checker.is_absolute() or not checker.is_file():
        raise ValueError('Set AGAD_REFERENCE_CHECKER to the absolute path of a trusted AGAD tools/validate.py')
    core = runpy.run_path(str(checker))
    record = core['load_record'](args.record)
    state = core['validate'](record)
    if record['change_id'] != args.change:
        raise ValueError('Wrong change ID')
    events = record['events']
    if args.action == 'transition':
        event = json.load(sys.stdin)
        target = core['validate']({**record, 'events': [*events, event]})
        return f'proposed transition consistent: {state} -> {target}; not applied'

    expected = {'implement': 'authorized', 'waiver': 'implemented', 'test': 'test_authorized', 'accept': 'tested'}
    if state != expected[args.action]:
        raise ValueError(f'{args.action} needs {expected[args.action]}, found {state}')
    approval = next(e for e in reversed(events) if e['type'] in ('approve_contract', 'authorize_under_policy'))
    if args.revision != approval['revision']:
        raise ValueError('Stale revision')
    contract = next(c for c in record['contracts'] if c['revision'] == args.revision)
    if args.action in ('implement', 'test'):
        allowed = {r['id'] for r in contract['requirements'] if r['in_scope']}
        if args.action == 'implement':
            assignment = next(e for e in reversed(events) if e['type'] != 'plan_tests')
            if assignment['type'] == 'request_repair':
                allowed.intersection_update(assignment['outcomes'])
        outside = set(args.outcome) - allowed
        if outside:
            raise ValueError(f'Outcomes outside current assignment: {sorted(outside)}')
    if args.action != 'implement':
        submission = next(e for e in reversed(events) if e['type'] == 'submit_implementation')
        if args.candidate != submission['candidate']:
            raise ValueError('Stale candidate')
    if args.action == 'waiver':
        return waiver(contract['risk'], contract['change_type'], args)
    if args.action == 'accept':
        tests = next(e for e in reversed(events) if e['type'] == 'submit_tests')
        if args.delivery != tests['delivery'] or args.report != tests['report']:
            raise ValueError('Stale delivery or report')
    return f'{args.action} references consistent with recorded state {state}'


def main():
    parser = argparse.ArgumentParser(description=__doc__, epilog=(
        'Record mode uses AGAD_REFERENCE_CHECKER, a Developer-configured trusted tools/validate.py. '
        'Use actual decisions only. Check source authenticity, semantics and workspace freshness separately.'))
    commands = parser.add_subparsers(dest='action', required=True)
    for action in ('implement', 'waiver', 'test', 'accept', 'transition'):
        command = commands.add_parser(action, help='replay one JSON event from stdin' if action == 'transition'
                                      else f'check {action} bindings')
        command.add_argument('change')
        command.add_argument('--record', type=Path, required=action != 'waiver', help='Current v2 TOML or JSON record')
        if action == 'transition':
            continue
        command.add_argument('revision', type=int)
        if action != 'implement':
            command.add_argument('candidate')
        if action in ('implement', 'test'):
            command.add_argument('--outcome', action='append', required=True, help='Assigned ID; repeat as needed')
        if action == 'accept':
            command.add_argument('delivery')
            command.add_argument('report')
        if action == 'waiver':
            command.add_argument('--risk', choices=['trivial', 'routine', 'standard', 'critical'])
            command.add_argument('--change-type', choices=['technical', 'business'])
            command.add_argument('--no-business-change', action='store_true')
            command.add_argument('--no-architecture-change', action='store_true')
    args = parser.parse_args()
    if not args.change.strip() or (args.action != 'transition' and args.revision < 1):
        parser.error('Expected change ID and positive revision')
    if hasattr(args, 'candidate') and not args.candidate.strip():
        parser.error('Expected an existing candidate ID')
    try:
        if args.record:
            if args.action == 'waiver' and (args.risk or args.change_type):
                parser.error('Record mode uses contract risk and change type; do not override them')
            result = check_record(args)
        else:
            if not args.risk or not args.change_type:
                parser.error('Without --record, supply --risk and --change-type from the contract')
            result = waiver(args.risk, args.change_type, args)
    except (ValueError, OSError) as exc:
        parser.exit(1, f'PREFLIGHT STOP: {exc}\n')
    print(f'Advisory only, not approval: {result}')


if __name__ == '__main__':
    main()
