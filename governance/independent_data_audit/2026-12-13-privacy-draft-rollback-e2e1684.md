# Independent privacy draft durability audit — 2026-12-13

Scope: public source and independently generated temporary SQLite fixtures only. No private photos, logs, reviewer data or derived corpus information. Baseline main 4a192e750da9a889c682e242da7b4d5bb1a1b0c3. Target research/testsuite/master10k/privacy_review_draft.py, blob e2e16844f7cdcbff33096d4a2846c4503e7d6998. Related session code blob 43959e6e5374ec7e0507d309278f06df5c94e87a; draft tests blob ac598aa4b669abb5b2d0930020bb0c9e0eae619d.

## Finding: authenticity is not freshness or durability

The HMAC authenticates scope, revision and payload. The current revision exists only in the same SQLite row. Restoring a previously authenticated row requires no signing key; deleting the row is indistinguishable from a new draft. The local stale-revision check correctly rejects a concurrent stale writer against the current row, but cannot detect restoration of an older valid row. This is relevant to the stated database-only tampering model and ordinary backup/recovery. The source correctly disclaims protection against a privileged host and does not claim that a draft is a final independent review. This finding does not allege real tampering, final importer bypass, false admission or actual reviewer involvement.

Actual execution: Python 3.13.5, complete original module copied locally and Git blob SHA1 independently recomputed, exact match e2e16844f7cdcbff33096d4a2846c4503e7d6998. Six observations in a single temporary fixture: restart restored revision 2; stale append rejected; altered payload rejected; replay of authentic revision 1 accepted; a different second decision accepted after replay; deletion of the draft row returned revision 0. No production data was accessed or changed.

## Minimal replay

Run with the pinned public module on the local import path. All mutations below apply only to a newly created temporary synthetic database.

```python
import sqlite3, tempfile
from pathlib import Path
from contextlib import closing
from privacy_review_draft import DraftStore
with tempfile.TemporaryDirectory() as d:
    p = Path(d)/'draft.sqlite'
    a,b = 'a'*64, 'b'*64
    def store():
        return DraftStore(p,b'k'*32,principal='fixture',
            receipt='c'*64,packet='d'*64,mapping='e'*64,
            retained='f'*64,tokens=(a,b))
    s = store()
    assert s.load() == (0,{})
    s.append(0,a,'clear')
    with closing(sqlite3.connect(p)) as db:
        old=db.execute('SELECT * FROM review_drafts').fetchone()
    s.append(1,b,'restricted')
    assert store().load() == (2,{a:'clear',b:'restricted'})
    try:
        s.append(1,b,'clear')
    except ValueError:
        pass
    else:
        raise AssertionError('stale writer accepted')
    with closing(sqlite3.connect(p)) as db,db:
        db.execute('UPDATE review_drafts SET payload=?',(b'{}',))
    try:
        store().load()
    except ValueError:
        pass
    else:
        raise AssertionError('unauthenticated payload accepted')
    with closing(sqlite3.connect(p)) as db,db:
        db.execute('INSERT OR REPLACE INTO review_drafts VALUES (?,?,?,?)',old)
    assert store().load() == (1,{a:'clear'})
    assert store().append(1,b,'clear') == (2,{a:'clear',b:'clear'})
    with closing(sqlite3.connect(p)) as db,db:
        db.execute('DELETE FROM review_drafts')
    assert store().load() == (0,{})
```

## Coordinator remediation and acceptance contract (proposal, not deployed)

1. Retain the current HMAC and transactional compare-and-swap. Add a separately protected monotonic revision/digest anchor with an explicit initial registration and finalization state; another row in the same restorable database does not establish anti-rollback. Establish the trust boundary and recovery policy first. This need not require a paid service.
2. Use a recoverable commit protocol between draft and anchor, with explicit pending/committed states and fail-closed reconciliation after crashes. Never silently reset a known scope or generate a privacy decision to resolve inconsistency. If no independent durable anchor can be provided, explicitly label rollback detection unavailable and require trusted reconciliation before final submission after uncertain restoration.
3. Reconcile the current anchored revision and exact payload at submission/signing, and preserve the existing independent principal proof and final importer protections. A legitimate reviewer correction, if the protocol permits one, must be explicit, auditable and not a silent replay.
4. Acceptance tests: existing restart, concurrency, mutation, wrong-key and scope checks remain passing; old authenticated row and missing known scope detected; crash before and after each persistence boundary recovered or safely blocked; restored database and anchor disagreement blocked; finalized scope cannot silently become a new session; authorized recovery retains reviewer identity and complete decision provenance. Test restore with synthetic data before handling real reviews.

No changes to review or admission gates, owner authorization, corpus, product, queue, IAM, or resources. This report is an independent regression and implementation handoff only; no remediation claimed installed. No paid resources used.
