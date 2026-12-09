# Additional real-media regression tests after T1

The T1 archive runner and historical evidence are unchanged. This extension covers BX310-DATA-3, relevant to BX236–240. See ../datasets/experiments/crop-pilot-02/REPORT.md for limitations and negative results.

- Initial 31-photo crop study: 310 transformed queries, 7,270 pair records, 29,080 distances, 176 independently verified summary rows.
- Newly acquired six-photo challenge: 60 transformed queries, 2,220 pair records, 8,880 distances, 48 independently verified summary rows. All six uploaded JPEGs reread and hashed, then actually decoded. New source title families, not true travel/album ground truth.
- Both independent score verifiers actually executed in connector runtime; new checkout wrapper below added for repeatability. Its local execution is not claimed. It does not turn these experiments into a product-quality pass.

From a checkout:
```
node research/datasets/experiments/crop-pilot-02/reproduce.cjs
node research/datasets/experiments/crop-pilot-02/reproduce.cjs --fresh /path/to/pinned/jpeg-js/lib/decoder.js
```
First command needs no decoder; second requires exact pinned decoder blob and reads original media bytes, re-extracts all 37 images and compares results. Environment differences may cause exact floating-point comparison failures; preserve them rather than overwrite baselines. Previous real-image runner and T1 suite remain separate. No CI or paid service. All earlier scope, rights and independent-data limitations remain.
