# Research corpus registry — 2026-12-09

This is a new data-acquisition supplement at BX310-Z9, not a numbered checkpoint or quality acceptance. Media bytes actually committed: 21 files / 6,855,174 bytes. All 21 fetched back at 7aa8c67365fe5a9beebdf3ba0bac67326396d6b7 and SHA-256, size and Git blob SHA compared with manifests; 21/21 pass. Source SHA-256 verified for photographs/ABO; video hashes computed on acquisition. No decoding, model inference or actual quality benchmark yet. SHA implementation self-tested with abc known vector. Python verify.py passed three local controls (good bytes, mutated bytes, missing file), not run over whole checkout in this DNS-blocked runtime; connector read-back test is actual verification. Earlier first batch exceeded tool call limit, no branch update occurred; smaller batches succeeded.

| Corpus | Actual files | Bytes | Candidate refs | Ground truth / limitations |
|---|---:|---:|---:|---|
| libphash-cc0 | 13 | 4517458 | 200 | Coarse subject labels, upstream CC0/public domain declarations; convenience pilot; not album/trip/user intent truth |
| abo | 6 | 655283 | 475 | 3 listings, 2 images each; two listings share group g001, third group unknown; listing ID is a proxy not physical instance truth. CC BY 4.0 current official source; credits retained |
| mdn-video | 2 | 1682433 | 2 | Two encodings of one natural scene; same family; upstream CC0 directory designation; original creator review open |

Actual data manifests are */manifest.json. Complete pinned 200+475 upstream TSV indices are separate candidates, NOT locally materialized. Source mirror commit 8969aa7af09b3e400395669ae35d3936fb446a90, https://github.com/gudoshnikovn/libphash-site-corpus/tree/8969aa7af09b3e400395669ae35d3936fb446a90. Both full sets are already in that public Git repo and can be fetched by fixed commit when network is available. No need to duplicate enormous public binary archives in private Git or enable paid LFS. Verify every candidate against upstream manifest SHA256 and preserve per-item credits/rights. Source selection and item-level rights audit pending; no private or biometric data. All pilot files assigned development only, no claimed independent holdout. Dedup and family-level split (product groups, photographers/sources and events, same video scene) before any evaluation; unknown group is not a confirmed negative group. Actual benchmarks must not infer user intent or trip truth from subject/category labels.

## Additional candidates, not acquired
- GB82 https://github.com/gianni-rosato/gb82-image-set — CC0 repository; compression/quality, source-family and item provenance checks still needed.
- Shotstack https://github.com/shotstack/test-media — CC0 repository; device/orientation/resolution tests, item rights and actual media bytes still open.
- Google Landmarks v2 test set https://github.com/cvdfoundation/google-landmark — source docs say CC0/public domain test images; large, not downloaded, individual review needed. Training rights differ.
- imazen-26 https://github.com/imazen/imazen-26 — mixed natural photos, documents and generated images; per-file PD/CC0 vs Unsplash and split/provenance distinction required; not acquired.
- NOAA MarineCadastre AIS https://github.com/NOAA-OCM/ocm-marinecadastre-ais-vessel-traffic — CC0 declaration, natural vessel trajectories not human travel/photo ground truth; not acquired.
- AlbumBench/PEC retain noncommercial rights gate; no use or mirroring until cleared. Actual independent natural photo albums, burst series, human travel traces and annotated videos remain priority.
- Direct DNS requests to GitHub/raw/HF/Wikimedia/Google storage failed in local execution environment. GitHub connector binary retrieval succeeded; no runner, paid service or product-repo change. No automatic background work. Full 675 refs accessible via pinned upstream, not materialized locally. Model weights still unresolved.

For a checked-out research repository: python research/datasets/verify.py . No automatic download or CI trigger. Media decodes and scientific benchmarks are separate tasks.


## Update: natural-pixel experiments and 12 additional ABO files
As of 949a94e4c06fe113c1219af5bf8db7e254e60b23: 33 actual files / 8,785,513 bytes (13 Wikimedia-derived photos, 18 ABO photos, 2 MDN video encodings). 12 newly acquired ABO JPEGs read back and independently checked against SHA256/length/blob. 25 actual decoded natural JPEGs in two experiments, results and reproducibility notes in experiments/REPORT.md. Prior table describes original 21-file baseline, not current counts. 675 upstream candidate image refs include actual images. The additional 12 are now inspected locked groups, not future untouched holdouts. No new model, native, video decode or commercial tests. Rights gates remain.


## Update BX311–315 typed-affinity
54 actual media files / 12,536,344 bytes: 19 natural photos (6,118,947 bytes), 33 ABO JPEGs (4,734,964 bytes), two encodings of one video (1,682,433 bytes). Fifteen additional pinned ABO views from g005/g010/g011, 2,149,342 bytes, 15/15 destination SHA256/length/blob readback, all strictly decoded. Original upstream indices still 675 reference records, not all acquired; 52 actual photo files have been decoded across completed experiments, not independent albums. Individual rights pending. See ../BX311-315/typed-affinity-01/REPORT.md. Catalogue relation labels only, not personal album ground truth. No new video acquisition or neural weights.


## Update MobileNet pilot 02
64 actual media files / 13,622,219 bytes: 19 natural photos (6,118,947 bytes), 43 ABO JPEGs (5,820,839 bytes), two video encodings (1,682,433 bytes). Ten additional pinned ABO views g012/g013, 1,085,875 bytes, destination SHA256/length/blob verified, all decoded and inferred with actual pinned MobileNet model. 62 photos decoded across studies, not independent albums. Individual rights pending. Model externally pinned, no redistribution. See ../BX311-315/mobilenet-pilot-02/REPORT.md. Original 675 reference records still not all acquired.


## Update relation-fusion-03
74 actual media files / 14,580,613 bytes: 19 natural photos, 53 ABO JPEGs, two video encodings. Ten new g014/g015 images, 958,394 bytes, source and destination SHA256/length/blob verified, actual neural inference completed. Individual rights pending; not natural personal album ground truth. See ../BX311-315/relation-fusion-03/REPORT.md.


## Update overlap-seeded-01
82 actual media files / 17,219,307 bytes: 27 natural photos, 53 ABO JPEGs, two encodings of one video. Eight new natural photos (2,638,694 bytes), all source and destination SHA256/length/blob verified, actual pretrained inference completed on all 27 natural photos. Individual rights pending; source/title labels are illustrative overlapping album tasks, not human owner intent. See ../BX316-320/overlap-seeded-01/REPORT.md.


## Update class-evidence-02
90 actual media files /19,569,643 bytes: 35 natural photos, 53 catalogue photos, two video encodings. Eight new natural photos /2,350,336 bytes, 8/8 source and destination hash/length/blob verification; all 35 natural photographs actually reinferred with pinned MobileNet reference. Individual rights pending; title-based task labels are illustrative only. See ../BX316-320/class-evidence-02/REPORT.md.
