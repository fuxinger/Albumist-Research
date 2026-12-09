# Isolated research model smoke test

Manual-only workflow. Standard ubuntu-24.04 CPU runner, one model per dispatch, 20-minute job timeout, no cache/artifact storage or automatic push/PR/schedule triggers. Results are JSON in job logs and the run summary. No product repository access or Apple builds.

Before pressing Run workflow: confirm remaining included Actions usage and hard spending stop (or separate explicit Owner spending authorization). The cost_checked input is an attestation, **not** a billing API control. Unchecked input skips the runner job. The connector cannot read the account billing allowance or create a workflow dispatch. Do not change the production repo's settings.

Start with DINOv2 (88.2 MB weight); optional SigLIP2 (1.5 GB weight, additional tokenizer). Exact HF revisions and Apache-2.0 model metadata verified against source pages, weight SHA256 checked against pinned upstream LFS metadata at runtime, SigLIP2 also against independently recorded digest. DINOv2 weight digest now recorded from upstream LFS pointer; runtime must still verify it. Historical first-run pin superseded because its own README contained CC-BY-NC-4.0; corrected official revision ed25f3a31f01632728cabb09d1542f84ab7b0056 changes only README license. Runtime Apache gate stays enabled. Download allowlist excludes pickle and executable model code. No hosted inference API, no token, no private images. Dependency direct versions pinned, transitive dependencies not hash-locked; actual freeze logged. This is an exploratory isolated feasibility test, not a production model security/licence release.

Three generated shapes test real pixel inference, dimensions, finite outputs and variation; no real-world accuracy benchmark. Time and RSS reported for CPU, not native iPhone. Model downloads and setup still unmeasured. Next step after successful smoke: preregistered image benchmarks using independently licensed and annotated data; no new model selection from the smoke.

Sources:
- https://huggingface.co/facebook/dinov2-small/tree/8c0210022ead0e9012784aecff426ff6613bf835
- https://huggingface.co/google/siglip2-base-patch16-224/tree/0ad8c6e0ff16615356a08a1ad8c8bbc8930c434e
- https://huggingface.co/google/siglip2-base-patch16-224/blob/0ad8c6e0ff16615356a08a1ad8c8bbc8930c434e/model.safetensors
- https://docs.github.com/en/billing/how-tos/set-up-budgets
- https://docs.github.com/en/billing/concepts/product-billing/github-actions

First run 48198050173 failed at license gate before model download/inference. Corrected pin executed successfully in run 48200040747. Three generated shape images, actual DINOv2 forward; no model quality acceptance.

Correction source: https://huggingface.co/facebook/dinov2-small/commit/ed25f3a31f01632728cabb09d1542f84ab7b0056 ; https://huggingface.co/facebook/dinov2-small/blame/main/model.safetensors .

Successful run: https://github.com/fuxinger/Albumist-Research/actions/runs/48200040747. Evidence: ../BX236-240/dinov2_smoke.json. No SigLIP2 run yet.
