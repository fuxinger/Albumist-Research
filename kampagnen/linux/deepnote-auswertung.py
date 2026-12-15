"""A137: compact, read-only analysis of a137-kampagne-linux/1 artifacts.
No network, no Swift, no raw log export. Use one pinned run/attempt per input.
"""
from __future__ import annotations
import json, math, re, statistics, hashlib
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

SCHEMA="a137-kampagne-linux/1"
OUTPUT="a137-deepnote-summary/1"
ARCHES={"x64":{"x86_64","amd64"},"arm":{"aarch64","arm64"}}
REG={230,582,967,1667,1830}
GEN={"Tests/AlbumistEngineTests/RandomLibraryTests.swift",
     "Tests/AlbumistEngineTests/LoadTests.swift","Sources/AlbumistTestSupport/Fixtures.swift"}
STAT={"gruen","rot","haenger","absturz","rechnerfehler"}
OTHER={"x64":"arm","arm":"x64"}
PATCH="d8a1852763a78533406a26c8b5971f1892ba02b864c43f18130cf443a4b93f2e"
MAX_DOCS=10
MAX_BYTES=512_000
def need(ok,msg):
    if not ok: raise ValueError(msg)
def integer(x,lo,hi):return type(x) is int and lo<=x<=hi
def number(x,lo,hi):return type(x) in (int,float) and math.isfinite(x) and lo<=x<=hi
def pin(x,n):return isinstance(x,str) and re.fullmatch("[0-9a-f]{%d}"%n,x) is not None
def digest(d):
    return hashlib.sha256(json.dumps(d,sort_keys=True,ensure_ascii=False,allow_nan=False,separators=(",",":")).encode()).hexdigest()
def load_dir(root):
    root=Path(root)
    paths=sorted(root.rglob("ergebnis-*.json"))
    need(len(paths)<=MAX_DOCS,"too many result files")
    def read(p):
        need(p.is_file() and not p.is_symlink() and p.stat().st_size<=MAX_BYTES,"unsafe file")
        return json.loads(p.read_text(encoding="utf-8"))
    results=[read(p) for p in paths]
    totals=sorted(root.rglob("gesamt.json"))
    need(len(totals)<=1,"multiple aggregate files")
    return results,read(totals[0]) if totals else None
def checked_regressions(regression_seeds=None):
    if regression_seeds is None:
        return set(REG)
    need(isinstance(regression_seeds, (list, tuple, set, frozenset))
         and 1 <= len(regression_seeds) <= 1000
         and all(integer(s,1,10**12) for s in regression_seeds)
         and len(set(regression_seeds)) == len(regression_seeds), "invalid independently pinned regression set")
    return set(regression_seeds)
def parse_result(e, regression_seeds=None):
    reg=checked_regressions(regression_seeds)
    need(isinstance(e,dict) and e.get("schema")==SCHEMA and e.get("art") in ("bereich","gegenprobe"),"result schema")
    declaration=e.get("regressionen")
    if declaration is None:
        need(reg==REG and regression_seeds is None,"new regression contract requires declaration")
    else:
        need(isinstance(declaration,list) and checked_regressions(declaration)==reg,"declared regression set differs from pinned expectation")
    arch=e.get("arch");need(arch in ARCHES and e.get("maschine") in ARCHES[arch],"architecture identity")
    need(pin(e.get("app_commit"),40) and e.get("patch_sha256")==PATCH,"app/patch pin")
    g=e.get("generator");need(isinstance(g,dict) and set(g)==GEN and all(pin(v,40) for v in g.values()),"generator pins")
    need(isinstance(e.get("lauf"),str) and re.fullmatch(r"[0-9]{1,22}",e["lauf"]) and isinstance(e.get("versuch"),str) and re.fullmatch(r"[1-9][0-9]{0,5}",e["versuch"]),"run/attempt")
    need(integer(e.get("kerne"),1,1024) and integer(e.get("breite"),1,1024),"machine")
    art=e["art"];n=e.get("anzahl");lst=e.get("liste");first=e.get("erster")
    need(isinstance(lst,list),"seed list")
    if art=="bereich":
        need(integer(first,100001,10**12) and integer(n,1,10000) and not lst,"range")
        planned=set(range(first,first+n));need(not planned&reg,"regression overlaps primary new seeds")
    else:
        need(first is None and integer(n,1,20) and len(lst)==n and all(integer(s,1,10**12) and (s>=100001 or s in reg) for s in lst) and len(set(lst))==n,"counter list")
        planned=set(lst)
    blocks=e.get("bloecke");need(isinstance(blocks,list) and len(blocks)<=n,"blocks")
    seen=set();parsed=[];last_rss=0
    for b in blocks:
        need(isinstance(b,dict) and b.get("status") in STAT,"block status")
        start=b.get("erster");size=b.get("anzahl")
        need(integer(start,1,10**12) and integer(size,1,10000) and (art=="bereich" or size==1),"block interval")
        target=set(range(start,start+size))
        need(target<=planned and not seen&target,"overlap/outside planned interval");seen|=target
        expected=target|reg
        seconds=b.get("sekunden");rss=b.get("max_rss_mb_bisher");count=b.get("faelle");reds=b.get("rote_seeds")
        need(number(seconds,0,100000) and integer(rss,0,10**7) and rss>=last_rss,"runtime/RSS");last_rss=rss
        need(count is None or integer(count,0,len(expected)),"reported case count")
        need(isinstance(reds,list) and all(integer(s,1,10**12) for s in reds) and len(set(reds))==len(reds) and set(reds)<=expected,"red seed identity")
        need(integer(b.get("exit"),-255,255) and isinstance(b.get("haenger"),list) and isinstance(b.get("zeilen"),list),"block structure")
        state=b["status"]
        need(state!="gruen" or (not reds and b["exit"]==0 and not b["haenger"]),"contradictory green")
        need(state!="rot" or bool(reds),"red without seed")
        # Only a complete, usable Swift case summary licenses inferring other seeds green.
        complete=state in ("gruen","rot") and count==len(expected)
        parsed.append(dict(target=target,expected=expected,red=set(reds),state=state,
                           complete=complete,seconds=seconds,rss=rss,count=count,
                           lines=b["zeilen"],first=start,size=size))
    return planned,parsed
def summarize(results,*,matrix=None,gesamt=None,synthetic,job_meta=None,regression_seeds=None):
    reg=checked_regressions(regression_seeds)
    need(type(synthetic) is bool,"explicit data class")
    need(isinstance(results,list) and len(results)<=MAX_DOCS,"result count")
    result_map={};pins=None;run=None;attempt=None;duplicates=0
    for e in results:
        planned,blocks=parse_result(e,regression_seeds)
        ident=(e["lauf"],e["versuch"],e["app_commit"],e["patch_sha256"],tuple(sorted(e["generator"].items())))
        need(pins is None or pins==ident,"mixed run/attempt or generator; analyze separately")
        pins=ident;run,attempt=ident[:2]
        key=(e["arch"],e["art"],e["erster"] if e["art"]=="bereich" else tuple(e["liste"]))
        if key in result_map:
            need(digest(result_map[key][0])==digest(e),"conflicting duplicate")
            duplicates+=1;continue
        result_map[key]=(e,planned,blocks)
    by_arch={a:{"planned":set(),"received":set(),"attempted":set(),"green":set(),"red":set(),"reg_green":set(),"reg_red":set(),
                "counter_green":set(),"counter_red":set(),"seconds":0.0,"counter_seconds":0.0,
                "reported":0,"missing_counts":0,"incomplete":0,"rss":None,"states":Counter(),
                "counter_states":Counter(),"rates":[],"groups":set(),"counter_groups":set(),"rules":Counter()}
             for a in ARCHES}
    primary_seen=set()
    expected_jobs=None
    if matrix is not None:
        need(isinstance(matrix,list) and 1<=len(matrix)<=8,"matrix")
        expected_jobs=set();all_expected=set()
        for row in matrix:
            a=row.get("arch");s=row.get("erster");n=row.get("anzahl")
            need(a in ARCHES and integer(s,100001,10**12) and integer(n,1,10000) and row.get("liste")=="","matrix entry")
            target=set(range(s,s+n));need(not target&reg and not all_expected&target,"overlapping planned or regression seeds");all_expected|=target
            expected_jobs.add((a,s,n));by_arch[a]["planned"]|=target
    actual_jobs=set()
    for e,planned,blocks in result_map.values():
        a=e["arch"];z=by_arch[a];primary=e["art"]=="bereich"
        if primary:
            job=(a,e["erster"],e["anzahl"])
            need(not primary_seen&planned,"overlapping primary ranges");primary_seen|=planned
            if expected_jobs is not None:need(job in expected_jobs,"unexpected primary job")
            actual_jobs.add(job);z["planned"]|=planned;z["received"]|=planned;z["groups"].add(job)
        else:z["counter_groups"].add(tuple(e["liste"]))
        for b in blocks:
            target=b["target"];red=b["red"]
            # Red observations survive incomplete/aborted reports; never infer green in that case.
            good=b["expected"]-red if b["complete"] else set()
            z["rss"]=max(z["rss"] or 0,b["rss"])
            if primary:
                z["attempted"]|=target;z["seconds"]+=b["seconds"];z["states"][b["state"]]+=1
                z["red"]|=red-reg;z["reg_red"]|=red&reg
                z["green"]|=good&target;z["reg_green"]|=good&reg
                if b["count"] is None:z["missing_counts"]+=1
                else:z["reported"]+=b["count"]
                if not b["complete"]:z["incomplete"]+=1
                if b["complete"] and b["seconds"]>0:z["rates"].append(len(target)/b["seconds"])
                # /1 has no structured rule IDs or per-seed features; count only safe, fixed error categories.
                for line in b["lines"]:
                    if not isinstance(line,str):continue
                    for cat,marker in (("expectation","Expectation failed"),("assertion","Assertion failed"),("fatal","Fatal error")):
                        if marker in line:z["rules"][cat]+=1
            else:
                z["counter_seconds"]+=b["seconds"];z["counter_states"][b["state"]]+=1
                z["counter_red"]|=red;z["counter_green"]|=good
    need(expected_jobs is None or actual_jobs<=expected_jobs,"unexpected job")
    findings=[]
    for a,z in by_arch.items():
        opposite=by_arch[OTHER[a]]
        opp_red=opposite["red"]|opposite["reg_red"]|opposite["counter_red"]
        opp_green=(opposite["green"]|opposite["reg_green"]|opposite["counter_green"])-opp_red
        for s in sorted(z["red"]|z["reg_red"]):
            stage="bestätigt" if s in opp_red else ("nur "+a if s in opp_green else "unbestätigt")
            findings.append(dict(seed=s,arch=a,stufe=stage,regression=s in reg))
    counter_only=[]
    for a,z in by_arch.items():
        primary_all=z["red"]|z["reg_red"]|by_arch[OTHER[a]]["red"]|by_arch[OTHER[a]]["reg_red"]
        for s in sorted(z["counter_red"]-primary_all):
            counter_only.append(dict(seed=s,arch=a,stufe="unbestätigt",regression=s in reg))
    # Seed+architecture is the unit; regressions repeat in every block, count distinct only.
    lanes={}
    for a,z in by_arch.items():
        red=z["red"];green=z["green"]-red
        unknown=z["attempted"]-red-green
        missing=z["planned"]-z["attempted"]
        n=len(red)+len(green);sec=z["seconds"]
        lanes[a]=dict(jobs_observed=len(z["groups"]),planned_seeds=len(z["planned"]) if matrix is not None else None,
                      seeds_in_received_ranges=len(z["received"]),attempted_seeds=len(z["attempted"]),
                      resolved_new_seeds=n,green_new_seeds=len(green),red_new_seeds=len(red),
                      attempted_unresolved=len(unknown),unattempted_received_or_planned=len(missing),
                      regression_red=len(z["reg_red"]),regression_green=len(z["reg_green"]-z["reg_red"]),
                      regression_unique_observed=len(z["reg_red"]|z["reg_green"]),
                      reported_swift_cases=z["reported"],blocks_missing_case_count=z["missing_counts"],
                      incomplete_blocks=z["incomplete"],block_status=dict(z["states"]),
                      counter_jobs=len(z["counter_groups"]),counter_block_status=dict(z["counter_states"]),
                      compute_seconds=round(sec,3),counter_seconds=round(z["counter_seconds"],3),
                      resolved_new_per_compute_second=round(n/sec,4) if sec>0 else None,
                      median_complete_block_seeds_per_second=round(statistics.median(z["rates"]),4) if z["rates"] else None,
                      max_child_rss_mb=z["rss"],error_categories=dict(z["rules"]),
                      queue_wait_seconds=None)
    # Optional independently pinned Actions metadata. No timestamps in /1 itself.
    if job_meta is not None:
        need(isinstance(job_meta,list) and run is not None,"job metadata scope")
        seen=set();wait=defaultdict(list)
        for j in job_meta:
            a=j.get("arch");s=j.get("erster");n=j.get("anzahl");key=(a,s,n)
            need(key in actual_jobs and key not in seen and j.get("lauf")==run and j.get("versuch")==attempt,"job metadata identity")
            seen.add(key)
            def stamp(v):
                need(isinstance(v,str),"timestamp")
                x=datetime.fromisoformat(v.replace("Z","+00:00"));need(x.tzinfo is not None,"timestamp offset");return x
            seconds=(stamp(j["started_at"])-stamp(j["created_at"])).total_seconds()
            need(number(seconds,0,7*86400),"queue seconds");wait[a].append(seconds)
        for a in ARCHES:
            if len(wait[a])==lanes[a]["jobs_observed"] and wait[a]:
                lanes[a]["queue_wait_seconds"]={"min":min(wait[a]),"median":statistics.median(wait[a]),"max":max(wait[a]),"jobs":len(wait[a])}
    missing_jobs=None if expected_jobs is None else len(expected_jobs-actual_jobs)
    aggregate=None
    if gesamt is not None:
        need(isinstance(gesamt,dict) and gesamt.get("schema")==SCHEMA and isinstance(gesamt.get("je_arch"),dict) and isinstance(gesamt.get("funde"),list),"aggregate schema")
        # Aggregate lacks run/attempt pins. Cross-check selected directory only; never use its totals as evidence.
        upstream={(f.get("seed"),f.get("arch"),f.get("stufe"),f.get("regression")) for f in gesamt["funde"]}
        ours={(f["seed"],f["arch"],f["stufe"],f["regression"]) for f in findings}
        aggregate={"finding_set_matches":upstream==ours,
                   "primary_count_matches":gesamt.get("ergebnisse")==sum(z["jobs_observed"] for z in lanes.values()),
                   "counter_count_matches":gesamt.get("gegenproben")==sum(z["counter_jobs"] for z in lanes.values()),
                   "upstream_app_befund":gesamt.get("app_befund") is True,
                   "upstream_rechnerfehler":gesamt.get("rechnerfehler") is True}
    return dict(**({"regression_seeds": sorted(reg)} if regression_seeds is not None else {}), schema=OUTPUT,data_class="synthetic_example" if synthetic else "campaign_artifacts",
                run=run,attempt=attempt,app_commit=pins[2] if pins else None,
                patch_sha256=pins[3] if pins else None,generator=dict(pins[4]) if pins else None,
                input_sha256=sorted(digest(e) for e,_,_ in result_map.values()),
                duplicate_files=duplicates,expected_primary_jobs=len(expected_jobs) if expected_jobs is not None else None,
                missing_primary_jobs=missing_jobs,lanes=lanes,findings=findings,counterprobe_only_findings=counter_only,aggregate_check=aggregate,
                limitations=["No live status or native iOS acceptance.",
                             "No overall green without verified expected matrix and complete usable blocks.",
                             "Rule IDs and seed features not structured in /1; error categories are line counts, not violations.",
                             "RSS is cumulative child maximum within each job, not per-block memory or server RAM.",
                             "Queue wait requires separate matching Actions metadata; compute time excludes build and queue.",
                             "Confirmed across architectures is not Oracle reference or product acceptance."])
def table(result):
    cols=("arch","resolved_new_seeds","green_new_seeds","red_new_seeds","attempted_unresolved","compute_seconds",
          "resolved_new_per_compute_second","max_child_rss_mb","queue_wait_seconds")
    return [dict(arch=a,**{k:z[k] for k in cols[1:]}) for a,z in result["lanes"].items()]
