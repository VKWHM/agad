"""Check the serialization boundary separately from governance replay."""
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import tomllib
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
from validate import GovernanceError, load_record, validate


class RecordFormats(unittest.TestCase):
    def setUp(self):
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.directory = Path(temporary.name)
        self.payment = ROOT / 'examples/payment-retry.toml'
        self.reservation = ROOT / 'examples/accepted.toml'

    def legacy(self, path):
        target = self.directory / path.with_suffix('.json').name
        target.write_text(json.dumps(load_record(path)), encoding='utf-8')
        return target

    def cli(self, name, *args):
        return subprocess.check_output([sys.executable, ROOT / 'tools' / name, *args], text=True)

    def test_legacy_records_replay_without_migration(self):
        for path in (self.payment, self.reservation, ROOT / 'examples/policy-accepted.toml'):
            with self.subTest(path=path):
                self.assertEqual(validate(load_record(self.legacy(path))), 'accepted')

    def test_example_digest_is_independent_of_syntax_and_comments(self):
        edited = self.directory / 'edited.toml'
        edited.write_text('# reviewer note\n\n' + self.payment.read_text(encoding='utf-8'), encoding='utf-8')
        expected = self.cli('validate.py', '--example-digests', self.legacy(self.payment))
        self.assertEqual(self.cli('validate.py', '--example-digests', edited), expected)
        self.assertIn('state=accepted', self.cli('validate.py', edited))

    def test_toml_errors_do_not_fall_back_to_json(self):
        path = self.directory / 'invalid.toml'
        for source in ('{"schema_version":2}', 'id = 1\nid = 2'):
            path.write_text(source)
            with self.assertRaises(tomllib.TOMLDecodeError):
                load_record(path)

    def test_native_dates_and_nonfinite_numbers_need_portable_values(self):
        path = self.directory / 'field.toml'
        for value in ('2026-12-12', '12:00:00', 'nan', '-inf'):
            path.write_text(f'when = {{ value = {value} }}')
            with self.assertRaises(GovernanceError):
                load_record(path)
        path.write_text('when = { value = "2026-12-12" }')
        self.assertEqual(load_record(path)['when']['value'], '2026-12-12')

    def test_toml_summary_preserves_unknown_and_measured_zero(self):
        name = 'evaluate_approvals.py'
        group = tomllib.loads(self.cli(name, self.payment))['critical']
        self.assertNotIn('escaped_defects', group)
        self.assertNotIn('measured_approval_wait_ms', group)
        outcomes = self.directory / 'outcomes.toml'
        outcomes.write_text('[payment-retry]\nescaped_defects = 0\nreverts = 1\nrisk_misclassifications = 0\n')
        summary = tomllib.loads(self.cli(name, self.payment, '--outcomes', outcomes))
        self.assertEqual(summary['critical']['escaped_defects'], 0)
        self.assertEqual(summary['critical']['reverts'], 1)
        legacy = json.loads(self.cli(name, self.legacy(self.payment), '--outcomes', self.legacy(outcomes)))
        self.assertIsNone(legacy['critical'].pop('measured_approval_wait_ms'))
        self.assertEqual(summary, legacy)

    def test_mixed_input_and_explicit_output_selection(self):
        name = 'evaluate_approvals.py'
        mixed = (self.payment, self.legacy(self.reservation))
        self.assertEqual(set(json.loads(self.cli(name, *mixed))), {'critical', 'standard'})
        self.assertEqual(set(tomllib.loads(self.cli(name, *mixed, '--format', 'toml'))), {'critical', 'standard'})
        self.assertIn('critical', json.loads(self.cli(name, self.payment, '--format', 'json')))
