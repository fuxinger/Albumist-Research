# Independent data audit — Mannheim polygon regression (2026-12-13)

Scope: public source only; no private logs, photos, derived corpus records, runtime data or identifiers from private repositories are included here. Audit baseline main 8d934c0ac833da799a6caa643b5ab65d09bd4bfe; source research/provider/oci_trial_master_v1/tasks/t07_mannheim_reference_audit_v2.py, blob 563e9e46de1991e77eec4eef06fc603165cd94c3, introduced by a73739708d1766f74cf66be57e395f692bf8577e.

## Executed independent regression probes

Python 3.13.5, standard library only. The functions need, tag and analyze were copied verbatim from the retrieved source and executed in isolation, not the complete worker or telemetry. Four synthetic PAGE-like XML cases, no actual corpus material. All four expected outputs reproduced:

| Case | TextLine points | TextRegion points | malformed / outside / zero area |
|---|---|---|---|
| Positive control | 1,1 6,1 6,6 1,6 | 0,0 9,0 9,9 0,9 | 0 / 0 / 0 |
| Negative control | 0,0 10,0 5,5 | 0,0 9,0 9,9 0,9 | 0 / 1 / 0 |
| Self-intersection | 0,0 6,6 0,6 4,0 | 0,0 9,0 9,9 0,9 | 0 / 0 / 0 |
| Region beyond image | 1,1 6,1 6,6 1,6 | 0,0 20,0 20,20 0,20 | 0 / 0 / 0 |

All cases returned one text line, one text region, three reference characters, one word and zero ID/Unicode flags. First counterexample crosses at (2.4,2.4) and has signed shoelace area 6, so the existing nonzero-area test does not catch it. Second counterexample passes because the loop counts TextRegion but continues before validating its coordinates. This is a coverage limitation, not evidence that any actual Mannheim page has invalid geometry. The existing eight controls do not cover either case.

## Minimal replay

Run this against the pinned source module, locally, without invoking main or audit or publishing anything:

```python
from t07_mannheim_reference_audit_v2 import analyze
def sample(line, region):
    return (f'<PcGts><Page imageFilename="a.jpg" imageWidth="10" imageHeight="10">'
            f'<TextRegion id="r"><Coords points="{region}"/>'
            f'<TextLine id="l"><Coords points="{line}"/>'
            '<TextEquiv><Unicode>abc</Unicode></TextEquiv></TextLine>'
            '</TextRegion></Page></PcGts>').encode()
flags = ('malformed_polygons', 'out_of_bounds_polygons', 'zero_area_polygons',
         'missing_or_duplicate_ids', 'nonunique_or_missing_unicode', 'empty_unicode')
normal = '0,0 9,0 9,9 0,9'
for line, region, expected in [
    ('1,1 6,1 6,6 1,6', normal, (0,0,0,0,0,0)),
    ('0,0 10,0 5,5', normal, (0,1,0,0,0,0)),
    ('0,0 6,6 0,6 4,0', normal, (0,0,0,0,0,0)),
    ('1,1 6,1 6,6 1,6', '0,0 20,0 20,20 0,20', (0,0,0,0,0,0)),
]:
    c = analyze(sample(line, region), 'a.jpg', 10, 10)
    assert tuple(c[k] for k in flags) == expected
```

## Recommendation to coordinator

Add separate simple-polygon validation for nonadjacent segment crossings (including collinear overlap), explicit degeneracies and region geometry when region-level scoring is intended. Keep line and region counters separate; clarify coordinate conventions and test valid concave polygons and boundary cases to prevent false positives. Repeat the corrected audit against retained unchanged reference bytes only when authorized; no download or installation needed for these regressions. Preserve previous evidence with its scope; do not convert structural integrity into reference correctness, independent holdout status or scientific admission. No natural photos or model scores were generated here. No changes to queue, product, research code, mandates, privacy/rights or scientific gates. No additional paid resources used.
