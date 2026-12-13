"""Synthetic T09 sensitivity study, not a real-event benchmark.

Test additional noisy contextual observations under explicit missingness and
reliability assumptions. No actual source, model or holdout is used. Truth is
used only to simulate observations and evaluate, never by the decision rule.
"""
import hashlib
import json
import random

SEEDS = (9132026, 9132027, 9132028, 9132029, 9132030)
RELIABILITY = (.5, .65, .8, .95)
MISSING = (0., .3, .6)
N = 100


def resolve(original, signals):
    if original is not None:
        return original
    if None not in signals and signals[0] == signals[1]:
        return signals[0]
    return None


def metrics(rows, key):
    n = len(rows)
    correct = sum(r[key] is not None and r[key] == r['truth'] for r in rows)
    wrong = sum(r[key] is not None and r[key] != r['truth'] for r in rows)
    return dict(n=n, correct=correct, wrong=wrong, abstained=n-correct-wrong,
                coverage=(correct+wrong)/n, full_correct=correct/n,
                selective_accuracy=correct/(correct+wrong) if correct+wrong else None)


def experiment():
    results = []
    for correlated in (False, True):
        for p in RELIABILITY:
            for missing in MISSING:
                rows = []
                for seed in SEEDS:
                    rng = random.Random(seed)
                    for i in range(N):
                        # Four unambiguous and six ambiguous cases per block.
                        for k in range(10):
                            truth = k % 2
                            original = truth if k < 4 else None
                            e1 = rng.random() >= p
                            e2 = rng.random() >= p
                            m1, m2 = rng.random() < missing, rng.random() < missing
                            # Shared errors model correlated sources; agreement is
                            # no longer evidence of independent confirmation.
                            signals = (None if m1 else truth ^ int(e1),
                                       None if m2 else truth ^ int(e1 if correlated else e2))
                            rows.append(dict(seed=seed, block=i, case=k, truth=truth,
                                original=original, recovered=resolve(original, signals)))
                a, b = metrics(rows, 'original'), metrics(rows, 'recovered')
                assert a['coverage'] == .4 and a['wrong'] == 0
                assert b['correct'] >= a['correct'] and b['abstained'] <= a['abstained']
                results.append(dict(reliability=p, missing=missing, correlated=correlated,
                    baseline=a, recovery=b,
                    raw_sha256=hashlib.sha256(json.dumps(rows,sort_keys=True,separators=(',',':')).encode()).hexdigest()))
    return dict(schema='albumist-t09-context-sensitivity-v2', seeds=SEEDS,
                scenarios=len(results), decisions=sum(x['baseline']['n']*2 for x in results),
                results=results, synthetic_only=True, scientific_release=False,
                limitations='Assumed signal reliability and missingness; oracle-correct unambiguous baseline inherited from constructed challenge; correlated scenario shares all errors but independent missingness. No empirical reliability, event-level accuracy or independent-source claim.')


if __name__ == '__main__':
    print(json.dumps(experiment(),sort_keys=True,indent=2,allow_nan=False))
