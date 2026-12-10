#!/usr/bin/env python3
"""Verify public source license evidence, not identities or privacy.
Official Commons metadata batches; official GLDv2 index membership. No image inference."""
import csv,hashlib,io,json,re,time,urllib.request,urllib.parse,collections
from pathlib import Path
ROOT=Path.cwd();OUT=ROOT/"master10k_source_rights";OUT.mkdir(exist_ok=True)
UA="AlbumistResearch/1.0 (public dataset provenance verification; non-interactive research)"
def sha(b):return hashlib.sha256(b).hexdigest()
def get(url,cap):
 req=urllib.request.Request(url,headers={"User-Agent":UA,"Accept":"application/json,text/csv,*/*"})
 with urllib.request.urlopen(req,timeout=30) as f:
  b=f.read(cap+1)
  if len(b)>cap:raise ValueError("response cap")
  return b
def main():
 m=json.loads((ROOT/"master10k_reconciled_latest/candidate_manifest.json").read_text())
 bulk=json.loads((ROOT/"bulk_public29/manifest.json").read_text())
 rows={x["sha256"]:x for x in m["rows"] if x["source"]=="commons-quality"}
 meta={x["sha256"]:x["metadata"] for x in bulk["rows"] if x["source"]=="commons-quality"}
 need=len(rows)==len(meta)==200
 if not need:raise ValueError("Commons manifest mismatch")
 titles={"File:"+x["file"]:h for h,x in meta.items()}
 if len(titles)!=200:raise ValueError("duplicate Commons titles")
 summary={"scope":"Official current Commons image metadata and publisher index membership evidence. No independent pixel equivalence, blanket license warranty, privacy clearance or model execution.","commons":{"requested":len(titles),"batches":[],"errors":[]},"gldv2":{}}
 receipts=[]
 for i in range(0,len(titles),25):
  batch=list(titles)[i:i+25]
  query=urllib.parse.urlencode({"action":"query","format":"json","formatversion":"2","titles":"|".join(batch),"prop":"imageinfo","iiprop":"extmetadata|url|sha1","iiextmetadatafilter":"LicenseShortName|LicenseUrl|UsageTerms|AttributionRequired|Restrictions","redirects":"1","maxlag":"5"})
  url="https://commons.wikimedia.org/w/api.php?"+query
  try:
   raw=get(url,4*1024*1024);v=json.loads(raw)
   if "error" in v:raise ValueError(str(v["error"])[:160])
   q=v["query"];alias={x["from"]:x["to"] for x in q.get("normalized",[])+q.get("redirects",[])}
   pages={x["title"]:x for x in q["pages"]}
   for t in batch:
    u=t
    for _ in range(5):
     if u not in alias:break
     u=alias[u]
    page=pages.get(u,{});ii=page.get("imageinfo",[])
    info=ii[0] if ii else {};md={k:x.get("value") for k,x in info.get("extmetadata",{}).items()}
    license=md.get("LicenseShortName","");lu=md.get("LicenseUrl","")
    ok=(license=="CC0" and "creativecommons.org/publicdomain/zero/" in lu) or license in ("Public domain","PDM","Public Domain Mark")
    status="source_cc0_pd_metadata_confirmed" if ok else "source_license_not_confirmed"
    receipts.append({"sha256":titles[t],"requested_title":t,"returned_title":u,"source_url":info.get("descriptionurl"),"current_file_sha1":info.get("sha1"),"license_metadata":md,"status":status,"batch_sha256":sha(raw)})
   summary["commons"]["batches"].append({"count":len(batch),"response_sha256":sha(raw)})
  except Exception as e:
   summary["commons"]["errors"].append({"batch":i//25,"error":str(e)[:250]})
   # No repeat on refusal or rate-limit; leave the unverified remainder pending.
   if any(x in str(e) for x in ("403","429","maxlag")):break
  time.sleep(2)
 (OUT/"commons_source_receipts.json").write_text(json.dumps(receipts,indent=2))
 summary["commons"]["returned"]=len(receipts);summary["commons"]["statuses"]=dict(collections.Counter(x["status"] for x in receipts))
 summary["commons"]["receipts_sha256"]=sha((OUT/"commons_source_receipts.json").read_bytes())
 try:
  url="https://s3.amazonaws.com/google-landmark/metadata/index.csv";raw=get(url,40*1024*1024)
  reader=csv.DictReader(io.StringIO(raw.decode("utf-8-sig")));ids={x["id"] for x in reader}
  target={x["id"]:x["sha256"] for x in m["rows"] if x["source"]=="gldv2"}
  matched=sorted(set(target)&ids)
  f=OUT/"gld_index_membership.json";f.write_text(json.dumps([{"id":i,"sha256":target[i],"publisher_index_membership":True} for i in matched],indent=2))
  summary["gldv2"]={"source":url,"source_sha256":sha(raw),"publisher_index_ids":len(ids),"target_images":len(target),"matched":len(matched),"missing":len(target)-len(matched),"membership_sha256":sha(f.read_bytes()),"license_scope":"Publisher explicitly identifies index as CC0 or public domain; exact individual license/creator/original page not provided by index.csv. Source scope only."}
 except Exception as e:summary["gldv2"]={"error":str(e)[:250]}
 summary["flickr"]={"status":"original per-image publisher attribution available; independent source verification pending","note":"Use authorized official API or other reliable original-license evidence; no API-key bypass. No assumption that public license metadata clears privacy."}
 summary["model_tests_authorized"]=False
 (OUT/"summary.json").write_text(json.dumps(summary,indent=2));print(json.dumps(summary),flush=True)
if __name__=="__main__":main()
