# Master Controller V1 — verified offline engineering checkpoint / release decision

Decision: **HOLD live deployment; offline prototype regression PASS.** This is not a production release or authorization. Starting branch 4cc20f13cedf7d9d7a03bf5c95723acdb8694c04. Reviewed research main e66d155c83e7c707f3ee5c26c4812c6f9181375f. New development only on the controller branch; no production app, live runner, automation, queue, IAM, provider jobs, photo or billing changes.

## Reproduced full test suite
Actual Linux sandbox Python 3.13.5, SQLite 3.46.1. All previous source and test files restored/read locally with exact Git blob identity. Command from research/controller_v1: python -m unittest -q.
- Original combined regression: 104 tests, 2.646 s, OK.
- Added resource shadow decision and non-overwriting SQLite snapshot: 126 tests, 2.611 s, OK.
- Added plan integrity and complete transitive prerequisite proof checks: 133 tests, 3.225 s, OK.
- Final repeated full regression: 133 tests, 3.044 s, OK. All 15 tested Python file blobs below read back from immutable branch commit dce81cb2bf85b0a2a06afc30e5e65143a8807e31 and matched local git hash-object results (15/15). 29 new test cases over prior 104, not counting repeat runs. All data synthetic; no production or scientific tests.

| File | Final tested Git blob |
|---|---|
| controller_core.py | 32ef03a510c170c10b4a99035df309aa99e07da8 |
| evidence_outbox.py | 7b81587b95ee4fb07233e69360274e615f5cb1e2 |
| handover.py | 4b2d46fb56c9382ca0e7ad7a686a2b2b22f0cdb8 |
| oracle_receipt_adapter.py | 5e64a10e650dcc6d746b7399ee0246c5ec15b96d |
| proof_ledger.py | 2ca92900f4270b5de21290ed9a66308da4f8ae40 |
| release_policy.py | 7d34b612f14123ac12c6b0f487d84a0a3ad030c0 |
| test_controller_core.py | 26bf64124bc19d1ce24d2e573e427f7a85d309e5 |
| test_evidence_outbox.py | 966b5676b1fce89512aff6bc404742a5d5722d9c |
| test_handover.py | 75c39c150d1f8ff1b60dd947b80e5b97b4000df2 |
| test_oracle_receipt_adapter.py | f646ab5a252f3667bde703e8a4b70a07c5218261 |
| test_plan_integrity.py | da9e68d6cc35ba9217ab81ce0a0b618f9688af51 |
| test_proof_ledger.py | 99590ece12cd11e82219d557864b0f340a794626 |
| test_release_policy.py | cd78b733947ff56f271be0b897566175ddb84f3d |
| test_verified_controls.py | 7632c5a93a76e76ab9bd1ff8b475f04b81e7d587 |
| verified_controls.py | c174fd540306f2bf616447b80842722946bfc9c2 |

## New controls and remaining limits
Resource policy strictly binds a fresh observation to exact requested spec and resources, uses integer units, blocks unknown cost/credit, missing review, active writer, insufficient capacity or reserve and deadline overrun. It only recommends shadow eligibility for existing CPU and **always** returns dispatch_authorized=False. No actual provider eligibility authentication, real rates or hard cost cap; not a resource allocator. Snapshot writes a fresh local SQLite backup with no-clobber publication, digest, integrity and foreign-key checks; refuses existing destination, detects tamper, inspection is read-only. Trusted local directory assumed. This is not backup of media/external artifacts, active worker state, key custody or portability across actual hosts. Python 3.13 tested, other target Python/SQLite versions not tested. No restore activation.
Plan drift now checked against stored plan digest inside reservation transaction; malformed per-candidate preflight no longer blocks independent candidates. ProofLedger recursively revalidates entire prerequisite ancestry before reservation; corrupted ancestor blocks dependent but not independent work. The stored plan digest and SQLite triggers are not external trust anchors against privileged mutation. No externally authenticated plan pin, real key isolation, real provider publication or independent scientific approval. Earlier proof/outbox variants remain prototype schemas, not a fully unified live journal. No live dispatch or automatic retry.

## Live readiness decision
Current private logs visibility confirmed before read-only inspection. Current queue and launcher receipts reconcile by exact code pins, but launcher state does not establish worker quiescence. Health is available; actual remaining promotional credit still unreported by historical cost probe. No actual direct authorized administrative installation route, installed binary identity, end-to-end live worker attempt binding or independently reviewed cutover verified. Most recent scheduled coordinator did not produce new implementation/test evidence. Do not equate any of these with live readiness. No private payloads or private revision pins reproduced here.

## Binding release checklist (proposal; no execution or new permission)
1. Independent reviewer checks exact tested branch, threat model, schema compatibility and scientific/governance requirements; reproduce full suite on target architecture and runtime. Resolve trusted plan/role/identity/key custody and publication/readback design; no fixture keys in production.
2. Unify ledger and outbox schemas with a versioned non-destructive migration; retain complete immutable historical provenance and map legacy unbound reports to explicit unresolved states, never auto-promote. Verify local journal versus actual remote snapshot, full worker quiescence, migration counts/digests, no duplicated experiment identities. Hold claims during handover. Rollback must preserve new history; do not restore obsolete JSON if new attempts have occurred. Real target failure tests: disk full, abrupt kill, power loss or equivalent filesystem durability test, network outage, worker orphan, stale/unknown lease, conflicting writer, publication failure and repeated delivery.
3. Build authenticated provider acquisition and result adapters under current permissions, then actual resource lease and launch-time gate. No new resource or paid API, no upgrade, no IAM expansion. Current actual entitlement, remaining credit and scoped resource/cost/runtime evidence required. Existing private queue is not an unrestricted administrative channel. Unknown outcomes block, never automatic retry. Respect deadline without automatic server shutdown.
4. Existing authorized runner remains sole dispatcher. First actual read-only shadow on target, compare against pinned receipt snapshot; no tasks launched, no new cron. Then one reviewed bounded non-media technical canary through authorized route, validate actual worker terminal and artifacts, independent readback, duplicate prevention and safe rollback. No replacement until these are evidenced. Stop new claims when gates fail, not the host.
5. Establish actual backup/restore on an authorized alternative destination, with media/rights/references/evidence protected; existing Jan 4 backup and Jan 6 manual cleanup targets, no automatic shutdown. Do not publish private photos or derived data. No claim of portable complete deployment until restore proven.
6. Only after independent acceptance and established authorized installation route switch the one existing dispatcher atomically, reconcile actual first cycles and expose measured state in existing Mission Control (no new dashboard). Existing ChatGPT coordinator and audit remain until successor evidence and governance reconciliation; no competing dispatcher or new automation. No change to master dual-AI draft.

All 14 suites, 3 rounds, R2 >=10 new distinct methods, R3 >=10 further AI methods, approved common corpus and independent references/holdouts, privacy/rights and human/native/Claude review remain. Owner photo authorization unchanged; 50k planning only. No scientific result, app performance or award claim from this checkpoint. No additional personal cost from local tests and Git writes. Current billing cannot be guaranteed from stale cost probe. User interaction may be necessary only if the existing authorized access cannot satisfy installation and required actual account evidence. Next actionable work is independent review and a unified migration/provider contract; no repeat of unchanged local tests as a substitute for target validation.
