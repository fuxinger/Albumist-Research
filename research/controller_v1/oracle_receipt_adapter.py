"""Read-only offline reconciliation. Never dispatches or authorizes research.

Legacy reports cannot establish attempt identity. The v2 contract is proposed,
not installed. Provenance of supplied bytes must be checked by the caller.
"""
import datetime as dt
import hashlib
import json
import re

HEX40 = re.compile(r'[0-9a-f]{40}\Z')
HEX64 = re.compile(r'[0-9a-f]{64}\Z')
ID = re.compile(r'[a-z0-9][a-z0-9-]{0,63}\Z')
PATH = re.compile(r'research/provider/oci_trial_master_v1/tasks/[a-zA-Z0-9_-]+\.py\Z')


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def matches(pattern, value):
    return type(value) is str and pattern.fullmatch(value) is not None


def fields(obj, names):
    need(type(obj) is dict and set(obj) == set(names.split()), 'schema')


def unique(pairs):
    out = {}
    for k, v in pairs:
        need(k not in out, 'duplicate JSON key')
        out[k] = v
    return out


def decode(raw):
    need(type(raw) is bytes and 0 < len(raw) <= 262144, 'document size')
    return json.loads(raw, object_pairs_hook=unique,
                      parse_constant=lambda _: need(False, 'nonfinite JSON'))


def blob(raw):
    return hashlib.sha1(('blob %d' % len(raw)).encode() + b'\0' + raw).hexdigest()


def timestamp(value):
    need(type(value) is str and len(value) <= 40, 'timestamp')
    t = dt.datetime.fromisoformat(value.replace('Z', '+00:00'))
    need(t.tzinfo is not None and t.utcoffset() == dt.timedelta(0), 'UTC required')
    return t


def reconcile(queue_raw, receipt_raw, queue_blob, receipt_blob, *, queue_revision, receipt_revision, now):
    """Return conservative states from a single immutable private snapshot.

    Revisions and blob pins must be obtained from trusted readback, not the
    documents themselves. Identical revision strings are not authentication.
    """
    need(matches(HEX40, queue_revision) and queue_revision == receipt_revision, 'snapshot revision')
    need(blob(queue_raw) == queue_blob and blob(receipt_raw) == receipt_blob, 'blob mismatch')
    now = timestamp(now)
    q, r = decode(queue_raw), decode(receipt_raw)
    fields(q, 'schema tasks'); fields(r, 'schema tasks')
    need(q['schema'] == 'albumist-private-task-v1' and type(q['tasks']) is list and len(q['tasks']) <= 32, 'queue schema')
    need(r['schema'] == 'albumist-private-receipts-v1' and type(r['tasks']) is dict and len(r['tasks']) <= 128, 'receipt schema')
    for k, rec in r['tasks'].items():
        need(matches(ID,k) and type(rec) is dict, 'receipt identity')
    out = {}
    for t in q['tasks']:
        fields(t, 'id path commit blob')
        k = t['id']
        need(matches(ID,k) and k not in out and matches(PATH,t['path']) and matches(HEX40,t['commit']) and matches(HEX40,t['blob']), 'queue identity')
        rec = r['tasks'].get(k)
        state = 'NO_RECEIPT_UNKNOWN'
        if rec is not None:
            try:
                need(rec.get('commit') == t['commit'] and rec.get('blob') == t['blob'], 'pin conflict')
                start = timestamp(rec['utc']); need(start <= now, 'future start')
                s = rec['status']
                if s == 'STARTED':
                    fields(rec, 'status commit blob utc')
                    state = 'LAUNCH_UNKNOWN'
                else:
                    need(set(rec) in ({'status','commit','blob','utc','finished_utc','exit_code'}, {'status','commit','blob','utc','finished_utc'}, {'status','commit','blob','utc','finished_utc','error'}), 'receipt fields')
                    end = timestamp(rec['finished_utc']); need(start <= end <= now, 'receipt chronology')
                    if s == 'SUCCEEDED':
                        need(type(rec.get('exit_code')) is int and rec['exit_code'] == 0, 'exit code')
                        state = 'LAUNCHER_SUCCEEDED_ONLY'
                    elif s == 'FAILED':
                        need((type(rec.get('exit_code')) is int and rec['exit_code'] != 0) or (set(rec)=={'status','commit','blob','utc','finished_utc','error'} and rec['error']=='local_execution'), 'failure code')
                        state = 'LAUNCHER_FAILED'
                    elif s == 'TIMED_OUT':
                        state = 'LAUNCHER_TIMEOUT_UNKNOWN'
                    else:
                        raise ValueError('unknown status')
            except (ValueError, KeyError, TypeError, OverflowError):
                state = 'RECEIPT_CONFLICT'
        out[k] = dict(state=state, dependency_release=False, retry_authorized=False)
    return out


def classify_legacy_worker(raw):
    """Only a schema-level observation, never execution or admission proof."""
    obj = decode(raw)
    need(type(obj) is dict, 'worker schema')
    schemas = {'albumist-privacy-stratified-pilot-v2':'PRIVACY_STRATIFIED_PILOT_VERIFIED',
               'albumist-blind-reference-packet-v1':'BLIND_REFERENCE_PACKET_VERIFIED'}
    need(obj.get('schema') in schemas, 'unsupported worker schema')
    timestamp(obj['utc'])
    if obj.get('status') != schemas[obj['schema']]:
        return 'LEGACY_NON_SUCCESS_UNBOUND'
    need(obj.get('scientific_release') is False and obj.get('model_tests_authorized') is False
         and obj.get('holdout_used') is False and type(obj.get('admitted_images')) is int
         and obj['admitted_images']==0, 'legacy scope conflict')
    return 'LEGACY_TERMINAL_UNBOUND'


def check_proposed_worker(raw, expected):
    """Proposed typed terminal envelope: identity binding only, not auth.

    Even a matching report never releases a dependency without an authorized
    independent verifier and actual artifact/remote-readback checks.
    """
    fields(expected, 'task attempt commit blob input config artifact')
    need(matches(ID,expected['task']) and type(expected['attempt']) is str and re.fullmatch(r'[0-9a-f]{32}',expected['attempt']), 'attempt identity')
    need(all(matches(HEX40,expected[k]) for k in ('commit','blob')) and all(matches(HEX64,expected[k]) for k in ('input','config','artifact')), 'expected pins')
    obj = decode(raw)
    fields(obj, 'schema task attempt commit blob input config artifact outcome scope scientific_release')
    need(obj['schema']=='albumist-worker-terminal-v2' and all(obj[k]==v for k,v in expected.items()), 'worker binding')
    need(obj['outcome'] in ('PASS','FAIL') and obj['scope']=='synthetic-technical-only' and obj['scientific_release'] is False, 'worker scope')
    return dict(state='BOUND_TERMINAL_UNVERIFIED', outcome=obj['outcome'], dependency_release=False)
