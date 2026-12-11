"""Reviewed task-specific sample sufficiency; no fixed global acquisition quota.
Structural and hash checks do not certify independent scientific review.
"""
import hashlib,json,re
from collections import Counter
from pathlib import Path
SPLITS=("dev","validation","holdout")
def need(ok,msg):
    if not ok:raise ValueError(msg)
def sample_plan_sha(manifest):
    return hashlib.sha256(json.dumps(manifest["sample_plan"],sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()).hexdigest()
def validate_sample_plan(m,root=None):
    need(m.get("schema")=="albumist-master10k-v1" and m.get("frozen") is True,"unapproved manifest")
    need(m.get("cross_corpus_near_duplicate_review")=="approved" and m.get("independent_group_split_review")=="approved","duplicate/split review absent")
    p=m.get("sample_plan")
    need(isinstance(p,dict) and p.get("schema")=="albumist-reviewed-sample-plan-v1" and p.get("review_status")=="approved","reviewed task-specific sample plan required")
    tasks=p.get("tasks")
    need(isinstance(tasks,list) and tasks and len(set(tasks))==len(tasks) and all(isinstance(t,str) and re.fullmatch(r"T(?:0[1-9]|1[0-4])",t) for t in tasks),"sample plan task scope")
    need(isinstance(p.get("rationale"),str) and len(p["rationale"].strip())>=20,"sample plan rationale missing")
    for key in ("minimum_natural_by_split","minimum_groups_by_split"):
        z=p.get(key);need(isinstance(z,dict) and set(z)==set(SPLITS) and all(type(v) is int and v>0 for v in z.values()),"sample plan split minima")
    rel=p.get("review_evidence_path");sha=p.get("review_evidence_sha256")
    need(isinstance(rel,str) and rel and not Path(rel).is_absolute() and ".." not in Path(rel).parts and isinstance(sha,str) and re.fullmatch(r"[a-f0-9]{64}",sha),"sample review evidence pin")
    if root is not None:
        root=Path(root).resolve();ev=(root/rel).resolve()
        need(ev.is_relative_to(root) and ev.is_file() and ev.stat().st_size<=4*1024**2,"sample review evidence missing")
        need(hashlib.sha256(ev.read_bytes()).hexdigest()==sha,"sample review evidence digest")
    rows=m.get("rows");need(isinstance(rows,list) and rows,"manifest rows missing")
    counts=Counter();sources={s:set() for s in SPLITS};parent={};group_splits={};ids=set();hashes=set()
    def find(k):
        while parent[k]!=k:parent[k]=parent[parent[k]];k=parent[k]
        return k
    for i,x in enumerate(rows):
        need(x.get("rights_status")=="approved" and x.get("privacy_status")=="approved" and x.get("rights_evidence") and x.get("source"),"rights/privacy/provenance missing")
        rid=x.get("id");h=x.get("sha256");s=x.get("split");g=x.get("groups")
        need(isinstance(rid,str) and rid not in ids and isinstance(h,str) and re.fullmatch(r"[a-f0-9]{64}",h) and h not in hashes,"duplicate or invalid identity")
        ids.add(rid);hashes.add(h)
        need(s in SPLITS and isinstance(g,list) and g and all(isinstance(k,str) and k for k in g),"split/groups missing")
        for k in g:
            need(group_splits.setdefault(k,s)==s,"group leakage")
            parent.setdefault(k,k)
        for k in g[1:]:parent[find(k)]=find(g[0])
        if x.get("kind")=="natural_photo":counts[s]+=1;sources[s].add(x["source"])
    comps={s:set() for s in SPLITS}
    for x in rows:
        if x.get("kind")=="natural_photo":comps[x["split"]].add(find(x["groups"][0]))
    for s in SPLITS:
        need(counts[s]>=p["minimum_natural_by_split"][s],"reviewed sample plan: insufficient natural photos in "+s)
        need(len(comps[s])>=p["minimum_groups_by_split"][s],"reviewed sample plan: insufficient independent groups in "+s)
    independent=p.get("independent_holdout_sources")
    need(isinstance(independent,list) and independent and len(set(independent))==len(independent) and all(isinstance(s,str) and s for s in independent),"independent source plan absent")
    need(set(independent)<=sources["holdout"] and not set(independent)&(sources["dev"]|sources["validation"]),"independent source holdout overlap or absent")
    return {"sample_plan_sha256":sample_plan_sha(m),"natural_rows":sum(counts.values()),"natural_by_split":dict(counts),"groups_by_split":{s:len(comps[s]) for s in SPLITS},"tasks":tasks}
def validate_gate(manifest,gate,mh):
    s=validate_sample_plan(manifest)
    need(gate.get("status")=="PASS_INPUT_GATE_ONLY" and gate.get("manifest_sha256")==mh and gate.get("sample_plan_sha256")==s["sample_plan_sha256"] and gate.get("kinds",{}).get("natural_photo")==s["natural_rows"],"reviewed sample gate receipt mismatch")
    return s
