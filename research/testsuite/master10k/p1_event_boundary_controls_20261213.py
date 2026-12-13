"""P1 FF1/T09 local technical experiment, 2026-12-13.

Owner agreed to product-near reversible research now, FF1/FF2 first,
OCR when useful; no App writes, no P0, no provider starts or additional costs.
Public pinned sources: d1ab7daf63d6ff9d0c15281b0ba6b06fb4b16e82
research/testsuite/master10k/specialist_candidates.py blob 661adb0ed47673a468936475fe81a39fb98f76a2, lines 25-27,75-89
research/testsuite/master10k/generated_doc_event_v2.py blob 4e4655b166d01eb63c35c627fcccd2fe71d332ce, event_candidate at line 39.
Exact function excerpts, original policy (1800s/30km/120s).
Full checkout unavailable in local runtime (DNS resolution failed); this is
an isolated excerpt test, not the full integration path or an iPhone test.

Actual local run: Python 3.13.5, NumPy 2.3.5, 17 synthetic cases x 4 arms = 68.
Order A vs B with equal timestamps: time-gap [] both; three geo-aware
arms [] vs [300,600]. Same IDs and observations, only tie order changed.
Antimeridian near 11.119492664456741 km: no boundary all arms.
Far 222.38985328911653 km: geo-aware arms [300], time-gap [].
GPS jump: geo-aware [300]; missing GPS: all []; epoch shift: geo-aware
[1700000300]. Unsorted and duplicate IDs rejected by all arms.
Invalid latitude with two GPS values: geo-aware arms reject, time-gap ignores.
Invalid latitude next to missing GPS or in singleton: all accept.
Singleton NaN timestamp: two time arms reject; two adaptive arms accept.
Time threshold exactly 1800: time arms [], adaptive [1800]; +1: all [1801].
Geo time threshold exactly 120: all []; +1: geo-aware [121], time-gap [].

Decision: use stable explicit tie ordering and validate timestamps/coordinates
at the research adapter boundary before interpreting future event results.
Tie sorting alone does not establish true event membership; ambiguous
simultaneous observations require a declared policy. Do not select or tune a
winner on these cases. No context signal supplied, so context-adaptive is
not separately tested for semantic context. Existing adapter may already
enforce some contracts; findings are scoped to these functions, not a proven
App defect or a proven end-to-end admission defect. No change to existing
candidate code, executable gates, App, release or scientific status.
No dataset acquisition or qualification phase. B-01 unchanged.
"""
import math, json, sys
import numpy as np

def need(x,msg):
 if not x:raise ValueError(msg)

def finite(x):return type(x) in (float,int) and math.isfinite(x)

def haversine(a,b):
 need(all(isinstance(x,list) and len(x)==2 and all(map(finite,x)) and abs(x[0])<=90 and abs(x[1])<=180 for x in (a,b)),"invalid coordinates")
 u,v=map(math.radians,a);x,y=map(math.radians,b);z=math.sin((x-u)/2)**2+math.cos(u)*math.cos(x)*math.sin((y-v)/2)**2
 return 12742*math.asin(math.sqrt(min(1,z)))

def events(ids,obs,arm,policy):
 ts=[obs[i].get("timestamp") for i in ids];need(all(map(finite,ts)) and ts==sorted(ts) and len(set(ids))==len(ids),"invalid chronological observations")
 clusters=[];bounds=[];g=0
 for j,i in enumerate(ids):
  if j:
   a,b=obs[ids[j-1]],obs[i];gap=ts[j]-ts[j-1]
   separate=gap>policy["gap_seconds"]
   if arm=="time-geo-gap" and a.get("gps") is not None and b.get("gps") is not None:
    separate|=haversine(a["gps"],b["gps"])>policy["distance_km"] and gap>policy["geo_min_gap_seconds"]
   if separate:g+=1;bounds.append(ts[j])
  clusters.append("event-"+str(g))
 return bounds,clusters

def event_candidate(ids,obs,arm,policy):
    ts=[obs[i]["timestamp"] for i in ids];assert ts==sorted(ts) and len(ids)==len(set(ids))
    out=[]
    for j in range(1,len(ids)):
        a,b=obs[ids[j-1]],obs[ids[j]];gap=ts[j]-ts[j-1]
        dist=haversine(a["gps"],b["gps"]) if a.get("gps") is not None and b.get("gps") is not None else None
        # Adaptive gap: robust neighboring within-burst cadence, excluding gap
        # under test. Missing GPS never treated as distance zero.
        nearby=[ts[k]-ts[k-1] for k in range(max(1,j-3),min(len(ts),j+4)) if k!=j and ts[k]>ts[k-1]]
        typical=float(np.median(nearby)) if nearby else 60.
        cut=gap>max(900,min(3600,12*typical)) or (dist is not None and dist>policy["distance_km"] and gap>120)
        if arm=="context-adaptive":
            ca=a.get("context");cb=b.get("context")
            if ca is not None and cb is not None:
                sim=float(np.dot(ca,cb))
                if sim<.35 and gap>=90:cut=True
                elif sim>.85 and gap<4*3600:cut=False
        if cut:out.append(ts[j])
    return out

P={"gap_seconds":1800,"distance_km":30,"geo_min_gap_seconds":120}
A=[0.,0.]; B=[0.,1.]
ARMS=['time-gap','time-geo-gap','adaptive-gap','context-adaptive']
def run(rows,order=None):
    obs={str(i):{'timestamp':t,'gps':g} for i,(t,g) in enumerate(rows)}
    ids=list(obs) if order is None else list(map(str,order))
    out={}
    for arm in ARMS:
        try: out[arm]=events(ids,obs,arm,P)[0] if arm.startswith('time-') else event_candidate(ids,obs,arm,P)
        except (ValueError,AssertionError,TypeError,KeyError) as e: out[arm]='REJECT:'+type(e).__name__
    return out

if __name__ == "__main__":
    cases={
     'equal_time_order_a':run([(0,A),(300,A),(300,B),(600,B)]),
     'equal_time_order_b':run([(0,A),(300,A),(300,B),(600,B)],[0,2,1,3]),
     'antimeridian_near':run([(0,[0.,179.95]),(300,[0.,-179.95])]),
     'antimeridian_far':run([(0,[0.,179.]),(300,[0.,-179.])]),
     'geographic_jump':run([(0,A),(300,B)]),
     'geographic_jump_missing_gps':run([(0,A),(300,None)]),
     'geographic_jump_epoch_shift':run([(1700000000,A),(1700000300,B)]),
     'unsorted':run([(300,A),(0,B)]),
     'duplicate_id':run([(0,A),(300,B)],[0,0]),
     'invalid_coordinate_both_present':run([(0,[91.,0.]),(300,B)]),
     'invalid_coordinate_neighbor_missing':run([(0,[91.,0.]),(300,None)]),
     'single_nonfinite_timestamp':run([(float('nan'),A)]),
     'single_invalid_coordinate':run([(0,[91.,0.])]),
     'time_threshold_exact':run([(0,A),(1800,A)]),
     'time_threshold_plus_one':run([(0,A),(1801,A)]),
     'geo_time_threshold_exact':run([(0,A),(120,B)]),
     'geo_time_threshold_plus_one':run([(0,A),(121,B)])
    }
    print(json.dumps({'python':sys.version.split()[0],'numpy':np.__version__,'cases':cases,'evaluations':len(cases)*len(ARMS),'distance_near_km':haversine([0.,179.95],[0.,-179.95]),'distance_far_km':haversine([0.,179.],[0.,-179.]),'scientific_release':False},indent=2,allow_nan=False))
