# BX229/230 – actual pilot, independent recalculation, limitations
21 installed image sources, 3 source/name/hash-disjoint groups of 7; 5 gallery and 2 excluded sources per group. 8 pixel transformations each, 168 queries, 840 real image-pair calculations and one extra distinct-capture stereo pair (23 source hashes total). Regular test: 40 transformed known-source queries, 16 out-of-gallery queries. 256x256 preprocessing. OpenCV ORB/SIFT with mutual ratio test and RANSAC; pHash/dHash/HSV and learned logistic fusion. Separate development/calibration/test. First run JSON boolean serialization failed; only bool conversion fixed and procedure rerun, no parameter changes. Raw evidence in external master.

| Method | Top1 / 40 | Correct accepted / 40 | Wrong accepted / 56 | Abstained / 56 |
|---|---:|---:|---:|---:|
| pHash |32|23|0|33|
| dHash |28|21|0|35|
| HSV |23|0|0|56|
| ORB |35|27|0|29|
| SIFT |33|30|0|26|
| Fusion |38|35|0|21|

Calibration acceptance 21/19/0/36/39/40 with zero wrong by threshold construction; fixed algorithm hyperparameters (not comprehensive optimization). All five extra correct fusion decisions over SIFT occur for clock_motion.png; other four positive families no gain. Independent crosscheck.py recomputed every aggregate; 3125 exact family bootstrap resamples, descriptive percentile range 0 to 37.5 pp around 12.5 pp mean. Five positive source families, no confirmatory interval. Known sample images, small galleries, no representative travel library.

Critical real stereo counterexample: motorcycle_left vs motorcycle_right are separate captures of same scene, not copies. pHash, ORB, SIFT and fusion all accept this pair as copy; fusion score 0.999779 (not calibrated probability). dHash/HSV reject but lower ordinary coverage. One pair cannot estimate false-positive rate. Geometric/semantic similarity can generate candidates, cannot establish source identity, event or attendance. No automatic deletion or definitive deduplication recommended. Existing app Vision, actual SSCD/DINO/SigLIP/Immich runs and independent natural image holdouts remain open.

decisions.csv: folds 0 development, 1 calibration, 2 test; C correct accepted, W wrong accepted, A abstained. Raw full scores, fitted model and source hashes in BX230 master BX229/results.json (SHA256 8fd2a5b9daa5299f4e4e64874cf219b8cc0097c4c9ebcfd449a38b704ab8ba8f). No app change or formal acceptance. Next: legal exact model artifacts/runtime, natural burst and same-instance pairs with independent sources, calibrated stronger baselines, native and commercial comparisons. Do not retune on this viewed stereo pair and claim independent validation.
