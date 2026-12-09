# BX316–320 — CUB paired resolution and oracle crop diagnostic (partial)
2026-12-09. Protocol frozen 3c8ca0fa2b519d0de0331e19f1ad6675216e86b4. External source tzler/birds @ 037aaf4f9d20a461397ef939d2bcca606c99e251, official CUB-200-2011 test flags, 16 species fixed before decoding. First test image per species, no replacement. All 16 images decoded; original dimensions 299–500 x 194–500 pixels. 96 actual paired inferences, zero failures. Original dataset https://www.vision.caltech.edu/datasets/cub_200_2011/ ; authors warn of potential overlap with ImageNet/Flickr pretraining. No claim of independence from training. Source pins, boxes, image SHA256, input hashes and full logits recorded, no source image redistribution. Individual rights pending.
| Model/arm | Full birds/animal | 32x32 birds/animal | Oracle crop birds/animal |
|---|---:|---:|---:|
| Small pooled raw |0/0|0/0|0/0|
| Small album raw |15/0|8/0|16/0|
| Small album + hierarchy |15/15|8/8|16/16|
| Half pooled raw |13/16|7/13|14/16|
| Half album raw |13/0|7/0|14/0|
| Half album + hierarchy |13/13|7/7|14/14|
Small album bird cutoff 0.5, half 1; unequal operating points. Half pooled full-to-tiny bird: 6 retained, 7 lost, 1 gained, 2 neither; full-to-crop: 12 retained, 1 lost, 2 gained, 1 neither. Resolution sensitivity on this sample, not proof of CIFAR error causes. Oracle box is not an automated crop. Framing/aspect may change. Positive-only, no precision/false positive estimate; no album intent or selection.
Independent stored-logit checks: {"images":16,"logit_range_values":96096,"class_ranks":192,"decisions":384,"summary_records":24,"paired_transition_records":32,"scope":"Independent stored-logit replay; no official runtime or pixel reexecution."}. Local wrapper added, not yet run in local checkout. Actual connector inference and independent stored-output check executed. 90 committed media unchanged; 56 additional external actual test files, 176 inference runs across CIFAR and CUB. Stronger models, high-resolution multilabel negatives, owner intent, rights, full integrated pipeline and official runtime parity open. No product edits, costs, CI or numbered closure.
