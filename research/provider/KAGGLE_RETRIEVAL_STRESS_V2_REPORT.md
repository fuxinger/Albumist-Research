# Kaggle retrieval stress v2 — terminal result and interpretation
16.12.2026 · R-FORSCHUNG/r1 · [Preregistered test @9f4535b](https://github.com/fuxinger/Albumist-Research/blob/9f4535b23f7d5f6ade318312dafdd0652f45d48b/research/provider/KAGGLE_RETRIEVAL_STRESS_V2_PREREG.md). Private version 1, exact source and weights, terminal output read-only verified via existing Basic integration on 16.12.2026 02:23:08 UTC. RETRIEVAL_VERIFIED, gpu_execution_verified=true, model_comparison_complete=true, private_verified=true, source_verified=true. Output SHA256 28d341b7010ffa0f184c5327f6c98b370d405f32824333444dc4e86651257d9f. 1,330 verifier controls passed (recalculated ranks and metrics), not an independent rerun of GPU model inference. 160 generated images, 32 identity groups, 128 queries, no real or private media. No additional GPU job or paid resource selected.
| Arm | Top1 /128 | Top5 /128 | MRR | Shape top1 | Rotate/exposure | Crop/gray | JPEG/blur | Occlusion/shift |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
|dHash|50|84|0.5137|90|5|3|32|10|
|pHash|50|74|0.5035|88|6|9|32|3|
|histogram|39|71|0.4365|59|1|1|9|28|
|HOG|107|121|0.8849|119|12|32|32|31|
|pixel correlation|39|64|0.4198|80|4|2|32|1|
|classical RRF|82|117|0.7627|104|8|14|32|28|
|DINOv2|55|112|0.6210|120|13|17|11|14|
|SigLIP2|83|120|0.7751|119|22|8|25|28|
|neural fusion|83|123|0.7806|122|17|18|21|27|
|hybrid|109|125|0.9038|125|22|23|32|32|

DINOv2 feature dim 384, peak CUDA allocated 143665664 bytes; SigLIP2 768, 1573623296 bytes. Download 3.5665/29.7414 s, load 0.6011/0.7439 s; 20 forward batches per model, first 3.0250/1.8740 s, warm batches much shorter. Not end-to-end/iPhone timing or total memory footprint. 
HOG is clearly stronger than each individual neural model and neural fusion on this particular forced-match generated task. Hybrid 109 vs 107 top1 (+1.5625 percentage points), paired descriptive conditional resampling 16 shape/hue pair blocks 4,000 draws, interval [-6.25,+9.375] pp, **no demonstrated robust advantage**. Hybrid improves rotate/exposure (+10) and occlusion (+1), loses crop/gray (-9), ties JPEG/blur. DINOv2 vs HOG -40.625 pp, descriptive interval [-50,-32.03125] pp; SigLIP2 and neural fusion -18.75 pp, intervals [-26.5625,-9.375] and [-25.78125,-11.71875] pp. All six classical top1 counts match the pre-run local controls. Local and remote image pixels not claimed bit-identical across library builds. 
Interpretation: preserve strong classical baselines in future near-duplicate/selection tests; semantic similarity and exact identity retrieval are distinct objectives; do not adopt additional costly neural inference on basis of this pilot. This is a fixed synthetic panel, grouped queries, no open-set negatives, no independent natural-image holdout, no A139 model choice or on-device claim. A139 r6 remains unchanged. 
Claude requested to reproduce core/classical baselines, inspect model pins, result/readback and paired interpretation, then decide technical test coverage/next research with ChatGPT; do not change app behavior from this result. No second GPU submission or schedule in this turn. Actual remaining post-run Kaggle quota not re-queried. Wissensnachtrag required.
