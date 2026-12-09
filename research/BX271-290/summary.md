# Compact derived measurements
156 generated libraries x60 observations; 128 paths, 12240 withheld points; 576 stay windows. 76464 stored method decisions (37440+36720+2304), 12 HMM short-prefix exhaustive comparisons. 1220 historic source file hashes matched; 9360 actual original Swift GPS outputs. Full Core build killed signal 9, no fresh full-detector comparison.
| Home-radius arm | Test Brier | Stress Brier |
|---|---:|---:|
| Original per-point |.09757|.13319|
| Nearest |.10389|.13667|
| Logistic |.09461|.12884|
| HMM |.06936|.09112|
Stress accepted/wrong: raw point 2266/146, logistic 2219/126, HMM 2953/185; HMM 6.26% conditional error exceeds dev cap 5%. Point/nearest tuned gate rejects all, not original product behavior. HMM worse quick regime than logistic. 
| Reconstruction | Normal MAE km | Stress MAE km |
|---|---:|---:|
| Nearest |1.078116|6.215197|
| Linear |.147339|3.321032|
| PCHIP |.094937|3.572898|
Bound 4128/4128 normal points inside, stress 5300/5359 inside, 59 violations; all 1km gate predictions abstain.
| Stay test | TP | FP | TN | FN | Unknown |
|---|---:|---:|---:|---:|---:|
| Endpoint |72|72|72|0|0|
| Diameter |72|24|120|0|0|
| DBSCAN |72|84|60|0|0|
| Bounded |4|0|120|0|92|
Stress bounded 0/0/120/21/75, assumption violations. No universal winner, no actual trip membership or real-data validation.
Raw SHA256: BX280/results.json a5666956d41d338fcaf00861a82f9a63a3167ba5fd7abc105599452540be1dad; BX285/results.json 9c5d88e097e19573848279edc038204f2bb4cdb0b3d20784682c2f240ade9065; BX290/results.json 11d5bcd092c50b05c681a4894af2678fd934b6bd113af0ed9f3db52d84cbc980.
