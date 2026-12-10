#!/usr/bin/env python3
"""Bounded public Commons CC0 replacement pool, no admission or model inference.
Respect server refusals; never infer privacy, photographic content or split independence."""
import json,hashlib,time,collections,urllib.request,urllib.parse,urllib.error,io,os,re
from pathlib import Path
from PIL import Image,ImageFile
ImageFile.LOAD_TRUNCATED_IMAGES=False
ROOT=Path.cwd();OUT=ROOT/"master10k_commons_replacement";OUT.mkdir(exist_ok=True)
TOPICS=("mountain landscape","forest trees","river waterfall","coast sea","wild birds","wild mammals","flowers plants","architecture exterior","bridge railway","street building","food fruit","weather clouds")
PIN="a4e37bcb15245a87b2ed316ebde0adea1bcb6a40471b8a462f7b8df834d01d4c"
UA="AlbumistResearch/1.0 (bounded public photo provenance research; https://github.com/fuxinger/Albumist-Research)"
MAX_IMAGES=144;MAX_SECONDS=510
def sha(b):return hashlib.sha256(b).hexdigest()
def get(url,cap):
 u=urllib.parse.urlparse(url)
 if u.scheme!="https" or u.hostname not in ("commons.wikimedia.org","upload.wikimedia.org"):raise ValueError("unexpected source")
 req=urllib.request.Request(url,headers={"User-Agent":UA,"Accept":"*/*"})
 with urllib.request.urlopen(req,timeout=18) as q:
  if urllib.parse.urlparse(q.geturl()).hostname not in ("commons.wikimedia.org","upload.wikimedia.org"):raise ValueError("unexpected redirect")
  b=q.read(cap+1)
  if len(b)>cap:raise ValueError("byte limit")
  return b
def stop(e):return isinstance(e,urllib.error.HTTPError) and e.code in (403,429,503) or "maxlag" in str(e).lower() or "ratelimit" in str(e).lower()
def append(p,x):
 with p.open("a",encoding="utf-8") as f:f.write(json.dumps(x,ensure_ascii=False)+"\n")
def main():
 raw=(ROOT/"master10k_reconciled_latest/candidate_manifest.json").read_bytes()
 if sha(raw)!=PIN:raise ValueError("inventory pin mismatch")
 old=json.loads(raw)["rows"];old_hash={x["sha256"] for x in old};old_pages={x.get("attribution",{}).get("page","") for x in old}
 journal=OUT/"rows.jsonl";rows=[json.loads(l) for l in journal.read_text().splitlines()] if journal.exists() else []
 for x in rows:
  p=ROOT/x["path"]
  if not p.is_file() or sha(p.read_bytes())!=x["sha256"]:raise ValueError("checkpoint file missing or changed")
 seen={x["pageid"] for x in rows};hashes={x["sha256"] for x in rows};topic_counts=collections.Counter(x["topic"] for x in rows);errors=[];skip=collections.Counter();batches=[];start=time.monotonic();halt=None
 for topic in TOPICS:
  if halt or len(rows)>=MAX_IMAGES or time.monotonic()-start>MAX_SECONDS:break
  if topic_counts[topic]>=12:continue
  # The search term is only a candidate label, not a confirmed description.
  query=topic+' filetype:bitmap incategory:"CC-Zero"'
  params={"action":"query","format":"json","formatversion":"2","generator":"search","gsrsearch":query,"gsrnamespace":"6","gsrlimit":"30","prop":"imageinfo","iiprop":"url|mime|size|sha1|timestamp|extmetadata","iiextmetadatafilter":"LicenseShortName|LicenseUrl|Artist|Credit|AttributionRequired|Restrictions|ImageDescription|ObjectName","maxlag":"5"}
  try:
   time.sleep(1.2);raw=get("https://commons.wikimedia.org/w/api.php?"+urllib.parse.urlencode(params),5*1024*1024)
   result=json.loads(raw)
   if "error" in result:raise ValueError(str(result["error"])[:200])
   pages=result.get("query",{}).get("pages",[])
   batch_sha=sha(raw);(OUT/("search_"+str(TOPICS.index(topic))+".json")).write_bytes(raw)
   batches.append({"topic":topic,"source_response_sha256":batch_sha,"returned":len(pages)})
  except Exception as e:
   errors.append({"topic":topic,"step":"search","error":str(e)[:200]})
   if stop(e):halt="source_refusal_or_throttle";break
   continue
  for page in sorted(pages,key=lambda x:(x.get("index",9999),x["pageid"])):
   if len(rows)>=MAX_IMAGES or topic_counts[topic]>=12 or time.monotonic()-start>MAX_SECONDS:break
   if page["pageid"] in seen:skip["existing_page"]+=1;continue
   info=(page.get("imageinfo") or [{}])[0];m={k:v.get("value") for k,v in info.get("extmetadata",{}).items()}
   if not(m.get("LicenseShortName")=="CC0" and "creativecommons.org/publicdomain/zero/1.0" in (m.get("LicenseUrl") or "") and m.get("Artist") and not m.get("Restrictions")):skip["rights_metadata_filter"]+=1;continue
   if info.get("mime")!="image/jpeg" or not(0<info.get("size",0)<=4*1024*1024) or min(info.get("width",0),info.get("height",0))<480:skip["format_or_size"]+=1;continue
   if not info.get("descriptionurl") or info["descriptionurl"] in old_pages:skip["existing_or_missing_page"]+=1;continue
   try:
    time.sleep(1.2);b=get(info["url"],4*1024*1024);h=sha(b)
    if len(b)!=info["size"] or hashlib.sha1(b).hexdigest()!=info["sha1"]:raise ValueError("original file size/hash differs")
    with Image.open(io.BytesIO(b)) as im:im.verify()
    with Image.open(io.BytesIO(b)) as im:
     im.load();w,ht=im.size
     if im.format!="JPEG" or (w,ht)!=(info["width"],info["height"]):raise ValueError("decode/dimensions mismatch")
    if h in hashes or h in old_hash:
     append(OUT/"exact_duplicate_receipts.jsonl",{"pageid":page["pageid"],"sha256":h,"source_page":info["descriptionurl"],"topic":topic});skip["exact_duplicate_preserved_as_receipt"]+=1;continue
    dest=OUT/(h+".jpg");tmp=dest.with_suffix(".part");tmp.write_bytes(b);os.replace(tmp,dest)
    x={"id":"commons-cc0:"+str(page["pageid"]),"pageid":page["pageid"],"title":page["title"],"source":"commons-cc0-replacement","topic":topic,"path":str(dest.relative_to(ROOT)),"sha256":h,"bytes":len(b),"width":w,"height":ht,"source_page":info["descriptionurl"],"source_file":info["url"],"source_file_sha1":info["sha1"],"source_timestamp":info["timestamp"],"source_metadata":m,"source_response_sha256":batch_sha,"kind":"unreviewed_photo_candidate","rights_status":"pending","privacy_status":"pending","split":"unassigned"}
    append(journal,x);rows.append(x);seen.add(page["pageid"]);hashes.add(h);topic_counts[topic]+=1
   except Exception as e:
    errors.append({"topic":topic,"pageid":page["pageid"],"step":"download","error":str(e)[:200]})
    if stop(e):halt="source_refusal_or_throttle";break
 result={"status":"REPLACEMENT_POOL_ONLY","original_inventory_sha256":PIN,"physical_unique_jpeg_candidates":len(rows),"topic_counts":dict(topic_counts),"bytes":sum(x["bytes"] for x in rows),"search_batches":batches,"skip_counts":dict(skip),"errors":errors,"halt_reason":halt,"journal_sha256":sha(journal.read_bytes()) if journal.exists() else None,"rights_review_complete":False,"privacy_review_complete":False,"cross_corpus_near_duplicate_review":False,"model_tests_authorized":False,"scope":"Source-reported CC0, exact original SHA1/size and local JPEG decode; subject labels from search only, author/group and rights/privacy review pending. No new admitted natural photo count."}
 (OUT/"summary.json").write_text(json.dumps(result,indent=2));print(json.dumps(result),flush=True)
if __name__=="__main__":main()
