#!/usr/bin/env python3
"""Fail-closed input gate for the final 10k tournament. No model execution."""
import argparse, hashlib, json, re, sys, zipfile, io
from pathlib import Path
from collections import Counter
from sample_plan import validate_sample_plan
from PIL import Image, ImageFile
ImageFile.LOAD_TRUNCATED_IMAGES=False
def sha(data): return hashlib.sha256(data).hexdigest()
def need(ok,msg):
    if not ok: raise ValueError(msg)
def verify(manifest,root):
    rows=manifest["rows"]; seen=set(); ids=set(); groups={}; splits=Counter(); sources=Counter(); kinds=Counter(); zips={}
    need(manifest.get("schema")=="albumist-master10k-v1","wrong manifest schema")
    need(manifest.get("frozen") is True,"manifest not frozen")
    need(manifest.get("cross_corpus_near_duplicate_review")=="approved","near-duplicate review absent")
    need(manifest.get("independent_group_split_review")=="approved","split review absent")
    def path(s):
        p=(root/s).resolve()
        need(p.is_relative_to(root),"path outside corpus")
        return p
    try:
        for x in rows:
            i=x["id"]; h=x["sha256"]; kind=x["kind"]
            need(i not in ids and h not in seen and re.fullmatch("[0-9a-f]{64}",h),f"{i}: duplicate or invalid hash")
            need(kind in ("natural_photo","catalog","document_photo","document_scan","screenshot","synthetic","video","pdf"),f"{i}: unknown kind")
            need(x.get("rights_status")=="approved" and x.get("privacy_status")=="approved" and x.get("rights_evidence") and x.get("source"),f"{i}: rights/privacy/provenance missing")
            need(x["split"] in ("dev","validation","holdout"),f"{i}: unknown split")
            need(bool(x["groups"]),f"{i}: missing groups")
            for g in x["groups"]:
                need(bool(g) and groups.setdefault(g,x["split"])==x["split"],f"{i}: group leakage {g}")
            if x.get("archive_path"):
                p=path(x["archive_path"])
                if p not in zips:
                    with p.open("rb") as f: archive_sha=hashlib.file_digest(f,"sha256").hexdigest()
                    zips[p]=(zipfile.ZipFile(p),archive_sha)
                z,archive_sha=zips[p]
                need(archive_sha==x["archive_sha256"],f"{i}: archive mismatch")
                b=z.read(x["member"])
            else:b=path(x["path"]).read_bytes()
            need(len(b)==x["bytes"] and sha(b)==h,f"{i}: bytes/hash mismatch")
            if kind not in ("video","pdf"):
                with Image.open(io.BytesIO(b)) as im: im.verify()
                with Image.open(io.BytesIO(b)) as im: im.load()
            ids.add(i);seen.add(h);kinds[kind]+=1
            if kind=="natural_photo":splits[x["split"]]+=1;sources[x["source"]]+=1
        plan=validate_sample_plan(manifest,root)
        need(all(splits[k]>0 for k in ("dev","validation","holdout")),"missing natural photo split")
        need(len(sources)>=2,"missing source diversity")
        return {"status":"PASS_INPUT_GATE_ONLY",**plan,"kinds":dict(kinds),"natural_splits":dict(splits),"natural_sources":dict(sources),"groups":len(groups),"rows":len(rows),"limitations":"Does not prove rights judgements, near-duplicate decisions, annotation quality, video/PDF decoding, split independence or model performance; independent audits and task gates remain required."}
    finally:
        for z,_ in zips.values():z.close()
def main():
    p=argparse.ArgumentParser();p.add_argument("--manifest",type=Path,required=True);p.add_argument("--root",type=Path,required=True);p.add_argument("--out",type=Path,required=True);a=p.parse_args()
    if a.out.exists():raise FileExistsError(a.out)
    raw=a.manifest.read_bytes()
    try:result=verify(json.loads(raw),a.root.resolve())
    except Exception as e:result={"status":"BLOCKED","reason":str(e)}
    result["manifest_sha256"]=sha(raw)
    with a.out.open("x") as f:json.dump(result,f,indent=2)
    print(json.dumps(result));return 0 if result["status"]=="PASS_INPUT_GATE_ONLY" else 2
if __name__=="__main__":sys.exit(main())
