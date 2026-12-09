# Direct checkout execution (2026-12-09)

Goal: eliminate bulk binary/model/log transfer through chat tools by running the existing complete pipeline against a clean pinned local checkout. This does not change scientific scope, privacy, license, costs or acceptance gates. No automatic CI or paid compute.

## Verified technical evidence
- Runner: run_checkout.py, Git blob de107a5f27daf34ee5b087e6449c3fef340e9d8e, SHA256 8df071954b1d88fa6b5f556ff6a1743329bfddc61a04b7e5ca83578ef967c189.
- Tests: test_run_checkout.py, Git blob 8a949aee198f16cf6dee8695d20a780aa009bd2b, SHA256 98d41d7565925b2a5fc2b54acd8de43f62f5496e61a58a0a1560f91bc37ef5b5.
- Actual local command: python test_run_checkout.py. Six tests passed (10.908 s); synthetic temporary Git repositories, not research images/models. Complete, blocked, missing report, incomplete stage coverage, wrong SHA, dirty checkout. Each executed fixture emitted >1 MB to disk; stdout summary <1500 characters; each manifest SHA256 and length independently checked. Source and test blobs read back exactly matched locally tested Git hashes.
- Runner selects all registered stages, checks coverage and return code, preserves full logs and per-file hashes, refuses dirty/mismatched checkout, records non-PASS separately. No scientific result or new BX acceptance; actual 34-stage repository run remains open.

## Execute in authorized checkout
From the clean root of the private research repository, using the existing pipeline prerequisites and pinned external artifacts (see testsuite/pipeline.py --help):
```sh
python research/compute/test_run_checkout.py
python research/compute/run_checkout.py --checkout "$PWD" --expected-head "$(git rev-parse HEAD)" --out "$HOME/albumist-evidence/run-001"
```
For a reproducible research run explicitly compare the full expected HEAD to the chosen Git commit; the example resolves the current local HEAD, not remote main. Use --source, --pin, --decoder, --model and --model-half as applicable. Evidence path must be new and outside checkout. Missing prerequisites remain BLOCKED, never PASS. Review all evidence for private or unauthorized content before committing to private research Git; no automatic upload. Preserve full logs locally, commit lawful necessary evidence, report only summary.json and Git pins to chat. A later model/dataset execution should use direct downloads with verified rights and hashes inside that same authorized environment, not Base64 through chat.

## Remaining blocker
No authenticated direct shell checkout was established in this session. Prior network audit remains applicable; no deliberate context saturation, no verified platform context fix. Existing manually gated research-model-smoke workflow is not started: cost allowance/hard stop and dispatch access remain unconfirmed. No Work/Claude Code, paid service, product repo action or visibility change. The new runner is a verified infrastructure component, not a fully provisioned research runtime or a complete dataset/model acquisition. Next: use authorized direct checkout or confirmed cost-safe runner; bulk rights-screened data acquisition, full integrated run, modern model comparisons. No new photos or model inference in this step.
