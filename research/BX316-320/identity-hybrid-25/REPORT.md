# BX316–320 — identity-hybrid-25: independent class/leaf diagnostic
Pre-existing anchor 0779baabcbd452e56f282a6e9aba073ccdd24919. Preregistered fc8798e5e528bae8c370286536251b01ddedbfba; implementation frozen d757f21a822db7b70bf754f15c62e94089743450, selection fixed cb6a9d1c54e16e577f88217a8ddcb49f094e9d2d before pixel access. Original PlantVillage RGB bytes, source 7f7ecc7e1eaca78107e3affe7cb5abd9427e139a, CC BY-SA 3.0, attributed in every batch. Two previously uninspected classes, four physical leaves per class, two views per leaf. Controlled crop/disease images, not personal-photo realism. No tuning on this set.
## Actual acquisition and execution
Four batches of four photos: c8516315cc5d72f260d1df695a7f971f62423e7f, 4105453de01cbce8953e2c4332023b70ed3d7c53, f0276ca173b1fcdd359c3bccde1b3dae1f59fc00, a551fa4eddd25ae3494ce410413df1bbadb91717. 324844 new bytes, exact source/destination Git blob, strict JPEG decode, SHA256, 16 committed photos and destination readback. An initial oversized connector batch exceeded its tool-call limit without ref movement; subsequent four batches succeeded. Execution bundle ba1c680c1d130a7406eddff5ff2c28f40c95384d, actual connector-JS comparison e45d97dd3f117447243b835ccd4e084d1196110b; pinned jpeg-js decoder 1982481806e5fe29bd38cb008297f35731ade20b. 120 pairs: 8 same-leaf positives, 48 different-leaf same-class hard negatives, 64 cross-class negatives. Seven arms on identical inputs.
| Arm | Within-class AUC | Strict within-class top1 /16 | Strict global top1 /16 | Both views correct /8 leaves |
|---|---:|---:|---:|---:|
| Global RGB histogram | .750000 | 8 | 8 | 3 |
| dHash | .384115 | 1 | 1 | 0 |
| Equal global+dHash | .494792 | 1 | 1 | 0 |
| Quadrant RGB | .471354 | 1 | 0 | 0 |
| Spatial gradient | .440104 | 0 | 0 | 0 |
| Equal quadrant+gradient | .473958 | 1 | 0 | 0 |
| Equal global+gradient | .703125 | 7 | 7 | 2 |
## Independent verification
17 prior git1000 listed manifests scanned with no matching SHA256 (df15985f15e03f1a4f057a32c88053989deb1dfa); five older target manifests and 115 prior physical media blob IDs also no overlap. Rank-sum AUC, sorted strict ranking, pair labels, range and fusion arithmetic: 120 rows, 840 score-range checks, 402 arithmetic checks (00dbe95939c8126818a8cd71d3eac02f27b2af4b). Three deliberate corruptions rejected (wrong label, altered fusion, self-pair); actual tree 129 photos, two videos, 41 dedicated photos (844bd8aec7fe7a838b0ee2cabff7826619b2b109). This is an independent metric audit, not a separately implemented pixel feature extractor.
## Decision for Claude
Do not promote equal-weight spatial/gradient/dHash fusion on these results. Global color is the strongest tested arm here but still misses half the queries, and is not an Albumist or SOTA comparison. Pair observations are correlated and only eight leaf identities are represented. Next: frozen stronger neural descriptors/local geometric matching on independently sourced natural scenes, calibrated conditional fusion with separate development/validation/holdout and original Albumist comparison. Do not select or tune a product method on this diagnostic. ALIKED/LightGlue and modern semantic arms remain open; no new model inference, product write, CI or cost. No new numbered acceptance; 1959 more dedicated real photos needed.
