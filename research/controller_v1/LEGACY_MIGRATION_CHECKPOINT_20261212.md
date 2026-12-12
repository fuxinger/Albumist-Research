# Legacy archival migration checkpoint — 2026-12-12

Offline development on branch collab/master-controller-v1-20261212. Starting controller commit a41ab2ca41627f64b9b3337feea374a8a838cc91, research main e66d155c83e7c707f3ee5c26c4812c6f9181375f. No live installation or new authorization.

## Actual execution
Linux sandbox Python 3.13.5, SQLite 3.46.1. Existing controller_core.py, proof_ledger.py and handover.py local Git blobs checked against prior pins. Command from /tmp/controller-auth: python -m unittest -q.
- Baseline full regression: 133 tests, 3.275 seconds, OK.
- Final full regression: 148 tests, 3.156 seconds, OK, exit 0.
- 15 new test methods, not 148 new experiments. Synthetic local fixtures only.
New local git hash-object results independently matched GitHub readback:
- legacy_import.py: 7ca679a4c47d9b1412a5b6f7009215688748b1be, commit 0b2df3a8510d483bb528265c2ff3bd9eda2cf3a9
- test_legacy_import.py: ef11a8cae61a63d8c8e1dbec4b6cdf9137dfea5c, commit 17b44bd5970a61f21c83a6d20768c5d6e5160080

## Implemented
Fresh ArchiveLedger variant extends ProofLedger. Exact local/published/queue/reconciliation byte bundle, external expected digest at import, strict JSON and schema checks, existing handover reconciliation, explicit quiescence assertion. Archive, ID index and manifest inserted atomically. No legacy launcher success promoted to new verified task. Historical IDs excluded from new plan via trigger. Archive content and index rechecked inside task reservation. Old class denied accidental claim, old proof ledger with existing plan rejected, changed/frozen archive denied, rollback advisory refuses old history after new claim or above 128 historical entries. Tests cover exact byte preservation, duplicate import, failed import rollback, digest mismatch, divergent histories, unknown quiescence, historical ID collision, reopen, tamper, missing index, old class and rollback. Existing source fixtures unchanged.

## Release blockers
This is archival import into a fresh database, NOT a unified migration of populated ProofLedger/EvidenceLedger schemas, not a live Oracle migration. Existing plan migration remains rejected. Fixture reconciliation and quiescence flags are not independently authenticated actual host evidence. Stored digest/triggers are not a security boundary against a privileged database writer; external trust anchor at reopen, authorized independent reconciliation, real source snapshot, actual local journal and detached worker checks still needed. Historical exact ID reuse is blocked, but semantic duplicate work using different IDs is not automatically detected. Legacy Git SHA-1 and new SHA-256 task identifiers require explicit mapping. Current legacy validation is conservative; unsupported IDs or unresolved historical records block import rather than being silently discarded. No actual provider execution, authenticated publication, migration to live server, independently reviewed production release, or portable host recovery verified. Rollback result always denies activation.

Latest scheduled coordinator read actual research material but again did not implement/test/commit its proposed follow-up; this foreground branch is not evidence that scheduler works. Next: review the archive/import contract and consolidate populated prototype schemas with a versioned migration, external trust pins and actual read-only target validation. Do not duplicate dispatch or relax scientific gates. No queue, server, IAM, production app, automation, private data export or additional personal cost changes. All existing research mandates, rights/privacy and owner photo approval unchanged.
