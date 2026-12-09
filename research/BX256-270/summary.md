# Compact results (derived; full output in archive)
OCR: 200 generated documents, 310 calls, 2280 role decisions. Columns correct / false / abstain (correct unknown counted separately when present).
| Test | Arm | Correct | False | Abstain | Correct unknown |
|---|---|---:|---:|---:|---:|
| 60 docs PSM11 | Flat |78|57|90|15|
| 60 docs PSM11 | Geometry |225|0|0|15|
| 40 stress docs | Flat |100|25|35|0|
| 40 stress docs | Geometry |80|23|57|0|
| 50 new docs | Flat |162|17|21|0|
| 50 new docs | Geometry |130|34|36|0|
| 50 new docs | Occurrence |150|24|16|10|
| 50 deskew docs | Raw occurrence |45|3|152|0|
| 50 deskew docs | Corrected |188|0|12|0|
Deskew angle mean/max absolute error 1 degree, ~42ms mean estimate, Linux concurrent timing. Known language, limited lexicon, favorable rows, no native or natural data.
Evidence fusion: 300 synthetic scenarios (actual earlier OCR outputs reused, not counted again), 1200 decisions:
| Arm | Correct | Wrong | Abstain |
|---|---:|---:|---:|
| Flat |69|120|111|
| Camera |120|120|60|
| Dedup |120|60|120|
| Strict |60|60|180|
New 450 scenarios, 1350 decisions:
| Arm | Correct | Wrong | Abstain |
|---|---:|---:|---:|
| Source |100|200|150|
| Target/revision |100|100|250|
| Root lineage |50|50|350|
Shared independent-labelled wrong roots remain 50/50 wrong even for lineage gate. 900 permutation/duplicate +50 conflict checks passed. 4830 stored decisions independently recalculated; not independent samples or pixel rerun. No model selection.
Raw SHA256:
- bx260/results.json 80560bad2947b5150fa47ad12db41cc1f02efe4ab8810496e4ec6edb11aa5b98
- bx260/stress.json 7398c4d711a79c7fce60590a36414ef2683fc6858a82c8fcb66c9845ff42bbda
- bx260/iteration2.json eca37bd5864bdad73c507c82af21794af8b47a66cecad3f51c35de0a6070c68e
- bx260/deskew.json b5414507a0a5eba4362f0bb8f414433e2b2275f2f4cfdc0942c2d2304c52102d
- bx265/fusion.json 6bc6e1a726c09139c383c956cb020cb4f08bbcfc26b977ca002126d3f3e39511
- bx270/graph.json 1126db8d5a4629b29aa132b1bcc2430a8e57545edb1226dae3e85267baef8cc6
