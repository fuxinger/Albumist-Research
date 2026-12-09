# BX311–315 — relation-specific fusion and graph closure (partial research)
2026-12-09. Preregistered at 5a5e0f97d21c5abf21d601df5f2f88e449fc7b4e. DELG (ECCV 2020 https://www.ecva.net/papers/eccv_2020/papers_ECCV/html/3607_ECCV_2020_paper.php), DOLG (ICCV 2021 https://arxiv.org/abs/2108.02927) and DINOv3 (https://arxiv.org/abs/2508.10104) motivate complementary signals, not executed baselines. Coarse global descriptors are not learned local geometry. No stronger model newly acquired.

Ten new actual ABO JPEGs g014/g015 (phone cases and sandals), 958394 bytes, selected by titles before model inference, source and destination SHA256/size/blob verified 10/10. All strictly decoded and inferred using locked MobileNet reference interpreter. 74 media files in Git (72 photos: 53 ABO,19 natural; two encodings of one video), 14580613 bytes. Individual rights pending. Prior 41 locked feature records reused, 820 earlier pair records exactly match. No new metadata input. Same-source, nonrandom test, catalogue group and listing labels are proxies, not physical identity or album intent. Negative group label may still represent semantic relatedness. Model not bit-exact verified against official TFLite.

51-image gallery, 1275 unordered pairs, 120 dev pairs, 25 inspected and 10 fresh queries against all other 50 images (1250/500 directed pairs). New L 16 positives/484 negatives; G 40/460. Threshold grid .05..1.00 selected on dev at <=5% negative proxy acceptance; max TP then stricter cutoff. Typed weights grid 0,.25,.5,.75,1; choose max TP then lower FP then closest .5 then smaller w. L=.75 mobile+.25 visual cutoff .8; G=1 mobile cutoff .8. No new tuning. V ranking excludes same listing via oracle labels, not implemented real retrieval.
| Method | L TP/FP | G TP/FP | L top1/10 | G top1/10 | V mAP |
|---|---:|---:|---:|---:|---:|
| DCT |0/0|0/2|1|4|.2164|
| Visual |2/3|6/2|3|6|.4460|
| MobileNet |2/7|20/11|5|8|.6586|
| Equal mean |2/6|14/5|4|7|.5315|
| Typed |6/9|20/11|5|8|.6586|
Typed listing recall improves but more false positives; inspected L typed 8/17 vs neural 6/7. G selects only MobileNet, no fusion benefit. No method selected.

Graph study on 455 unordered pairs touching new images (20 positive,435 negative). All 51 nodes, frozen G cutoffs, deterministic ties by sorted IDs.
| Method | Direct TP/FP | Connected TP/FP | Complete-link TP/FP |
|---|---:|---:|---:|
| DCT |0/2|0/4|0/2|
| Visual |3/2|4/2|2/1|
| MobileNet |10/11|12/49|9/2|
| Equal mean |7/5|13/40|4/2|
| Typed |10/11|12/49|9/2|
Neural connected partition max14, 17 components, 3 mixed; complete max4,29 components,4 mixed. Mixed counts not equivalent to harm. Visual connected max20. Structural chaining amplifies pair errors. Complete link reduces false pairs but loses true links and forces partitions, may suppress legitimate overlapping memberships. Keep typed pair evidence distinct from irreversible album operations; research on overlap and uncertainty still needed.

Independent reconstruction: 7650 score values,3825 labels,360 calibration rows,20 summary records,525 ranking rows,30 rank summaries,10 graph partitions via BFS and cached complete-link,4550 graph pair checks. Stored-feature replay, not independent model inference. Dormant fallback used L instead of requested G counts on infeasible grid; all actual grids feasible. Repaired, original result fields exactly unchanged, synthetic fallback passed. Raw scores and code saved. No product writes, CI, extra costs, release, or numbered checkpoint. Open: larger rights-cleared natural albums, modern neural models, native performance, user intent, official runtime and full pipeline execution.

New checkout runner supports independent replay or fresh inference for the 10 new files using pinned external decoder and model; the 41 prior files have a separate fresh stage. Pipeline now 17 stages, new replay/fresh registered. Checkout wrapper and integrated full run not executed here. All actual new image inferences and independent checks above executed.
