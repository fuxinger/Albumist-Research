"""Validate byte-bound automated media evidence; never infer privacy from silence.
This is a structural preflight, not a media detector or scientific release.
"""
import hashlib
import json
import re
from pathlib import Path

CHECKS = ('rights', 'privacy', 'decode', 'reference', 'group_split')
KINDS = ('natural_photo', 'catalog', 'document_photo', 'document_scan',
         'screenshot', 'synthetic', 'video', 'pdf')
HEX = re.compile(r'[0-9a-f]{64}')
SCHEMA = 'albumist-automated-media-evidence-v1'
POLICY = 'albumist-automated-media-policy-v1'


def need(ok, message):
    if not ok:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'),
                      ensure_ascii=False, allow_nan=False).encode('utf-8')


def hexpin(value):
    return isinstance(value, str) and HEX.fullmatch(value) is not None


def pinned(root, rel, digest, limit):
    need(hexpin(digest) and isinstance(rel, str) and rel and
         not Path(rel).is_absolute() and '..' not in Path(rel).parts, 'invalid evidence pin')
    root = Path(root).resolve()
    p = (root / rel).resolve()
    need(p.is_relative_to(root) and p.is_file() and 0 < p.stat().st_size <= limit,
         'evidence path or size')
    raw = p.read_bytes()
    need(len(raw) <= limit and sha(raw) == digest, 'evidence digest')
    return raw


def identity(row):
    fields = ('id', 'sha256', 'bytes', 'kind', 'source', 'split', 'groups')
    v = {k: row[k] for k in fields}
    need(isinstance(v['id'], str) and v['id'] and hexpin(v['sha256']) and
         type(v['bytes']) is int and v['bytes'] > 0 and v['kind'] in KINDS and
         isinstance(v['source'], str) and v['source'] and
         v['split'] in ('dev', 'validation', 'holdout') and
         isinstance(v['groups'], list) and v['groups'] and
         all(isinstance(g, str) and g for g in v['groups']), 'media identity')
    return sha(canonical(v))


def validate(rows, root, evidence_pin, policy_pin):
    """Policy pin must come from an independently trusted launch contract.

    This checks a complete batch of automated producer receipts, not self-reported
    approval strings. It does not execute or assess the underlying producers.
    No caller may interpret this result alone as permission to run models.
    """
    policy_raw = pinned(root, policy_pin['path'], policy_pin['sha256'], 1024**2)
    policy = json.loads(policy_raw)
    need(policy.get('schema') == POLICY and policy.get('manual_media_review') is False,
         'policy scope')
    allowed = policy.get('producers')
    need(isinstance(allowed, dict) and set(allowed) == set(CHECKS), 'producer scope')
    for key in CHECKS:
        need(isinstance(allowed[key], list) and allowed[key] and
             all(hexpin(x) for x in allowed[key]), 'producer pins')
    raw = pinned(root, evidence_pin['path'], evidence_pin['sha256'], 64*1024**2)
    evidence = json.loads(raw)
    need(evidence.get('schema') == SCHEMA and evidence.get('policy_sha256') == sha(policy_raw)
         and evidence.get('manual_media_review') is False, 'evidence scope')
    need(isinstance(rows, list) and rows, 'empty media scope')
    ids = {identity(row): row for row in rows}
    need(len(ids) == len(rows) and len({r['id'] for r in rows}) == len(rows) and
         len({r['sha256'] for r in rows}) == len(rows), 'duplicate media identity')
    records = evidence.get('records')
    need(isinstance(records, list) and len(records) == len(rows), 'evidence coverage')
    seen = set()
    sources = {}
    groups = {}
    artifact_cache = {}
    for record in records:
        key = record.get('identity_sha256')
        need(key in ids and key not in seen, 'record identity mismatch')
        seen.add(key)
        row = ids[key]
        for g in row['groups']:
            need(groups.setdefault(g, row['split']) == row['split'], 'group leakage')
        sources.setdefault(row['source'], set()).add(row['split'])
        checks = record.get('checks')
        need(isinstance(checks, dict) and set(checks) == set(CHECKS), 'check coverage')
        for name, check in checks.items():
            need(check.get('status') == 'pass' and check.get('producer_sha256') in allowed[name],
                 'unresolved or untrusted '+name)
            # A missing detection is not a privacy qualification. The policy must
            # authorize a producer that supplies positive, task-appropriate evidence.
            if name == 'privacy':
                need(check.get('basis') in ('publisher_nonpersonal_scope',
                    'verified_consent_scope', 'validated_nonpersonal_transformation'),
                    'insufficient privacy basis')
            pin = (check.get('artifact_path'), check.get('artifact_sha256'))
            need(all(isinstance(x, str) for x in pin), 'artifact pin')
            if pin not in artifact_cache:
                a = json.loads(pinned(root, pin[0], pin[1], 64*1024**2))
                need(a.get('schema') == 'albumist-automated-producer-receipt-v1' and
                     a.get('check') in CHECKS and hexpin(a.get('producer_sha256')) and
                     isinstance(a.get('passed_identities'), list), 'producer receipt scope')
                passed = a['passed_identities']
                need(all(hexpin(x) for x in passed) and len(set(passed)) == len(passed),
                     'producer receipt identities')
                basis = a.get('privacy_basis_by_identity', {})
                if a['check'] == 'privacy':
                    need(isinstance(basis, dict) and set(basis) == set(passed),
                         'privacy receipt coverage')
                artifact_cache[pin] = (a['check'], a['producer_sha256'], set(passed), basis)
            kind, producer, passed, basis = artifact_cache[pin]
            need(kind == name and producer == check['producer_sha256'] and key in passed,
                 'producer receipt binding')
            if name == 'privacy':
                need(basis[key] == check['basis'], 'privacy basis binding')
    need(seen == set(ids), 'missing evidence rows')
    need(all('holdout' not in v or v == {'holdout'} for v in sources.values()),
         'source holdout overlap')
    return dict(status='AUTOMATED_EVIDENCE_STRUCTURE_VERIFIED', rows=len(rows),
                evidence_sha256=sha(raw), policy_sha256=sha(policy_raw),
                manual_media_review=False, model_tests_authorized=False,
                scientific_admission=False)
