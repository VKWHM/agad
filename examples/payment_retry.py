"""Synthetic serial-retry demonstration. No external payment service or AGAD authority."""
import tomllib
from pathlib import Path


def observe(case, *, duplicate_charge=False):
    # Each case starts with an empty merchant ledger and reuses one request key.
    ledger, charges, responses = {}, [], []
    for _ in range(case['when']['requests']):
        if 'key' not in ledger or duplicate_charge:
            charges.append('charge')
        # The defect can leave the response correct while charging twice.
        responses.append(ledger.setdefault('key', 'payment-1'))
    return {'responses': len(responses), 'distinct_payments': len(set(responses)), 'charges': len(charges)}


def run(*, duplicate_charge=False):
    with Path(__file__).with_name('payment-retry.toml').open('rb') as stream:
        record = tomllib.load(stream)
    cases = record['contracts'][0]['requirements'][0]['examples']
    if not cases:
        raise ValueError('Empty retry suite')
    for case in cases:
        if case['given'] != 'New key for this merchant' or set(case['when']) != {'requests'}:
            raise ValueError(f"Unsupported setup or operation for {case['id']}")
        count = case['when']['requests']
        if type(count) is not int or count < 1:
            raise ValueError('Expected a positive number of submissions')
        actual = observe(case, duplicate_charge=duplicate_charge)
        if actual != case['expect']:
            raise AssertionError(f"{case['id']} expected {case['expect']}, observed {actual}")
        yield case['id']


if __name__ == '__main__':
    for key in run():
        print(key, 'pass')
