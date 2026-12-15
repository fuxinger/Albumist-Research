"""Synthetic-only A137 example; no access to live results, no external requests."""
from copy import deepcopy
from math import isclose
# Run after executing deepnote-auswertung.py in the same notebook.
def example_block(s,n,status,red=(),sec=10.0,rss=100,count="full"):
    return dict(erster=s,anzahl=n,sekunden=sec,max_rss_mb_bisher=rss,status=status,
                exit=0 if status=="gruen" else (124 if status=="haenger" else 1),
                faelle=len(set(range(s,s+n))|REG) if count=="full" else count,
                rote_seeds=list(red),haenger=["synthetic test"] if status=="haenger" else [],
                zeilen=["Expectation failed: synthetic"] if red else [])
def example_result(arch,first,n,blocks,counter=None):
    return dict(schema=SCHEMA,art="gegenprobe" if counter else "bereich",arch=arch,
                maschine="x86_64" if arch=="x64" else "aarch64",kerne=4,app_commit="a"*40,
                patch_sha256=PATCH,generator={p:"b"*40 for p in GEN},breite=4,
                erster=None if counter else first,anzahl=len(counter) if counter else n,
                liste=counter or [],lauf="1000000000",versuch="1",bloecke=blocks)
matrix=[dict(arch="x64",erster=100001,anzahl=12,liste=""),
        dict(arch="arm",erster=100013,anzahl=8,liste=""),
        dict(arch="arm",erster=100021,anzahl=4,liste="")]
x=example_result("x64",100001,12,[
    example_block(100001,4,"rot",[100001,100002,100003,582],sec=8,rss=100),
    example_block(100005,4,"haenger",sec=10,rss=120,count=None),
    example_block(100009,4,"gruen",sec=4,rss=120,count=5)])
a=example_result("arm",100013,8,[
    example_block(100013,4,"gruen",sec=4,rss=80),
    example_block(100017,4,"rechnerfehler",sec=2,rss=90,count=None)])
g=example_result("arm",None,0,[
    example_block(100001,1,"rot",[100001,230],sec=2,rss=90),
    example_block(100002,1,"gruen",sec=2,rss=90),
    example_block(100003,1,"rechnerfehler",sec=1,rss=90,count=None)],
    [100001,100002,100003])
docs=[x,a,g,deepcopy(x)]
expected_finds=[dict(seed=100001,arch="x64",stufe="bestätigt",regression=False),
                dict(seed=100002,arch="x64",stufe="nur x64",regression=False),
                dict(seed=100003,arch="x64",stufe="unbestätigt",regression=False),
                dict(seed=582,arch="x64",stufe="nur x64",regression=True)]
gesamt=dict(schema=SCHEMA,je_arch={},funde=expected_finds,app_befund=True,rechnerfehler=True,ergebnisse=2,gegenproben=1)
jobs=[dict(arch="x64",erster=100001,anzahl=12,lauf=x["lauf"],versuch=x["versuch"],
           created_at="2026-01-01T00:00:00Z",started_at="2026-01-01T00:00:07Z")]
report=summarize(docs,matrix=matrix,gesamt=gesamt,synthetic=True,job_meta=jobs)
checks=[]
def check(name,condition):
    assert condition,name
    checks.append(name)
def reject(name,fn):
    try:fn()
    except ValueError:checks.append(name)
    else:raise AssertionError(name)
lan=report["lanes"]
check("synthetic marker",report["data_class"]=="synthetic_example")
check("duplicate deduplication",report["duplicate_files"]==1)
check("missing entire job",report["missing_primary_jobs"]==1 and lan["arm"]["planned_seeds"]==12 and lan["arm"]["seeds_in_received_ranges"]==8)
check("x64 exact resolved",lan["x64"]["resolved_new_seeds"]==4 and lan["x64"]["red_new_seeds"]==3 and lan["x64"]["green_new_seeds"]==1)
check("x64 incomplete green unknown",lan["x64"]["attempted_unresolved"]==8)
check("ARM resolved not planned",lan["arm"]["resolved_new_seeds"]==4 and lan["arm"]["unattempted_received_or_planned"]==4)
check("regression unique",lan["x64"]["regression_red"]==1 and lan["x64"]["regression_unique_observed"]==5)
check("finding classes",report["findings"]==sorted(expected_finds,key=lambda f:f["seed"]))
check("counter-only finding retained",report["counterprobe_only_findings"]==[dict(seed=230,arch="arm",stufe="unbestätigt",regression=True)])
check("aggregate corroboration",report["aggregate_check"]["finding_set_matches"] and report["aggregate_check"]["primary_count_matches"])
check("compute denominator",isclose(lan["x64"]["resolved_new_per_compute_second"],4/22,abs_tol=0.00005))
check("queue separation",lan["x64"]["queue_wait_seconds"]["median"]==7 and lan["arm"]["queue_wait_seconds"] is None)
check("rss cumulative max",lan["x64"]["max_child_rss_mb"]==120)
check("no plan means unknown",summarize([x],synthetic=True)["lanes"]["x64"]["planned_seeds"] is None)
check("empty means unknown",summarize([],synthetic=True)["lanes"]["arm"]["planned_seeds"] is None)
bad=deepcopy(x);bad["versuch"]="2"
reject("mixed attempt",lambda:summarize([x,bad],synthetic=True))
bad=deepcopy(x);bad["bloecke"][0]["sekunden"]=9
reject("conflicting duplicate",lambda:summarize([x,bad],synthetic=True))
bad=deepcopy(x);bad["bloecke"][0]["rote_seeds"]=[999]
reject("red outside fixture",lambda:summarize([bad],synthetic=True))
bad=deepcopy(a);bad["maschine"]="x86_64"
reject("wrong architecture",lambda:summarize([bad],synthetic=True))
bad=deepcopy(x);bad["bloecke"][1]["erster"]=100001
reject("overlapping block",lambda:summarize([bad],synthetic=True))
bad=deepcopy(x);bad["generator"][next(iter(GEN))]=None
reject("missing generator pin",lambda:summarize([bad],synthetic=True))
bad=deepcopy(x);bad["bloecke"][2]["max_rss_mb_bisher"]=1
reject("nonmonotone RSS",lambda:summarize([bad],synthetic=True))
bad=deepcopy(x);bad["bloecke"][0]["sekunden"]=float("nan")
reject("nonfinite timing",lambda:summarize([bad],synthetic=True))
bad=deepcopy(x);bad["patch_sha256"]="c"*64
reject("wrong patch",lambda:summarize([bad],synthetic=True))
print(json.dumps(dict(status="SYNTHETIC_TESTS_PASS",checks=checks,summary=report,table=table(report)),ensure_ascii=False,allow_nan=False,sort_keys=True))

# The old five-seed output stays unchanged; new contracts must be pinned explicitly.
new_reg=[230,582,967,1667,1830,16314]
new=example_result("arm",100030,4,[example_block(100030,4,"rot",[16314],count=10)])
new["regressionen"]=new_reg
reject("unannounced new regression contract",lambda:summarize([new],synthetic=True))
check("six-seed regression classified separately",summarize([new],synthetic=True,regression_seeds=new_reg)["lanes"]["arm"]["regression_red"]==1)
check("six-seed primary resolved",summarize([new],synthetic=True,regression_seeds=new_reg)["lanes"]["arm"]["green_new_seeds"]==4)
bad=deepcopy(new);bad.pop("regressionen")
reject("missing declaration on new contract",lambda:summarize([bad],synthetic=True,regression_seeds=new_reg))
bad=deepcopy(new);bad["regressionen"]=new_reg+[16314]
reject("duplicate declared regression",lambda:summarize([bad],synthetic=True,regression_seeds=new_reg))
reject("duplicate expected regression",lambda:summarize([new],synthetic=True,regression_seeds=new_reg+[16314]))
bad=deepcopy(new);bad["regressionen"]=new_reg+[100030]
reject("primary overlap with regression",lambda:summarize([bad],synthetic=True,regression_seeds=new_reg+[100030]))
bad=deepcopy(new);bad["regressionen"]=sorted(REG)
reject("mixed contracts",lambda:summarize([new,bad],synthetic=True,regression_seeds=new_reg))
print(json.dumps(dict(status="REGRESSION_CONTRACT_TESTS_PASS",count=len(checks),checks=checks),ensure_ascii=False))
