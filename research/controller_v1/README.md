# Albumist Master Controller V1 — offline prototype checkpoint

Status: **offline prototype, NOT approved for deployment**. Base main `98335d90a763d87e6f4deeaa6e32a29392c76099`. Follow the binding AUTONOMOUS_RUNNER, REVIEWED_SAMPLE_PLAN, METHODIK, TEST_ARCHITECTURE_CONTRACT and latest owner decisions. This branch is a foreground implementation, not evidence that the scheduled coordinator works. No changes to the live Oracle runner, queues, provider accounts, IAM, production app, costs or photo data.

## Implemented
- Typed, immutable bounded technical-only DAG; SHA-256 bindings to purpose/code/input/configuration; cycles, missing prerequisites and duplicate exact experiment identities rejected.
- Local transactional SQLite ledger; single active reservation across concurrent connections; durable event history; claim, launch, unknown, terminal, evidence verification states; only verified successful prerequisite releases dependents.
- Per-candidate gate selection; missing/stale/negative cost, resource or review assertion blocks that candidate without blocking unrelated eligible pending candidates. Unknown active execution conservatively blocks all new claims until reconciled.
- Strict terminal metadata/attempt/plan binding; no automatic retry after uncertain launch.
- Consistent SQLite backup and local restore fixture.
- Offline legacy handover manifest: matching histories, explicit quiescence and terminal reconciliation, pin consistency; rollback to frozen old journal refused after changed history or beyond old 128-record capacity. This is validation, NOT an actual migration.

## Actual reproducible local tests
Local Linux sandbox, Python 3.13.5, SQLite 3.46.1. From research/controller_v1:
```sh
python -m unittest -v
```
Actual terminal output: 28 tests, 2.026 seconds, OK, exit 0. First core-only run 17 tests, 1.015 seconds, OK. No private inputs; all fixtures invented. Four exact locally tested Git blobs were independently fetched and matched:
| file | source commit | Git blob |
|---|---|---|
| controller_core.py | 8d5690364e35206b412b113dd8a40857a40bb85a | 76830fa2e73ad8c939b924fa1b756fbb612618d6 |
| test_controller_core.py | 88208a151485b008d9ce4171f3d86665bdd92b36 | 26bf64124bc19d1ce24d2e573e427f7a85d309e5 |
| handover.py | 975edc31f25657c34eb59a1fae9957ac4fbd7859 | 4b2d46fb56c9382ca0e7ad7a686a2b2b22f0cdb8 |
| test_handover.py | 6b14a8e387d4ab5d15002baf7148936f97e8747b | 75c39c150d1f8ff1b60dd947b80e5b97b4000df2 |

Coverage includes 160 simulated terminal+verified tasks (not research experiments), two competing SQLite connections, transaction rollback, backup/reopen/no replay, two real child-process abrupt exits (before and after commit; exit codes 48 and 47), old-journal divergence, unknown outcomes and rollback refusal. This is bounded technical evidence, not power-loss, distributed, provider or scientific certification.

## Outstanding release gates / next work
1. Independent review of this branch; strict runtime schema, immutable plan version evolution, canonical experiment identity beyond exact purpose text, trusted preflight source and fresh authorization checks at actual launch. The current boolean gate/evidence values are fixture assertions, not provider or independent reviewer authentication.
2. Actual approved adapter and reconciliation of real worker outcomes, durable publication/outbox, resource locks and worker identity, deadline/cost checks, authenticated artifact validation, recovery of unknown attempts only with evidence. No arbitrary shell or self-generated code execution. No new dispatcher. Current ledger intentionally does not launch a program or connect to a provider.
3. Migration and backup hardening: validate/retain actual historical records and source pins, prevent backup destination overwrite and unsafe paths, protect ledger and event history, atomic migration with compatible rollback; actual local journal and installed runner identity not yet inspected. Real crash/kill, full-disk, disk corruption, network interruption, concurrency, restart and restore tests on target environment. Current backup only tested on fresh temporary destination.
4. Read-only shadow planning on existing host after review, then one bounded authorized technical canary with actual receipt and no overlapping writer. Only after independent acceptance replace existing runner through approved installation route. Direct authorized administrative route not verified. Do not use the queue as a general administrative channel.
5. Portable backup/restore on an authorized alternative destination by the existing Jan 4/Jan 6 continuity plan, no private media transfer without permission; no automatic Oracle shutdown or additional costs. No paid API or infrastructure.

No actual research admission or real model runs; all 14 suites, 3 rounds, R2 >=10 new distinct methods, R3 >=10 further AI methods, common approved corpus, independent references/holdouts, device and Claude review remain binding. 50k planning only; owner photo approval unchanged. Do not represent these fixture tests as scientific research results. Do not merge or deploy this branch merely because the tests pass.
