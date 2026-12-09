# Compact measurements (derived; raw results and negative findings in deltas)
Historical pin 6b3646546a98bddc542591f2c8f9427b814389b4: all 1220 files verified. New full Core build failed signal 9. Only original AssetSnapshot.usableLocation and GeoMath.distance executed, 9360 points; no full TripDetector comparison.
## BX280 — Home radius evidence, 156 generated libraries x 60 assets
| Method | Test Brier | Stress Brier | Test accepted / wrong | Stress accepted / wrong |
|---|---:|---:|---:|---:|
| Original point predicate (raw coverage) | .09757 | .13319 |2771/144|2266/146|
| Nearest time | .10389 | .13667 |0/0*|0/0*|
| Logistic | .09461 | .12884 |2709/122|2219/126|
| Own HMM | .06936 | .09112 |3120/137|2953/185|
* Discrete scores failed development 5% conditional error gate; both point and nearest reject all at calibrated gate. Raw original point shown to avoid misleading comparison. Test/stress each 3600 observations, synthetic. HMM stress 6.26% conditional error; quick regime 41/497 errors vs logistic 3/405; systematic bias 107/532. Not overall trip membership, no winner selected.
## BX285 — 128 generated paths, 12240 withheld points
| Method | Test macro MAE km | Stress macro MAE km |
|---|---:|---:|
| Nearest |1.078116|6.215197|
| Linear |.147339|3.321032|
| PCHIP |.094937|3.572898|
Assumption-bound radius valid for all 4128 normal hidden points, violated in 59/5359 stress points. 1km bound rejects all because sample gap >=1min and maximum speed assumption alone gives 1.5km. No practical route confidence proven.
## BX290 — stop diagnostic (216 test and 216 stress windows)
| Method | Test TP/FP/TN/FN/unknown | Stress TP/FP/TN/FN/unknown |
|---|---|---|
| Endpoint |72/72/72/0/0|70/71/73/2/0|
| Diameter |72/24/120/0/0|45/24/120/27/0|
| DBSCAN |72/84/60/0/0|53/47/97/19/0|
| Bounded |4/0/120/0/92|0/0/120/21/75|
No strong recall from bounded rule; assumptions fail in stress. Fixed windows, not full episode segmentation or actual human stay.
Independent arithmetic and consistency checks PASS 76464 method decisions, 12 exhaustive HMM short prefixes, 860 generated cases (not independent real samples). Full hashes in BX290/verify.json. No native, real, neural or commercial validation. No extra runner.
