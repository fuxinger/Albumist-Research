"""A148 block evidence. Strict transport validation, never a product gate."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re

MAX_SEEDS = 20000
MAX_LINE = 65536
MAX_MANIFEST = 6 * 1024 * 1024
HEX = re.compile(r'[0-9a-f]+\Z')
CODE = re.compile(r'[A-Za-z0-9_:./\-]{1,128}\Z')
SEED = re.compile(r'0|[1-9][0-9]{0,19}')
FAILURES = {'MISSING_EXPORT', 'INVALID_EXPORT', 'TIMEOUT', 'EXECUTION_ERROR', 'RESOURCE_LIMIT'}


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def obj(x, fields):
    need(type(x) is dict and set(x) == set(fields.split()), 'unexpected fields')
    return x


def pin(x, n):
    need(type(x) is str and len(x) == n and HEX.fullmatch(x), 'invalid pin')
    return x


def nat(x, low=0, high=10**12):
    need(type(x) is int and low <= x <= high, 'invalid integer')
    return x


def seed_key(x):
    # Match the v1 fixture and v2 diff contract exactly, including UInt64 range.
    need(type(x) is str and SEED.fullmatch(x) and int(x) <= 2**64-1, 'invalid seed')
    return x


def unique_pairs(pairs):
    out = {}
    for k, v in pairs:
        need(k not in out, 'duplicate JSON key')
        out[k] = v
    return out


def invalid_constant(_):
    raise ValueError('nonfinite JSON')


def parse(raw, limit):
    need(type(raw) is bytes and 0 < len(raw) <= limit, 'invalid input size')
    return json.loads(raw.decode('utf-8'), object_pairs_hook=unique_pairs,
                      parse_constant=invalid_constant)


def canonical(x):
    return json.dumps(x, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()


def counts(x):
    need(type(x) is dict and len(x) <= 512, 'invalid counters')
    for k, v in x.items():
        need(CODE.fullmatch(k), 'invalid counter code')
        nat(v, 1)
    return x


def manifest(raw):
    m = obj(parse(raw, MAX_MANIFEST), 'schema data_class app_commit comparison_commit cases')
    need(m['schema'] == 'a148-block-plan/1' and m['data_class'] == 'synthetic', 'invalid plan')
    pin(m['app_commit'], 40); pin(m['comparison_commit'], 40)
    need(type(m['cases']) is list and 0 < len(m['cases']) <= MAX_SEEDS, 'invalid case count')
    expected = {}
    for c in m['cases']:
        obj(c, 'seed fixture_sha256 truth_canonical_sha256')
        seed = seed_key(c['seed'])
        need(seed not in expected, 'duplicate planned seed')
        pin(c['fixture_sha256'], 64)
        if c['truth_canonical_sha256'] is not None:
            pin(c['truth_canonical_sha256'], 64)
        expected[seed] = c
    return m, expected


def aggregate(plan_raw, lines, *, comparison_commit):
    m, expected = manifest(plan_raw)
    need(pin(comparison_commit, 40) == m['comparison_commit'], 'comparison pin mismatch')
    observed = {}
    findings, unknown, failures, statuses = (Counter() for _ in range(4))
    checks = 0
    for raw in lines:
        row = parse(raw, MAX_LINE)
        need(type(row) is dict, 'invalid record')
        seed = seed_key(row.get('seed'))
        need(seed in expected and seed not in observed, 'foreign or duplicate seed')
        c = expected[seed]
        need(row.get('app_commit') == m['app_commit'] and row.get('fixture_sha256') == c['fixture_sha256'], 'case pin mismatch')
        if row.get('schema') == 'a148-execution-failure/1':
            obj(row, 'schema seed app_commit fixture_sha256 reason')
            need(row['reason'] in FAILURES, 'invalid failure reason')
            failures[row['reason']] += 1
            status = 'EXECUTION_FAILURE'
        else:
            fields = 'schema seed fixture_sha256 app_commit observation_canonical_sha256 status checks findings unknown not_a_gate'
            if c['truth_canonical_sha256'] is not None:
                fields += ' truth_canonical_sha256'
                need(row.get('truth_canonical_sha256') == c['truth_canonical_sha256'], 'truth pin mismatch')
            obj(row, fields)
            need(row['schema'] == 'a148-diff/2' and row['not_a_gate'] is True, 'invalid diff contract')
            pin(row['observation_canonical_sha256'], 64)
            checks += nat(row['checks'])
            f, u = counts(row['findings']), counts(row['unknown'])
            status = 'FINDING' if f else 'INCOMPLETE_OBSERVATION' if u else 'NO_SPECIFIED_DIFFERENCE'
            need(row['status'] == status, 'inconsistent status')
            findings.update(f); unknown.update(u)
        statuses[status] += 1
        observed[seed] = sha256(canonical(row)).hexdigest()
    missing = sorted(expected.keys() - observed.keys(), key=int)
    complete = not missing and not failures
    return dict(schema='a148-block-summary/1', data_class='synthetic', not_a_gate=True,
                plan_sha256=sha256(plan_raw).hexdigest(), app_commit=m['app_commit'],
                comparison_commit=comparison_commit, expected=len(expected), received=len(observed),
                compared=len(observed)-sum(failures.values()), checks=checks,
                transport_complete=complete, missing_seeds=missing,
                statuses=dict(sorted(statuses.items())), findings=dict(sorted(findings.items())),
                unknown=dict(sorted(unknown.items())), failures=dict(sorted(failures.items())),
                record_set_sha256=sha256(canonical([[k, observed[k]] for k in sorted(observed, key=int)])).hexdigest())


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('plan', type=Path); p.add_argument('records', type=Path)
    p.add_argument('--comparison-commit', required=True)
    args = p.parse_args()
    with args.plan.open('rb') as f:
        raw = f.read(MAX_MANIFEST+1)
    with args.records.open('rb') as f:
        result = aggregate(raw, iter(lambda: f.readline(MAX_LINE+1), b''),
                           comparison_commit=args.comparison_commit)
    print(canonical(result).decode())


if __name__ == '__main__':
    main()
