"""Replay abstract AGAD records. Does not run agents or authenticate humans."""
import hashlib
import json
import re
import sys
import tomllib
from pathlib import Path


class GovernanceError(ValueError):
    pass


def load_record(path):
    """Read TOML or legacy JSON without changing the version 2 data model."""
    with path.open('rb') as stream:
        if path.suffix.lower() != '.toml':
            return json.load(stream)
        record = tomllib.load(stream)
    # Version 2 hashes JSON-compatible data. Reject native TOML dates and
    # non-finite floats before they can enter a snapshot or a report.
    try:
        json.dumps(record, allow_nan=False)
    except (TypeError, ValueError) as exc:
        raise GovernanceError('Quote dates and times and use finite numbers in TOML records') from exc
    return record


def require(condition, message):
    if not condition:
        raise GovernanceError(message)


def text(value):
    return isinstance(value, str) and bool(value.strip())


def strings(value):
    return isinstance(value, list) and all(text(x) for x in value) and len(value) == len(set(value))


def fields(value, keys):
    return isinstance(value, dict) and all(text(value.get(k)) for k in keys)


ROLES = {'developer', 'architect', 'scout', 'implementer', 'business_reviewer', 'test_engineer'}


# Standing authority is a developer-approved, externally authenticated snapshot.
# These checks establish consistency, not semantic equivalence or source identity.
CATEGORIES = {'documentation', 'formatting', 'mechanical', 'domain', 'technical'}
POLICY_EVENTS = {
    'authorize_under_policy': 'approve_contract',
    'authorize_tests_under_policy': 'provisionally_approve',
    'accept_under_policy': 'accept',
}


def path_ok(path):
    return text(path) and not path.startswith('/') and all(
        part not in ('', '.', '..') for part in path.split('/')
    ) and '\\' not in path


def overlaps(a, b):
    return a == b or a.startswith(b + '/') or b.startswith(a + '/')


def validate_policy(policy):
    require(fields(policy, ('id', 'decision', 'source', 'project')), 'Policy needs attributable developer authority and project')
    require(strings(policy.get('protected_invariants')) and policy['protected_invariants'], 'Policy must identify protected invariants')
    require(strings(policy.get('protected_paths')) and all(path_ok(p) for p in policy['protected_paths']), 'Invalid protected paths')
    rules = policy.get('rules')
    require(isinstance(rules, dict) and rules and set(rules) <= CATEGORIES, 'Invalid policy categories')
    for category, rule in rules.items():
        require(isinstance(rule, dict), 'Invalid policy rule')
        require(strings(rule.get('paths')) and rule['paths'] and all(path_ok(p) for p in rule['paths']), 'Policy needs explicit allowed paths')
        require(not any(overlaps(a, b) for a in rule['paths'] for b in policy['protected_paths']), 'Policy paths overlap protected paths')
        commands = rule.get('checks')
        require(isinstance(commands, dict) and commands and all(text(k) and isinstance(v, list) and v and all(text(x) for x in v) for k, v in commands.items()), 'Policy needs exact required check commands')
        for gate in ('contract', 'testing', 'acceptance'):
            require(type(rule.get(gate)) is bool, 'Policy gates require explicit booleans')
        require(category not in ('domain', 'technical') or not (rule['contract'] or rule['acceptance']), 'Domain and other non-critical work may only use policy testing')
    return policy


def policy_authority(policy, contract, event, gate):
    require(policy is not None and event.get('policy_id') == policy['id'], 'No matching developer-approved policy')
    assessment = contract.get('policy_assessment')
    require(isinstance(assessment, dict) and fields(assessment, ('category', 'evidence')), 'Policy requires evidenced risk classification')
    category = assessment['category']
    rule = policy['rules'].get(category)
    require(rule is not None and rule[gate], 'Policy does not authorize this gate')
    require(contract['risk'] != 'critical' and assessment.get('protected_impact') is False and assessment.get('architecture_change') is False, 'Critical, protected or architectural work requires Developer')
    require(category in ('domain', 'technical') or (contract['change_type'] == 'technical' and contract['risk'] in ('trivial', 'routine') and assessment.get('preserves_behavior') is True), 'Automation requires low-risk behavior-preserving technical work')
    require(category != 'domain' or contract['change_type'] == 'business', 'Domain policy must match business contract')
    require(category != 'technical' or contract['change_type'] == 'technical', 'Technical policy must match technical contract')
    paths = assessment.get('paths')
    require(strings(paths) and paths and all(path_ok(p) and p in rule['paths'] for p in paths), 'Policy scope outside allowed paths')
    require(not any(any(part.lower() in ('agents.md', 'claude.md', '.git', '.github', '.codex', '.omp') or part.lower().startswith('.env') for part in p.split('/')) for p in paths), 'Governance or credential paths require Developer')
    require(not any(overlaps(a, b) for a in paths for b in policy['protected_paths']), 'Policy scope overlaps protected paths')
    require(assessment.get('checks') == rule['checks'] and set(rule['checks']) == set(contract['required_checks']), 'Policy requires exact mandatory checks')
    require(text(event.get('evidence')), 'Policy application needs fresh evidence')
    if gate != 'contract':
        require(event.get('protected_impact') is False and event.get('architecture_change') is False, 'Reassess actual candidate protection and architectural impact')
        require(category in ('domain', 'technical') or event.get('preserves_behavior') is True, 'Candidate needs fresh behavior preservation assessment')
    if gate == 'contract':
        require(all(r['in_scope'] and r['kind'] == 'existing' for r in contract['requirements']), 'Standing contract authority cannot decide or exclude requirements')
    if gate == 'acceptance':
        require(text(event.get('equivalence_evidence')), 'Automatic acceptance requires non-semantic equivalence evidence')
    return category


def example_manifest(contract):
    """Index scenarios by ID and bind their meaning to the owning requirement."""
    manifest = {}
    for item in contract['requirements']:
        if 'examples' not in item:
            continue
        examples = item['examples']
        require(isinstance(examples, list) and examples,
                'Expected nonempty examples list for machine-checked cases; '
                'for ordinary native verification omit this field and describe the outcome in the requirement')
        require(item['in_scope'] and item['kind'] in ('confirmed', 'existing'),
                'Examples need a confirmed or existing in-scope requirement')
        for case in examples:
            require(fields(case, ('id',)), 'Example needs an ID')
            key = case['id']
            require(key not in manifest, f'Duplicate example ID: {key}')
            if 'ref' in case:
                require(set(case) == {'id', 'ref', 'digest'} and fields(case, ('ref', 'digest'))
                        and re.fullmatch(r'sha256:[0-9a-f]{64}', case['digest']),
                        f'Example {key} needs a pinned reference without inline expectations')
            else:
                require(set(case) <= {'id', 'given', 'when', 'expect'}
                        and {'when', 'expect'} <= set(case), f'Invalid example fields: {key}')
                for field in set(case) - {'id'}:
                    value = case[field]
                    require(text(value) or (isinstance(value, dict) and value and all(text(k) for k in value)),
                            f'Example {key} needs text or a nonempty object for {field}')
            manifest[key] = {
                'requirement': item['id'], 'source': item['source'], 'kind': item['kind'],
                'statement': item['statement'], 'example': case,
            }
    return manifest


def example_digest(manifest):
    payload = json.dumps(manifest, sort_keys=True, separators=(',', ':'), allow_nan=False)
    return 'sha256:' + hashlib.sha256(payload.encode()).hexdigest()


def verify_examples(manifest, event):
    if not manifest:
        require('example_digest' not in event and 'example_results' not in event,
                'Example evidence without approved examples')
        return
    require(event.get('example_digest') == example_digest(manifest),
            'Missing or stale example digest: structured examples bind approval and test reports; '
            'compare the cases with the approved revision before proceeding')
    if event['type'] != 'submit_tests':
        require('example_results' not in event, 'Contract approval cannot submit test results')
        return
    results = event.get('example_results')
    require(isinstance(results, list), 'Test report needs example results')
    seen = set()
    for result in results:
        require(fields(result, ('id', 'evidence')) and set(result) == {'id', 'status', 'evidence'}
                and result.get('status') in ('pass', 'fail', 'blocked'), 'Invalid example result')
        key = result['id']
        require(key in manifest and key not in seen, f'Unknown or duplicate example result: {key}')
        seen.add(key)
        if event['status'] == 'pass':
            require(result['status'] == 'pass', f'Nonpassing example: {key}')
    if event['status'] == 'pass':
        # Omitted outcomes must still pass the existing scoped gap checks.
        covered = set(event['covered'])
        required = {key for key, case in manifest.items() if case['requirement'] in covered}
        missing = required - seen
        require(not missing, f'Missing example results: {sorted(missing)}')


def validate(record):
    require(isinstance(record, dict), 'Record must be an object')
    require(type(record.get('schema_version')) is int and record['schema_version'] == 2, 'Unsupported schema version; expected 2')
    require(text(record.get('change_id')), 'Missing change ID')
    policy = record.get('policy')
    if policy is not None:
        validate_policy(policy)
    contracts = record.get('contracts')
    require(isinstance(contracts, list) and contracts, 'Contracts must be a nonempty list')
    versions, manifests = {}, {}
    for contract in contracts:
        require(isinstance(contract, dict), 'Contract must be an object')
        revision = contract.get('revision')
        require(type(revision) is int and revision > 0 and revision not in versions, 'Invalid or duplicate revision')
        require(fields(contract, ('intent', 'rationale')), 'Contract needs intent and decision rationale')
        require(contract.get('risk') in ('trivial', 'routine', 'standard', 'critical'), 'Missing risk assessment')
        require(contract.get('change_type') in ('technical', 'business'), 'Missing change type')
        vocabulary = contract.get('vocabulary')
        require(isinstance(vocabulary, dict) and vocabulary and all(text(k) and text(v) for k, v in vocabulary.items()), 'Contract needs shared vocabulary')
        require(strings(contract.get('architecture')) and contract['architecture'], 'Contract needs architecture boundaries')
        # Optional evidence for recurring patterns; never infer that a legacy implementation is authoritative.
        precedent = contract.get('architecture_precedent')
        if precedent is not None:
            require(isinstance(precedent, dict) and precedent.get('status') in ('followed', 'deviated', 'none'), 'Invalid architecture precedent status')
            require(text(precedent.get('rationale')), 'Architecture precedent needs rationale')
            if precedent['status'] != 'none':
                require(text(precedent.get('source')), 'Referenced architecture precedent needs source')
        requirements = contract.get('requirements')
        require(isinstance(requirements, list) and requirements, 'Requirements must be a nonempty list')
        ids = set()
        for item in requirements:
            require(isinstance(item, dict), 'Requirement must be an object')
            rid = item.get('id')
            require(text(rid) and rid not in ids, 'Missing or duplicate requirement ID')
            ids.add(rid)
            require(fields(item, ('statement', 'source')), 'Requirement needs statement and provenance')
            require(type(item.get('in_scope')) is bool, 'Requirement needs explicit scope')
            require(item.get('kind') in ('confirmed', 'existing', 'delegated', 'unknown'), 'Invalid knowledge state')
        require(strings(contract.get('invariant_ids')) and set(contract['invariant_ids']) <= ids, 'Invalid invariant references')
        require(strings(contract.get('required_checks')), 'Contract needs explicit required checks (may be empty if justified in rationale)')
        manifests[revision] = example_manifest(contract)
        versions[revision] = contract
    events = record.get('events')
    require(isinstance(events, list), 'Events must be a list')
    state, current, candidate, delivery, report = 'dialogue', None, None, None, None
    findings, gap_approvals = {}, {}
    review_aligned = False
    full_coverage = False
    candidates, decisions, seen_deliveries, seen_reports = set(), set(), set(), set()
    maximum_revision = 0
    active, invariants, checks = set(), set(), set()
    transitions = {
        'approve_contract': ('dialogue', 'developer', 'authorized'),
        'submit_implementation': ('authorized', 'implementer', 'implemented'),
        'submit_business_review': ('implemented', 'business_reviewer', 'reviewed'),
        'waive_business_review': ('implemented', 'developer', 'reviewed'),
        'provisionally_approve': ('reviewed', 'developer', 'test_authorized'),
        'approve_test_gap': ('test_authorized', 'developer', 'test_authorized'),
        'submit_tests': ('test_authorized', 'test_engineer', 'tested'),
        'accept': ('tested', 'developer', 'accepted'),
    }
    for index, event in enumerate(events):
        require(isinstance(event, dict), f'Event {index} must be an object')
        kind, actor = event.get('type'), event.get('actor')
        policy_event = kind in POLICY_EVENTS if isinstance(kind, str) else False
        if policy_event:
            require(actor == 'architect' and 'decision' not in event and 'source' not in event, 'Policy application requires Architect, not fabricated human approval')
            kind = POLICY_EVENTS[kind]
        require(text(kind) and text(actor) and actor in ROLES, 'Unknown event/actor role')
        require(state not in ('accepted', 'cancelled'), 'Terminal run cannot be changed')
        # A role label is a declaration, not authentication. The runtime must verify source.
        if actor == 'developer':
            decision = event.get('decision')
            require(text(decision) and decision not in decisions and text(event.get('source')), 'Explicit unique developer decision/source required')
            decisions.add(decision)
        if kind in ('revise', 'block', 'resume', 'cancel', 'request_repair', 'request_test_correction'):
            require(text(event.get('reason')), 'Control event needs reason')
            if kind == 'request_test_correction':
                require(actor == 'architect' and state in ('tested', 'test_failed', 'test_authorized'), 'Test correction requires Architect and prior testing approval')
                require(type(event.get('revision')) is int and event['revision'] == current and event.get('candidate') == candidate, 'Test correction must bind current contract/candidate')
                require(event.get('changes_business_semantics') is False, 'New expected behavior requires dialogue')
                require(strings(event.get('outcomes')) and event['outcomes'] and set(event['outcomes']) <= active and text(event.get('evidence')), 'Test correction needs evidence linked to approved outcomes')
                delivery = report = None
                full_coverage = False
                state = 'test_authorized'
                continue
            if kind == 'request_repair':
                require(actor == 'architect' and state in ('implemented', 'reviewed', 'test_authorized', 'tested', 'test_failed'), 'Repair requires Architect and an existing candidate')
                require(type(event.get('revision')) is int and event['revision'] == current and event.get('candidate') == candidate, 'Repair must bind current contract/candidate')
                require(event.get('changes_business_semantics') is False, 'Business changes require dialogue and a new contract revision')
                require(strings(event.get('outcomes')) and event['outcomes'] and set(event['outcomes']) <= active and text(event.get('evidence')), 'Repair needs defect evidence linked to approved outcomes')
                state = 'authorized'
            elif kind in ('revise', 'resume'):
                require(actor in ('developer', 'architect'), 'Only Developer or Architect may restart dialogue')
                require((kind == 'resume') == (state == 'blocked'), 'Blocked run requires resume; resume requires blocked state')
                state = 'dialogue'
            elif kind == 'cancel':
                require(actor == 'developer', 'Only Developer may cancel')
                state = 'cancelled'
            else:
                require(state != 'blocked' and fields(event, ('owner', 'next_action')), 'Block needs owner/next action and an active run')
                state = 'blocked'
            candidate = delivery = report = None
            findings, gap_approvals = {}, {}
            review_aligned = full_coverage = False
            continue
        if kind == 'plan_tests':
            require(actor == 'test_engineer' and state in ('authorized', 'implemented', 'reviewed', 'test_authorized'), 'Planning requires approved contract')
            require(type(event.get('revision')) is int and event['revision'] == current and event.get('artifact_kind') == 'scenario_plan', 'Early planning cannot write or execute tests')
            require(strings(event.get('outcomes')) and event['outcomes'] and set(event['outcomes']) <= active and text(event.get('evidence')), 'Plan needs approved outcome references and evidence')
            continue
        require(kind in transitions, 'Unknown event type')
        before, expected_actor, after = transitions[kind]
        require(state == before, f'{kind} requires {before}, found {state}')
        require(policy_event or actor == expected_actor, f'{kind} requires {expected_actor}')
        revision = event.get('revision')
        require(type(revision) is int and revision in versions, 'Event references missing contract')
        if policy_event:
            gate = {'approve_contract': 'contract', 'provisionally_approve': 'testing', 'accept': 'acceptance'}[kind]
            policy_authority(policy, versions[revision], event, gate)
            if gate == 'contract':
                require(maximum_revision == 0, 'Revised/resumed contract requires Developer')
            if gate != 'contract':
                require(review_aligned and not findings, 'Policy requires fresh aligned independent review with no findings')
            if gate == 'acceptance':
                require(full_coverage and not gap_approvals, 'Automatic acceptance needs full coverage without gaps')
        if kind == 'approve_contract':
            require(revision >= maximum_revision, 'Cannot restore a superseded contract')
            require(event.get('presented_by') == 'architect' and text(event.get('teach_back')), 'Architect teach-back required before contract approval')
            maximum_revision = current = revision
            contract = versions[current]
            verify_examples(manifests[current], event)
            active = {r['id'] for r in contract['requirements'] if r['in_scope']}
            invariants, checks = set(contract['invariant_ids']), set(contract['required_checks'])
            require(active and invariants <= active, 'Contract needs in-scope outcomes and cannot exclude an invariant')
            for item in contract['requirements']:
                if not item['in_scope']:
                    require(item.get('exclusion_decision') == event['decision'] and fields(item, ('exclusion_reason', 'revisit')), 'Exclusion needs current developer approval, reason and revisit trigger')
                    continue
                require(item['kind'] != 'unknown', 'In-scope unknown blocks implementation')
                if item['kind'] == 'delegated':
                    require(fields(item, ('owner', 'bounds', 'escalation')) and item['owner'] in ROLES - {'developer', 'scout', 'business_reviewer'}, 'Delegation needs permitted owner, bounds and escalation')
        else:
            require(revision == current, 'Stale contract revision')
            if kind == 'submit_implementation':
                value = event.get('candidate')
                require(text(value) and value not in candidates, 'Implementation needs fresh immutable candidate')
                candidates.add(value)
                candidate = value
                require(strings(event.get('outcomes')) and set(event['outcomes']) == active, 'Implementation must map approved outcomes')
                delegated = {r['id']: r for r in versions[current]['requirements'] if r['in_scope'] and r['kind'] == 'delegated'}
                choices = event.get('delegated_choices', {})
                require(isinstance(choices, dict) and set(choices) == set(delegated), 'Delegated choices must be documented')
                for rid, choice in choices.items():
                    require(fields(choice, ('owner', 'choice', 'rationale')) and choice['owner'] == delegated[rid]['owner'], 'Delegated choice needs authorized owner and rationale')
            else:
                require(event.get('candidate') == candidate, 'Stale or missing candidate')
        if kind in ('submit_implementation', 'submit_business_review', 'submit_tests'):
            require(text(event.get('evidence')), 'Role report needs evidence')
        if kind == 'submit_business_review':
            # A concise delta review and a full review use the same fresh record.
            # Impact sufficiency is a role obligation, not a syntactic validator check.
            require(event.get('alignment') in ('aligned', 'misaligned', 'uncertain'), 'Review needs alignment status')
            require(event.get('review_order') == 'scenarios_then_implementation' and text(event.get('scenario_basis')), 'Review must derive scenarios from approved intent first')
            items = event.get('findings')
            require(isinstance(items, list), 'Review findings must be structured')
            findings = {}
            for item in items:
                require(fields(item, ('id', 'scenario', 'evidence', 'impact', 'question')), 'Finding needs scenario, evidence, business impact and question')
                require(item['id'] not in findings and item.get('classification') in ('violation', 'new_scenario', 'ambiguity', 'risk'), 'Duplicate or unclassified finding')
                require(strings(item.get('requirements')) and set(item['requirements']) <= active, 'Finding has invalid requirement references')
                require(item['classification'] != 'violation' or item['requirements'], 'Violation must identify an approved requirement')
                findings[item['id']] = item
            review_aligned = event['alignment'] == 'aligned'
            require(event['alignment'] == 'aligned' or findings, 'Misalignment or uncertainty needs explicit findings')
        if kind == 'waive_business_review':
            contract = versions[current]
            require(contract['risk'] == 'trivial' and contract['change_type'] == 'technical', 'Only trivial technical changes may waive review')
            require(event.get('presented_by') == 'architect' and text(event.get('reason')), 'Developer waiver requires Architect rationale')
            require(event.get('no_business_change') is True and event.get('no_architecture_change') is True, 'Waiver cannot change business meaning or architecture')
            findings = {}
            review_aligned = False
        if kind == 'provisionally_approve':
            require(event.get('presented_by') == 'architect', 'Architect must present findings to Developer')
            dispositions = event.get('dispositions')
            require(isinstance(dispositions, dict) and set(dispositions) == set(findings), 'Every finding needs a developer disposition')
            for fid, disposition in dispositions.items():
                require(fields(disposition, ('reason',)) and disposition.get('action') in ('resolved', 'excluded', 'accepted_risk'), 'Unresolved finding blocks testing')
                if disposition['action'] == 'resolved':
                    require(text(disposition.get('evidence')), 'Resolution needs evidence; code changes require a fresh candidate')
                else:
                    require(findings[fid]['classification'] != 'violation', 'Cannot waive an approved requirement violation; repair or amend contract')
                    require(text(disposition.get('revisit')), 'Risk or exclusion needs revisit trigger')
        if kind == 'approve_test_gap':
            outcomes = event.get('outcomes')
            require(strings(outcomes) and outcomes and set(outcomes) <= active - invariants, 'Test gap cannot waive an invariant or unknown outcome')
            require(fields(event, ('reason', 'impact', 'revisit')), 'Test gap needs reason, impact and revisit trigger')
            for rid in outcomes:
                gap_approvals[rid] = event['decision']
        if kind == 'submit_tests':
            status = event.get('status')
            require(status in ('pass', 'fail', 'blocked'), 'Invalid test status')
            require(strings(event.get('covered')) and set(event['covered']) <= active, 'Invalid coverage IDs')
            verify_examples(manifests[current], event)
            results = event.get('checks')
            require(isinstance(results, list), 'Test report needs actual check results')
            result_ids = set()
            for result in results:
                require(fields(result, ('id', 'evidence')) and result['id'] in checks and result['id'] not in result_ids and result.get('status') in ('pass', 'fail', 'blocked'), 'Invalid, duplicate or unevidenced check result')
                result_ids.add(result['id'])
            delivery, report = event.get('delivery'), event.get('report')
            require(text(delivery) and text(report) and delivery not in seen_deliveries and report not in seen_reports, 'Tests need fresh delivery and report IDs')
            seen_deliveries.add(delivery)
            seen_reports.add(report)
            if status == 'pass':
                require(result_ids == checks and all(x['status'] == 'pass' for x in results), 'PASS requires every mandatory check to pass')
                covered = set(event['covered'])
                full_coverage = covered == active
                require(invariants <= covered, 'Invariant verification cannot be waived')
                gaps = event.get('gaps', {})
                require(isinstance(gaps, dict) and set(gaps) == active - covered, 'Every untested outcome needs a gap')
                for rid, gap in gaps.items():
                    require(isinstance(gap, dict) and rid in gap_approvals and gap.get('developer_decision') == gap_approvals[rid], 'Test gap needs prior scoped developer approval')
            elif status == 'fail':
                require(text(event.get('reason')) and any(x['status'] == 'fail' for x in results + event.get('example_results', [])),
                        'Failure needs a failing check or example and reason')
                after = 'test_failed'
            else:
                require(fields(event, ('reason', 'owner', 'next_action')), 'Blocked tests need reason, owner and next action')
                after = 'blocked'
        if kind == 'accept':
            require(event.get('delivery') == delivery and event.get('report') == report, 'Acceptance needs current tested delivery/report')
            if not policy_event:
                require(text(event.get('code_review')), 'Human code review required')
        state = after
    return state


def main():
    digests = len(sys.argv) == 3 and sys.argv[1] == '--example-digests'
    if len(sys.argv) != 2 and not digests:
        print('Usage: python3 tools/validate.py [--example-digests] RECORD.toml', file=sys.stderr)
        return 2
    try:
        record = load_record(Path(sys.argv[-1]))
        if digests:
            require(isinstance(record, dict), 'Record must be an object')
            validate({**record, 'events': []})
            for contract in record['contracts']:
                manifest = example_manifest(contract)
                if manifest:
                    print(contract['revision'], example_digest(manifest))
            return 0
        state = validate(record)
    except (GovernanceError, OSError, ValueError) as exc:
        print(f'INVALID: {exc}', file=sys.stderr)
        return 1
    print(f'VALID record; state={state} (consistency only, not authenticated approval)')
    return 0


if __name__ == '__main__':
    sys.exit(main())
