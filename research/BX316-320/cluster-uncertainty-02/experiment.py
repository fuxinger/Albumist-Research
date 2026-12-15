"""R-FORSCHUNG/r1 | BX316-320 / T09-T11 | synthetic only, development.
Preregistered: 2000 replicates per cell, 20/80 independent events, two size
mechanisms (noninformative, informative). This extends cluster-uncertainty-01
(equal sizes). Group size 5/45 equiprobable. Outcome group mean +/- .6 when
size informative, otherwise 0; independent event N(0,.5^2) and photo N(0,1).
True event-weighted mean 0, true photo-weighted mean .48 when informative,
otherwise 0. Compare photo-iid normal CI, event-mean t CI, cluster sandwich
ratio t CI. Target-specific bias, width and empirical coverage with Wilson
MC intervals; event and photo estimands are NOT interchangeable. No tuning
or scientific generalization from this generator. No real data, network,
files or secrets. Fixed work; watchdog 120s; stdlib only. Deepnote Basic
detached readonly; one pilot, no repeat while state unknown.
"""
import json, math, random, signal, statistics, time, sys
def stop(sig, frame):
    raise TimeoutError("120s experiment cap")
signal.signal(signal.SIGALRM, stop)
signal.alarm(120)
start = time.monotonic()
REPS = 2000
def wilson(k, n):
    z=1.959963984540054
    p=k/n
    d=1+z*z/n
    c=(p+z*z/(2*n))/d
    h=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/d
    return [c-h,c+h]
def intervals(ns, means, within):
    g=len(ns); N=sum(ns); p=sum(n*y for n,y in zip(ns,means))/N
    e=statistics.mean(means)
    crit={20:2.093024054,80:1.990450210}[g]
    # Equivalent to pooling individual normal observations using sufficient statistics.
    ss=sum(w+n*(y-p)**2 for n,y,w in zip(ns,means,within))
    naive=1.959963984540054*math.sqrt(ss/(N-1)/N)
    event=crit*statistics.stdev(means)/math.sqrt(g)
    ratio=crit*math.sqrt(g/(g-1)*sum((n*(y-p))**2 for n,y in zip(ns,means)))/N
    return {"photo_iid":(p,naive),"event_t":(e,event),"photo_cluster_t":(p,ratio)}
# Deterministic controls: constant outcomes; equal size means; expanded fixture variance.
r=intervals([5]*20,[3.0]*20,[0.0]*20)
assert all(v==(3.0,0.0) for v in r.values())
r=intervals([5]*20,list(range(20)),[0.0]*20)
assert r["photo_cluster_t"]==r["event_t"] or all(abs(a-b)<1e-12 for a,b in zip(r["photo_cluster_t"],r["event_t"]))
ns=[5,45]*10; means=[-0.6,0.6]*10
r=intervals(ns,means,[0.0]*20)
assert abs(r["photo_iid"][0]-.48)<1e-12 and abs(r["event_t"][0])<1e-12
expanded=[y for n,y in zip(ns,means) for _ in range(n)]
assert abs(r["photo_iid"][1]-1.959963984540054*statistics.stdev(expanded)/math.sqrt(len(expanded)))<1e-12
rows=[]
for g in (20,80):
    for informative in (False,True):
        rng=random.Random(2026121502+g*100+int(informative))
        targets={"event":0.0,"photo":.48 if informative else 0.0}
        acc={(m,t):[0,0.,0.] for m in ("photo_iid","event_t","photo_cluster_t") for t in targets}
        for rep in range(REPS):
            ns=[45 if rng.random()<.5 else 5 for _ in range(g)]
            means=[(.6 if n==45 else -.6)*informative+rng.gauss(0,.5)+rng.gauss(0,1/math.sqrt(n)) for n in ns]
            within=[rng.gammavariate((n-1)/2,2) for n in ns]
            for m,(v,h) in intervals(ns,means,within).items():
                assert math.isfinite(v) and math.isfinite(h) and h>=0
                for t,truth in targets.items():
                    a=acc[m,t]
                    a[0]+=int(abs(v-truth)<=h); a[1]+=v-truth; a[2]+=2*h
        for (m,t),(k,b,w) in acc.items():
            rows.append(dict(groups=g,informative=informative,method=m,target=t,truth=targets[t],hits=k,n=REPS,coverage=k/REPS,mc95=wilson(k,REPS),bias=b/REPS,width=w/REPS))
assert len(rows)==24 and sum(x["n"] for x in rows)==48000
signal.alarm(0)
print(json.dumps(dict(experiment="cluster-uncertainty-02",replicates=4*REPS,controls=4,python=sys.version.split()[0],seconds=time.monotonic()-start,rows=rows),sort_keys=True))
