# Read-only Oracle receipt adapter — offline checkpoint, 2026-12-12

Starting branch bbdea0c611de3a5c61b1d8df7b8004b2bb6e43fa. Current research main inspected. Existing public worker and private receipt schemas inspected read-only after confirming private repository visibility. No private payloads, private pins, derived data or identifiers reproduced in this report or tests.

## Implemented
- Read-only reconciliation of bounded queue/receipt JSON, duplicate keys rejected, exact Git blob identity, common immutable snapshot revision, task path/ID/commit/blob binding, UTC chronology and launcher status/exit-code consistency.
- Unknown, missing, timed-out, failed and successful launcher states differentiated. None automatically authorizes a retry or releases a scientific or technical dependency. Independent rows remain classifiable when a receipt conflicts.
- Two historical worker report schema shapes inspected. Historical terminal status does not identify a unique worker attempt and source/input/configuration binding; classify as legacy unbound, never auto-promote. This does not invalidate separately established historical scientific or technical evidence.
- Proposed worker terminal contract requires explicit task, attempt, source, input, configuration and artifact identities; still unverified until real artifact, origin and independent review/readback are authenticated. Proposed contract is not installed.

## Actual tests
Linux sandbox Python 3.13.5, command python -m unittest -v in /tmp/controller-auth, 56 tests in 0.147 seconds, OK. 25 new adapter tests plus 31 proof/ledger regression tests. Previous 48 tests from other checkpoints not rerun here. Five previously tested proof/ledger file Git blobs rechecked locally before the run. New exact tested files:
- oracle_receipt_adapter.py: commit a447d329f2ed984680752d35fdd798e4cbb3fd28, blob 5e64a10e650dcc6d746b7399ee0246c5ec15b96d
- test_oracle_receipt_adapter.py: commit 4c371c45c8962c5152841e391b3982f991f227db, blob f646ab5a252f3667bde703e8a4b70a07c5218261
Both local git hash-object results matched GitHub readback. Fixtures invented, no provider calls in tests.

Separate actual read-only check of private queue and launcher receipts pinned to one immutable main revision: all currently queued IDs unique and matched successful launcher receipts by exact commit/blob. No worker-completion or dependency-release inference. This connector-side comparison is NOT execution of the Python adapter on the private bytes. Two existing worker terminal schema shapes lacked explicit attempt binding. No data copied to public Git. No live journal verification or installed-host inspection.

## Remaining
Actual connector acquisition/verified origin and worker attempt binding, actual authenticated result publication/readback and independent reviewer, trusted resource/cost preflight, complete ancestry integrity, legacy/outbox migration and portable restore, full prior regression, independent review and authorized shadow/canary. The adapter does not communicate with Oracle itself. A SHA-1 Git blob check is a content check, not authorization. A reported common revision must be established by the trusted acquisition layer. Historical reports remain historical evidence; do not rerun simply to force a new receipt. No new queue, dispatcher, automation, server, IAM, production writes, private data transfer or additional personal cost. Scientific mandates and owner photo approval unchanged.
