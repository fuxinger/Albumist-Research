"""Fresh synthetic T09 boundary challenge, no real data or scientific admission.

Hypothesis: abstain on contradictory context and temporal/spatial evidence
instead of letting context override a strong cut or forcing a weak cut.
Fixed thresholds, seed and slices; no tuning on this diagnostic evaluation.
"""
import hashlib
import json
import random

SEED = 9122026
N = 40


def baseline(gap, distance, similarity, cadence):
    cut = gap > max(900, min(3600, 12 * cadence)) or (
        distance is not None and distance > 2 and gap > 120)
    if similarity is not None:
        if similarity < .35 and gap >= 90:
            cut = True
        elif similarity > .85 and gap < 14400:
            cut = False
    return int(cut)


def selective(gap, distance, similarity, cadence):
    threshold = max(900, min(3600, 12 * cadence))
    temporal = gap > threshold
    spatial = distance is not None and distance > 2 and gap > 120
    structural = temporal or spatial
    if similarity is not None:
        if structural and similarity > .85:
            return None
        if not structural and similarity < .35 and gap >= 90:
            return None
    if not structural and similarity is None and distance is None and gap >= .5 * threshold:
        return None
    return int(structural)


def fixtures():
    rng = random.Random(SEED)
    for i in range(N):
        cadence = rng.uniform(30, 75)
        # Each ambiguous observation is duplicated with opposite truth.
        observations = [
            ("coherent_continuity", rng.uniform(10, 70), rng.uniform(0, .3), rng.uniform(.86, .99), (0,)),
            ("coherent_boundary", rng.uniform(1800, 2800), rng.uniform(3, 10), rng.uniform(.05, .3), (1,)),
            ("same_context_long_gap", rng.uniform(1800, 2800), rng.uniform(3, 10), rng.uniform(.86, .99), (0, 1)),
            ("changed_context_short_gap", rng.uniform(150, 300), rng.uniform(0, .3), rng.uniform(.05, .3), (0, 1)),
            ("missing_context_near_gap", rng.uniform(500, 800), None, None, (0, 1)),
            ("missing_context_far_gap", rng.uniform(2400, 3200), None, None, (1,)),
            ("missing_context_short_gap", rng.uniform(10, 70), None, None, (0,)),
        ]
        for name, gap, dist, sim, truths in observations:
            for truth in truths:
                yield dict(slice=name, case=i, gap=gap, distance=dist,
                           similarity=sim, cadence=cadence, truth=truth)


def metrics(rows, arm):
    n = len(rows)
    decided = [r for r in rows if r[arm] is not None]
    tp = sum(r[arm] == r["truth"] == 1 for r in decided)
    tn = sum(r[arm] == r["truth"] == 0 for r in decided)
    fp = sum(r[arm] == 1 and r["truth"] == 0 for r in decided)
    fn = sum(r[arm] == 0 and r["truth"] == 1 for r in decided)
    return dict(n=n, decided=len(decided), abstained=n-len(decided),
                coverage=len(decided)/n,
                decided_accuracy=(tp+tn)/len(decided) if decided else None,
                full_correct_fraction=(tp+tn)/n,
                tp=tp, tn=tn, fp=fp, fn=fn,
                f1_decided=2*tp/(2*tp+fp+fn) if 2*tp+fp+fn else None)


def run():
    rows = list(fixtures())
    for row in rows:
        args = tuple(row[k] for k in ("gap", "distance", "similarity", "cadence"))
        row.update(baseline=baseline(*args), selective=selective(*args))
    slices = sorted({r["slice"] for r in rows})
    result = dict(seed=SEED, rows=len(rows), evaluated_decisions=2*len(rows),
        raw_sha256=hashlib.sha256(json.dumps(rows, sort_keys=True,
            separators=(",", ":"), allow_nan=False).encode()).hexdigest(),
        aggregate={a: metrics(rows, a) for a in ("baseline", "selective")},
        slices={s: {a: metrics([r for r in rows if r["slice"] == s], a)
                   for a in ("baseline", "selective")} for s in slices},
        synthetic_only=True, holdout_used=False, scientific_release=False)
    assert all(r["baseline"] in (0, 1) and r["selective"] in (0, 1, None) for r in rows)
    return result


if __name__ == "__main__":
    print(json.dumps(run(), sort_keys=True, indent=2, allow_nan=False))
