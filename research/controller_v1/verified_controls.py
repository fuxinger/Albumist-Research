"""Offline proof/release contract; fixture HMACs are not live provider identity."""
import hashlib
import hmac
import json
import re

HEX = re.compile(r'[0-9a-f]{64}\Z')
ID = re.compile(r'[a-z][a-z0-9-]{0,63}\Z')
ROLES = ('worker', 'reviewer', 'publisher')


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def encode(obj):
    return json.dumps(obj, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()


def sha(data):
    return hashlib.sha256(data).hexdigest()


def pin(obj):
    return sha(encode(obj))


def fields(obj, names):
    need(type(obj) is dict and set(obj) == set(names.split()), 'schema')


def keys_checked(keys):
    fields(keys, 'worker reviewer publisher')
    need(all(type(k) is bytes and len(k) == 32 for k in keys.values()), 'key format')
    need(len(set(keys.values())) == 3, 'role keys must differ')


def mac(role, body, key):
    need(role in ROLES, 'role')
    return hmac.digest(key, b'albumist-offline-proof-v1\x00' + role.encode() + b'\x00' + encode(body), 'sha256').hex()


def check(role, envelope, key):
    fields(envelope, 'body mac')
    sig = envelope['mac']
    need(type(sig) is str and HEX.fullmatch(sig) and hmac.compare_digest(sig, mac(role, envelope['body'], key)), 'authentication')
    return envelope['body']


def unique(pairs):
    result = {}
    for key, value in pairs:
        need(key not in result, 'duplicate JSON key')
        result[key] = value
    return result


def verify_release(spec, attempt, config, raw, worker, reviewer, publisher, keys):
    """Verify exact per-control result, role assertions and publication readback.

    Return a stable proof pin. Does not launch anything. All keys and expected
    spec/attempt/config must come from trusted controller state, not a result.
    Publication and reviewer assertions here are synthetic, not actual remote
    readback or independent scientific review. A trusted verifier holding HMAC
    secrets can forge them; production identity must be independently designed.
    """
    keys_checked(keys)
    fields(spec, 'id purpose code input config deps scope')
    need(spec['scope'] == 'synthetic-technical-only', 'scope')
    need(type(spec['id']) is str and ID.fullmatch(spec['id']), 'task ID')
    need(type(attempt) is str and re.fullmatch(r'[0-9a-f]{32}', attempt), 'attempt')
    fields(config, 'schema controls')
    need(config['schema'] == 'synthetic-control-ids-v1' and pin(config) == spec['config'], 'config identity')
    ids = config['controls']
    need(type(ids) is list and 0 < len(ids) <= 512 and all(type(i) is str and ID.fullmatch(i) for i in ids), 'control IDs')
    need(len(set(ids)) == len(ids), 'duplicate expected control')
    need(type(raw) is bytes and 0 < len(raw) <= 65536, 'artifact size')
    result = json.loads(raw, object_pairs_hook=unique)
    fields(result, 'schema task attempt spec controls')
    identity = dict(task=spec['id'], attempt=attempt, spec=pin(spec))
    need(result['schema'] == 'synthetic-control-results-v1' and all(result[k] == v for k,v in identity.items()), 'artifact identity')
    rows = result['controls']
    need(type(rows) is list and len(rows) == len(ids), 'control count')
    seen = set()
    for row in rows:
        fields(row, 'id outcome')
        need(type(row['id']) is str and row['id'] in ids and row['id'] not in seen, 'unexpected or repeated control')
        need(row['outcome'] in ('PASS', 'FAIL'), 'control outcome')
        seen.add(row['id'])
    need(seen == set(ids), 'control coverage')
    outcome = 'PASS' if all(r['outcome'] == 'PASS' for r in rows) else 'FAIL'
    expected_worker = dict(identity, artifact=sha(raw), outcome=outcome)
    need(check('worker', worker, keys['worker']) == expected_worker, 'worker binding')
    expected_review = dict(identity, worker=pin(worker), artifact=sha(raw), decision='ACCEPT')
    need(check('reviewer', reviewer, keys['reviewer']) == expected_review, 'review binding')
    expected_publication = dict(identity, worker=pin(worker), reviewer=pin(reviewer), artifact=sha(raw), status='READBACK_MATCH')
    need(check('publisher', publisher, keys['publisher']) == expected_publication, 'publication binding')
    return dict(identity, outcome=outcome, proof=pin(dict(worker=worker, reviewer=reviewer, publisher=publisher)), artifact=sha(raw))


def release_dependencies(spec, expected, proofs, keys):
    """Pure fail-closed gate; no state mutation, no claims or network.

    Caller must supply the authoritative dependency specs and attempt IDs,
    read proof bytes from the durable ledger and use the same transaction as
    claim. Invalid dependency blocks this candidate, not independent ones.
    """
    deps = spec['deps']
    need(type(deps) is list and all(type(d) is str for d in deps) and len(set(deps)) == len(deps), 'dependencies')
    for dep in deps:
        try:
            parent, attempt, config = expected[dep]
            need(parent['id'] == dep, 'parent identity')
            raw, worker, reviewer, publisher = proofs[dep]
            verdict = verify_release(parent, attempt, config, raw, worker, reviewer, publisher, keys)
            if verdict['outcome'] != 'PASS':
                return False
        except (ValueError, KeyError, TypeError, UnicodeError, RecursionError):
            return False
    return True
