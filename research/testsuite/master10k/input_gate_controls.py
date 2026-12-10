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
        # 10,000 tiny distinct PNGs serve solely as unit-test fixtures.
        rows=[]
        for i in range(10000):
            b=io.BytesIO();Image.new("RGB",(2,2),(i%256,i//256,0)).save(b,format="PNG");raw=b.getvalue()
            p=root/f"{i}.png";p.write_bytes(raw)
            rows.append({"id":str(i),"sha256":sha(raw),"bytes":len(raw),"kind":"natural_photo","source":f"synthetic-control-{i%2}","rights_status":"approved","privacy_status":"approved","rights_evidence":"generated fixture only","split":["dev","validation","holdout"][i%3],"groups":[f"fixture-{i}"],"path":p.name})
        m={"schema":"albumist-master10k-v1","frozen":True,"cross_corpus_near_duplicate_review":"approved","independent_group_split_review":"approved","rows":rows}
        assert verify(m,root)["status"]=="PASS_INPUT_GATE_ONLY";checks.append("synthetic 10000 boundary positive")
        def reject(name,mutate,expected):
            x=copy.deepcopy(m);mutate(x)
            try:verify(x,root)
            except Exception as e:
                if expected not in str(e):raise AssertionError((name,str(e))) from e
                checks.append(name);return
            raise AssertionError(name+" unexpectedly passed")
        reject("9999 insufficient",lambda x:x["rows"].pop(),"fewer than 10000")
        reject("catalog does not count",lambda x:x["rows"][0].update(kind="catalog"),"fewer than 10000")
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
