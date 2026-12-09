# BX316–320 — independent-source low-resolution challenge (partial)
2026-12-09. Preregistered 991b3411848769140d3c70c6f01c1a01447fc1c4. 40 real JPEG files from pinned CIFAR-10 test mirror (YoongiKim/CIFAR-10-images d7d05618061fe37d830fb0419063d113c575ccbc), four deterministic IDs in each of ten supplied classes; all decoded and inferred by both existing actual MobileNetV1 checkpoints, 80 successful inferences, zero failures. Source file SHA256, blob, size, dimensions, resized input hashes and complete logits retained. Source conversion and original training overlap not independently audited. Original dataset https://www.cs.toronto.edu/~kriz/cifar.html . 32x32 thumbnails, object label proxy only, not natural personal album intent or representative full-resolution evaluation. Animal task includes domestic animals; bird is a subset. Other album tasks not evaluated because labels are not exhaustive. No source pixels redistributed; individual rights pending; 90 committed media unchanged, 40 additional externally pinned files actually tested.
## Frozen results
Both models reuse original thresholds and class mapping with no new calibration.
| Model / arm | TP/28 | FP/52 | Exact sets/40 |
|---|---:|---:|---:|
| Small pooled |0|0|16|
| Small album-specific |0|1|16|
| Small album + bird closure |1|1|16|
| Half pooled |15|1|27|
| Half album-specific |0|1|16|
| Half album + bird closure |1|1|16|
Pooled half model improves recall, but both pooled arms detect 0/4 bird labels. Half pooled animal proxy 15/24, zero false animal positives on 16 vehicles; one frog incorrectly assigned birds. 25/40 images abstained. Closure adds no benefit to half pooled; album-specific closure propagates incorrect bird evidence into coincidentally correct animal membership. No selection; small sample, very low resolution, unknown pretraining overlap, mutually exclusive source labels, no owner-intent truth. Preserve evidence of failure instead of retuning. 
## Verification
Independent sort-based competing-class rank computation and separate confusion recount: {"images":40,"logit_values_range_checked":80080,"class_rank_checks":160,"query_decisions":320,"summary_records":8,"scope":"Independent stored-output replay; not a second pixel inference"}. Pinned raw batches and results in Git. New local replay wrapper and shared pipeline registration, not yet executed as a whole; no fresh offline wrapper because external images not mirrored. Connector batch runner executed actual inference. Official TFLite parity, stronger contemporary models, high-resolution independent multi-label album test and integrated pipeline remain open. No costs, CI, product changes or numbered checkpoint.
