import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / 'scripts/claude_usage.py'


def request(key, inputs, tool, session='sample'):
    return {'sessionId': session, 'type': 'assistant', 'requestId': key, 'message': {
        'usage': {'input_tokens': inputs, 'output_tokens': 3,
                  'cache_creation_input_tokens': 7, 'cache_read_input_tokens': 10},
        'content': [{'type': 'tool_use', 'id': tool, 'input': 'private arguments'}],
    }}


class UsageTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.session = Path(temp.name) / 'sample.jsonl'
        self.workers = self.session.with_suffix('') / 'subagents'
        self.workers.mkdir(parents=True)

    def measure(self, *rows, error=None):
        self.session.write_text('\n'.join(map(json.dumps, rows)))
        result = subprocess.run([sys.executable, '-I', SCRIPT, self.session], text=True, capture_output=True)
        self.assertNotIn('private arguments', result.stdout + result.stderr)
        if error:
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(error, result.stderr)
            self.assertEqual(result.stdout, '')
        else:
            self.assertEqual(result.returncode, 0, result.stderr)
            return json.loads(result.stdout)

    def test_count_requests_once_but_keep_distinct_tool_calls_and_nested_workers(self):
        child = request('child', 40, 'three')
        (self.workers / 'agent-one.jsonl').write_text(json.dumps(child))
        nested = self.workers / 'agent-one' / 'subagents'
        nested.mkdir(parents=True)
        (nested / 'agent-two.jsonl').write_text(json.dumps(request('worker', 80, 'four')))
        result = self.measure(request('main', 100, 'one'), request('main', 100, 'two'), child,
                              {'type': 'assistant', 'message': {'model': '<synthetic>'}})
        self.assertEqual(result, dict(input_tokens=220, output_tokens=9, cache_write_tokens=21,
                                      cache_read_tokens=30, tool_calls=4, worker_launches=2,
                                      peak_worker_context_tokens=97))

    def test_missing_and_conflicting_evidence_are_not_zeros(self):
        row = request('main', 1, 'call')
        self.assertNotIn('worker_launches', self.measure(row))
        self.measure(row, request('main', 2, 'call'), error='conflicting usage')
        self.measure(row, request('other', 1, 'call', 'different'), error='different session')
        del row['message']['usage']['cache_read_input_tokens']
        self.measure(row, error='incomplete usage')
