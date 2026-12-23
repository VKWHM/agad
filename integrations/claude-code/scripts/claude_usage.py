"""Extract observed counters only, never prompts, from a Claude session and its worker tree."""
import argparse
import json
from pathlib import Path


COUNTERS = {
    'input_tokens': 'input_tokens',
    'output_tokens': 'output_tokens',
    'cache_creation_input_tokens': 'cache_write_tokens',
    'cache_read_input_tokens': 'cache_read_tokens',
}


def usage(session):
    workers = session.with_suffix('') / 'subagents'
    requests = {}
    totals = dict.fromkeys(COUNTERS.values(), 0)
    tools = set()
    worker_ids = set()
    session_id = None
    peak = None
    for path in [session, *sorted(workers.rglob('agent-*.jsonl'))]:
        with path.open(encoding='utf-8') as stream:
            for number, line in enumerate(stream, 1):
                row = json.loads(line)
                if row.get('type') != 'assistant':
                    continue
                message = row['message']
                if message.get('model') == '<synthetic>':
                    continue
                session_id = session_id or row.get('sessionId')
                if not session_id or row.get('sessionId') != session_id:
                    raise ValueError(f'{path.name}:{number}: missing or different session ID')
                key = row.get('requestId')
                counts = message.get('usage') or {}
                values = tuple(counts.get(field) for field in COUNTERS)
                if not key or any(type(n) is not int or n < 0 for n in values):
                    raise ValueError(f'{path.name}:{number}: missing request ID or incomplete usage')
                # One request can span multiple assistant rows (including several tool calls).
                if key not in requests:
                    requests[key] = values
                    for name, value in zip(COUNTERS.values(), values):
                        totals[name] += value
                elif requests[key] != values:
                    raise ValueError(f'{path.name}:{number}: conflicting usage for one request')
                if path != session:
                    worker_ids.add(row.get('agentId') or path.stem.removeprefix('agent-'))
                    inputs, _, writes, reads = values
                    peak = max(peak or 0, inputs + writes + reads)
                for item in message['content']:
                    if item['type'] == 'tool_use':
                        tools.add(item['id'])
        if path == session and not requests:
            raise ValueError('No measurable main-session requests')
    totals['tool_calls'] = len(tools)
    if peak is not None:
        totals['worker_launches'] = len(worker_ids)
        totals['peak_worker_context_tokens'] = peak
    return totals


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('session', type=Path, help='Local SESSION.jsonl alongside SESSION/subagents/')
    args = parser.parse_args()
    try:
        print(json.dumps(usage(args.session)))
    except (OSError, ValueError, KeyError, TypeError) as exc:
        parser.exit(1, f'Cannot measure transcript: {exc}\n')
