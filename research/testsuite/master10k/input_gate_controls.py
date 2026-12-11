#!/usr/bin/env python3
"""Synthetic controls only. Never count fixture pixels toward research corpus."""
import copy, hashlib, io, json, tempfile
from pathlib import Path
from PIL import Image
from input_gate import verify,sha
def main():
    checks=[]
    with tempfile.TemporaryDirectory() as d:
        root=Path(d)
        # 12 tiny distinct PNGs serve solely as unit-test fixtures.
        rows=[]
        for i in range(12):
            b=io.BytesIO();Image.new("RGB",(2,2),(i%256,i//256,0)).save(b,format="PNG");raw=b.getvalue()
            p=root/f"{i}.png";p.write_bytes(raw)
            rows.append({"id":str(i),"sha256":sha(raw),"bytes":len(raw),"kind":"natural_photo","source":"synthetic-holdout" if i%3==2 else "synthetic-development","rights_status":"approved","privacy_status":"approved","rights_evidence":"generated fixture only","split":["dev","validation","holdout"][i%3],"groups":[f"fixture-{i}"],"path":p.name})
        evidence=b"Generated fixture sample plan review only";(root/"review.json").write_bytes(evidence)
        plan={"schema":"albumist-reviewed-sample-plan-v1","review_status":"approved","tasks":["T02"],"rationale":"Generated controls only, no scientific sufficiency claim","minimum_natural_by_split":{s:4 for s in ("dev","validation","holdout")},"minimum_groups_by_split":{s:4 for s in ("dev","validation","holdout")},"independent_holdout_sources":["synthetic-holdout"],"review_evidence_path":"review.json","review_evidence_sha256":sha(evidence)}
        m={"schema":"albumist-master10k-v1","frozen":True,"cross_corpus_near_duplicate_review":"approved","independent_group_split_review":"approved","sample_plan":plan,"rows":rows}
        assert verify(m,root)["status"]=="PASS_INPUT_GATE_ONLY";checks.append("synthetic task-specific sample boundary positive")
        def reject(name,mutate,expected):
            x=copy.deepcopy(m);mutate(x)
            try:verify(x,root)
            except Exception as e:
                if expected not in str(e):raise AssertionError((name,str(e))) from e
                checks.append(name);return
            raise AssertionError(name+" unexpectedly passed")
        reject("reviewed minimum insufficient",lambda x:x["rows"].pop(),"insufficient natural photos")
        reject("catalog does not count",lambda x:x["rows"][0].update(kind="catalog"),"insufficient natural photos")
        reject("missing sample plan",lambda x:x.pop("sample_plan"),"sample plan required")
        reject("unapproved sample plan",lambda x:x["sample_plan"].update(review_status="pending"),"sample plan required")
        reject("sample evidence wrong",lambda x:x["sample_plan"].update(review_evidence_sha256="0"*64),"evidence digest")
        reject("group support insufficient",lambda x:x["rows"][3].update(groups=x["rows"][0]["groups"]),"insufficient independent groups")
        reject("source overlap",lambda x:x["rows"][0].update(source="synthetic-holdout"),"source holdout overlap")
        reject("not frozen",lambda x:x.update(frozen=False),"not frozen")
        reject("near duplicate review missing",lambda x:x.update(cross_corpus_near_duplicate_review="pending"),"near-duplicate review")
        reject("split review missing",lambda x:x.update(independent_group_split_review="pending"),"split review")
        reject("duplicate id",lambda x:x["rows"][1].update(id="0"),"duplicate")
        reject("duplicate bytes",lambda x:x["rows"][1].update(sha256=x["rows"][0]["sha256"],bytes=x["rows"][0]["bytes"],path=x["rows"][0]["path"]),"duplicate")
        reject("cross split group",lambda x:x["rows"][1].update(groups=x["rows"][0]["groups"]),"group leakage")
        reject("unapproved rights",lambda x:x["rows"][0].update(rights_status="pending"),"rights/privacy")
        reject("unapproved privacy",lambda x:x["rows"][0].update(privacy_status="pending"),"rights/privacy")
        reject("wrong hash",lambda x:x["rows"][0].update(sha256="0"*64),"hash mismatch")
        reject("wrong size",lambda x:x["rows"][0].update(bytes=1),"hash mismatch")
        reject("path escape",lambda x:x["rows"][0].update(path="../escape"),"outside corpus")
        raw=b"not an image";(root/"invalid.png").write_bytes(raw)
        reject("decode failure with matching hash",lambda x:x["rows"][0].update(path="invalid.png",sha256=sha(raw),bytes=len(raw)),"cannot identify image")
    result={"status":"PASS_SYNTHETIC_GATE_CONTROLS","count":len(checks),"checks":checks,"scope":"Generated control fixtures only, never actual natural photos or rights evidence."}
    print(json.dumps(result));return result
if __name__=="__main__":main()
