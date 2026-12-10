#!/usr/bin/env python3
"""Read-only evidence watchdog. No launches, retries, model admission or paid actions."""
import argparse, fcntl, json, sqlite3
from pathlib import Path
import local_master_30k as master

TERMINAL = {'success', 'error', 'internal_error', 'stopped'}
ACTIVE = {'running', 'pending'}

def inspect(root, provider_status, age_seconds=0):
    root = root.resolve()
    result = {'provider_status': provider_status, 'model_tests_authorized': False,
              'additional_cost_allowed': False}
    def done(status, action, **extra):
        return dict(result, status=status, action=action, **extra)
    if provider_status in ACTIVE:
        return done('CHECK_ACTIVE' if age_seconds > 3 * master.CYCLE_SECONDS + 300 else 'ACTIVE',
                    'check actual run; never launch another writer')
    if provider_status not in TERMINAL:
        return done('UNKNOWN', 'obtain actual provider terminal status')
    out = root / 'master30k_local_master'
    db = out / 'queue.sqlite'
    if not db.is_file() or not (out / 'writer.lock').is_file():
        return done('NO_QUEUE', 'inspect provider outputs; no blind retry')
    try:
        with (out / 'writer.lock').open('rb') as lock:
            try:
                fcntl.flock(lock, fcntl.LOCK_SH | fcntl.LOCK_NB)
            except BlockingIOError:
                return done('WRITER_LOCKED', 'reconcile actual writer; no new run')
            with sqlite3.connect(db.as_uri() + '?mode=ro', uri=True) as conn:
                jobs = conn.execute('SELECT revision,input,status,receipt,error FROM jobs ORDER BY rowid').fetchall()
            if not jobs:
                return done('NO_JOBS', 'inspect provider preflight output')
            for rev, raw, state, digest, error in jobs:
                before = json.loads(raw)
                master.need(master.key(before) == rev, 'queue revision mismatch')
                master.need(state in ('success','running','blocked'), 'unknown queue state')
                if state == 'success':
                    receipt = (out / (rev + '.json')).read_bytes()
                    master.need(master.sha(receipt) == digest, 'immutable receipt mismatch')
                    j = json.loads(receipt)
                    master.need(j['initial_journal_sha256'] == before['journal'] and j['initial_rows'] == before['rows'], 'receipt wrong revision')
            rev, raw, state, digest, error = jobs[-1]
            if any(j[2] == 'running' for j in jobs[:-1]):
                return done('UNRESOLVED', 'reconcile all earlier running leases')
            if state == 'running':
                # Only a persisted immutable receipt plus live readback supports reconciliation.
                path = out / (rev + '.json')
                if path.is_file():
                    digest, progress, reason = master.validate_result(root, json.loads(raw))
                    if master.sha(path.read_bytes()) == digest:
                        return done('RECEIPT_RECOVERABLE', 'external reconciler may close lease after verification', revision=rev, receipt_sha256=digest, progress=progress, reason=reason)
                return done('UNRESOLVED', 'inspect interrupted cycle; no repeat', revision=rev)
            if state == 'blocked':
                return done('BLOCKED', 'diagnose specific error before changed-input dispatch', revision=rev, error=error)
            j = json.loads((out / (rev + '.json')).read_bytes())
            data = j['acquisition']['value']; audit = j['audit']['value']
            before = json.loads(raw)
            stats = dict(rows=data['physical_unique_jpeg_candidates'], screened=audit['screened_total'],
                         added=data['added'], overlap_seconds=j.get('overlap_seconds'), revision=rev)
            if data.get('halt_reason'):
                return done('SOURCE_HALT', 'respect source stop; review alternative lawful source', **stats)
            actual = master.evidence(root)
            master.need(actual['journal'] == data['journal_sha256'] and actual['chain'] == audit['checkpoint_chain_sha256'] and actual['screened'] == stats['screened'] and actual['rows'] == stats['rows'], 'latest state does not match receipt')
            if stats['rows'] <= before['rows'] and stats['screened'] <= before['screened']:
                return done('NO_PROGRESS', 'change acquisition or audit input before next dispatch', **stats)
            if provider_status != 'success':
                return done('TERMINAL_WITH_PROGRESS', 'reconcile provider failure before next dispatch', **stats)
            return done('PROGRESS', 'reconcile terminal receipts, then plan next distinct task', **stats)
    except (OSError, ValueError, KeyError, TypeError, sqlite3.Error) as exc:
        return done('EVIDENCE_ERROR', 'repair or reconcile evidence; no launch', error=str(exc)[:250])

if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--root', type=Path, default=Path.cwd())
    p.add_argument('--provider-status', required=True)
    p.add_argument('--age-seconds', type=int, default=0)
    args = p.parse_args()
    print(json.dumps(inspect(args.root, args.provider_status, args.age_seconds), sort_keys=True))
