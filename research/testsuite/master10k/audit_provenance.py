#!/usr/bin/env python3
"""Inventory acquisition provenance and declared licenses without repeating image decoding.
Does not certify publisher claims, individual rights, privacy or final admission.
"""
import json,hashlib,collections
from pathlib import Path
ROOT=Path.cwd();OUT=ROOT/"master10k_provenance";OUT.mkdir(exist_ok=True)
def load(p):
 b=(ROOT/p).read_bytes();return json.loads(b),hashlib.sha256(b).hexdigest()
def main():
 m,mh=load("master10k_reconciled/candidate_manifest.json");bulk,bh=load("bulk_public29/manifest.json");old,oh=load("landmark27/manifest.json");gld,gh=load("bulk_public28/manifest.json")
 commons={x["sha256"]:x.get("metadata",{}) for x in bulk["rows"] if x["source"]=="commons-quality"}
 gld_ids={(x["id"],x["sha256"]) for x in old["rows"]}|{(x["id"],x["sha256"]) for x in gld["rows"]}
 counts=collections.Counter();licenses=collections.Counter();missing=collections.Counter();source_split=collections.Counter();candidates=[]
 for x in m["rows"]:
  s=x["source"];counts[s]+=1;source_split[(s,x["split"])]+=1;reason=[];lic=None
  if s=="openimages-v7":
   a=x.get("attribution",{});lic=a.get("License")
   for k in ("Author","AuthorProfileURL","Title","OriginalURL","OriginalLandingURL","License","OriginalMD5"):
    if not a.get(k):reason.append("missing:"+k)
   if not isinstance(lic,str) or not lic.startswith(("http://creativecommons.org/","https://creativecommons.org/")):reason.append("license URL not recognized as CC declaration")
   if not x.get("source_url"):reason.append("missing:source_url")
   scope="Open Images publisher metadata; not independent individual verification"
  elif s=="commons-quality":
   a=commons.get(x["sha256"],{});lic=a.get("license")
   for k in ("license","author","page","url","file"):
    if not a.get(k):reason.append("missing:"+k)
   scope="Commons corpus source metadata; individual page and privacy review pending"
  elif s=="gldv2":
   lic="publisher CC0/PD scope; individual row license not preserved"
   if (x["id"],x["sha256"]) not in gld_ids:reason.append("unbound original source row")
   reason.append("individual license/provenance review pending")
   scope="Landmark dataset publisher scope, not individual-rights verification"
  else:
   lic="catalog license separately pending";reason.append("catalog rights scope separate");scope="catalog"
  licenses[(s,str(lic))]+=1
  for v in reason:missing[(s,v)]+=1
  candidates.append({"id":x["id"],"sha256":x["sha256"],"source":s,"declared_license":lic,"metadata_complete":not reason,"issues":reason,"scope":scope})
 summary={"status":"PROVENANCE_INVENTORY_ONLY","candidate_manifest_sha256":mh,"source_pins":{"bulk_public29":bh,"landmark27":oh,"bulk_public28":gh},"counts":dict(counts),"declared_licenses":[{"source":s,"license":l,"count":n} for (s,l),n in licenses.items()],"missing_fields":[{"source":s,"issue":l,"count":n} for (s,l),n in missing.items()],"source_splits":[{"source":s,"split":l,"count":n} for (s,l),n in source_split.items()],"natural_rows_with_complete_declared_metadata":sum(x["source"]!="abo-catalog" and x["metadata_complete"] for x in candidates),"individual_rights_review_complete":False,"privacy_review_complete":False,"near_duplicate_review_complete":False,"model_tests_authorized":False}
 (OUT/"inventory.json").write_text(json.dumps(candidates,indent=2));(OUT/"summary.json").write_text(json.dumps(summary,indent=2));print(json.dumps(summary))
if __name__=="__main__":main()
