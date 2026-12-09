# Crop robustness and newly acquired natural title-family challenge — 2026-12-09

Supplement BX236–240, not a numbered package. Frozen original protocol at e8b5bc2528019fba695aad0e63fabbbd15da58cc. Natural JPEGs strictly decoded using pinned jpeg-js decoder blob 1982481806e5fe29bd38cb008297f35731ade20b. Original 13 photo development files, 18 catalog JPEGs cross-domain challenge, 10 coordinate/pixel transforms each, 310 correlated query rows. Four methods: D4 global hash, D4 crop bank, crop-bank normalized correlation (NCC), joint maximum of hash/correlation distances within same crop/orientation. 224 reference descriptors vs 8 original. Query crops not exactly on grid; no recompressed files, real edited-copy labels, independent model comparison or actual album intent. Same-source file transform positives, other-file negative proxy. Prior 169 hash comparisons (13 files x13 corresponding hashes) exact; no float discrepancy. Thresholds dev only selected .30/.25/.05/.25 under <=1% negative proxy acceptances. All 31 were existing media, some previously inspected; no untouched holdout claim.

| Method | Dev accepted/130 | Dev false accepts/1560 | ABO accepted/180 | ABO false accepts/3060 | ABO strict top1/180 |
|---|---:|---:|---:|---:|---:|
| Global |59|11|83|122|84|
| Crop bank |81|6|119|137|112|
| NCC |82|4|112|55|146|
| Joint |81|0|119|106|119|

ABO fitted false acceptance rates 3.99%,4.48%,1.80%,3.46%; all exceed the developmental 1% target in cross-domain data. NCC at old fixed .20 threshold has 2029/3060 false accepts; numerical distance scales not directly interchangeable. Same listing false accepts at fitted thresholds 18/180,17/180,3/180,15/180; different listing same known group 44/320,54/320,39/320,51/320. No winner or automatic duplicate action. Middle crop76 dev accepted global3/13 vs bank/joint13/13 and NCC12/13; extreme off46 dev global/bank/joint0/13, NCC2/13. On ABO crop76 global1/18, bank16/18, NCC15/18, joint16/18; off46 1/3/3/3 out of18. At fixed .20, dev crop76 previously 0/13 on original D4 (prior copy pilot); fitted .30 changes cutoff. Pooled gallery and variant details preserved in raw results, not retuned.

## Additional natural data and challenge
Six actual JPEG files acquired from pinned source mirror in 96426afbcb0c126705602474331910b20f65c2a4: 3 Main Range Track (Dhx1), 3 Scuol-Motta Naluns 15-09-2023 title family (Agnes Monkelbaan). 1,601,489 bytes total; source SHA256 independently computed before upload, all 6 reread from destination and verified SHA256/size/blob, strict decoded dimensions match manifest. Source CC0 declaration, individual Wikimedia pages inaccessible, item-level rights review unresolved. Title/author family is a proxy, not proven event, order, exact place or actual human trip truth. Protocol frozen at 5a6eb77071f7143d75053749eb6ef780ae22ca72 before decode; 6 sources, 60 correlated transformed queries, gallery 37, thresholds frozen unchanged.

| Method | Accepted/60 | False accepts/2160 | Strict top1/60 | Middle crop accepted/6 | Extreme off46 accepted/6 | Same-family nearest/6 |
|---|---:|---:|---:|---:|---:|---:|
| Global |26|31|27|1|0|1|
| Crop bank |40|13|39|6|0|3|
| NCC |41|5|53|6|2|1|
| Joint |40|6|41|6|0|0|

Same-family negative accepts 0/120,1/120,0/120,0/120. NCC reduces false accepts vs global for new data and ranks better, but only 41/60 accepted and 2/6 extreme crops. Family-neighbor results weak; do not equate copy descriptor with place/event or album semantics. New natural family sample small and correlated, no population estimate. More varied independent data, strong local features (SIFT/ORB with geometry), SSCD/other permitted actual neural models and calibrated abstention remain needed. Crop bank cost increase significant in descriptor count, no native timing/energy claims. No current product writes, paid services, CI or integration decision.

## Evidence and repeatability
310+60 query rows, 7270+2220 file-pair records (4 distances each), independent alternate bit-popcount and quantized correlation replay: 29080+8880 distances, 176+48 aggregate checks, 1628480+497280 window comparisons. Stored features, raw scores, code, preregistration and independent check retained. Reproducible stored-score verifier, distinct from fresh decoder reproduction; actual fresh decode completed for 31 in the crop experiment (six from previous batch, 25 this session) plus 6 new. Full natural media inventory 39 files, 37 photos, two encodings of one video scene. No additional true video sequences or real GPS data. No new numbered checkpoint. Prior U2/rights/archives gates and flexible test-size clarification retained.
