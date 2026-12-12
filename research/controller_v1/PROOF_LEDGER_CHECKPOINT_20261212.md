# Proof ledger checkpoint — 2026-12-12

Offline implementation, not a deployment. Starting branch 51a60a9ae2b9e013703397184f900e3d4a34c633. Original controller_core.py reconstructed locally and Git blob 76830fa2e73ad8c939b924fa1b756fbb612618d6 matched before modification.

## Actual executed tests
Linux sandbox Python 3.13.5. In isolated temp directory containing exact tested files: python -m unittest -v. First 23 per-control/role/dependency tests passed in 0.005s. Combined final run 31 tests passed in 0.131s, exit 0: 23 repeated plus 8 new SQLite integration tests. Earlier 48 tests documented in previous checkpoints were not rerun in this session. No real photos, provider secrets, remote jobs or private data involved.

| File | commit | exact locally tested Git blob |
|---|---|---|
| verified_controls.py | f7f99b75588561aadc9c1ce58fad84e71b6648b0 | c174fd540306f2bf616447b80842722946bfc9c2 |
| test_verified_controls.py | 1ea322452f04d32610a481cdb051f4807170fae6 | 7632c5a93a76e76ab9bd1ff8b475f04b81e7d587 |
| controller_core.py | d5149fab399c479439d0927b51778ee000720e8a | a029a3a3caa5ceea0a14bbc63777af410a644396 |
| proof_ledger.py | f404fd35abfb685bdfdb6c2e34db686f1d965fd7 | 0fbeea2ffca6119a99a3c0eacd21f778bb5a0a2f |
| test_proof_ledger.py | 5b6adafb81d396b5b4d55b539fd7799e5aa19ec6 | 99590ece12cd11e82219d557864b0f340a794626 |

All five blobs verified by GitHub readback against actual local git hash-object output. The new tests cover exact control ID set, missing/duplicate/foreign control, incorrect outcome, config/attempt/spec replay, byte tamper, duplicate JSON field, role separation, invalid signature and valid MAC with incorrect semantic binding; missing/failed dependency, actual SQLite reservation after full proof, tamper after reopening blocks dependent work, independent work remains reservable, old class denied by trigger, legacy migration denied, proof insertion rollback.

## Scope and limits
ProofLedger reuses existing reservation transaction via dependency hook. It retains actual result bytes and proof bundle and recomputes direct prerequisite proof before reserving dependent work. ProofLedger is a fresh fixture-only schema variant, not migration of existing outbox or live journal. Distinct test HMAC keys model worker/reviewer/publisher assertions but do not establish independently authenticated people, actual provider identity, real execution or real remote publication. A verifier with all symmetric keys can forge assertions. Connection marker only prevents accidental legacy API use; privileged database writers can defeat it. Direct prerequisite check is not a recursive integrity audit of every ancestor. Resource/cost/review preflight remains fixture assertion, not actual authorization. No automatic execution, real job submission or resource assignment implemented. Full previous regressions, durable actual publication/reconciliation, trusted key custody and provider identity, complete plan/ancestor integrity, safe migration/rollback, target-host shadow/canary and independent review remain required. Do not deploy or merge as production.

Next bounded task: design actual provider receipt adapter against authorized read-only evidence and existing worker schemas, fail closed for absent worker terminal, mismatched source/input/attempt, stale/unknown data; then full combined regression and shadow-mode integration review. Never execute arbitrary instructions from logs. Existing owner authorizations and scientific/cost/privacy constraints remain. No server, queue, automation, IAM, production app or additional cost changes.
