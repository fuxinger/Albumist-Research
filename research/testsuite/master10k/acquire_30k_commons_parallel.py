#!/usr/bin/env python3
"""Resumable public original CC0 acquisition. Candidate bytes only, no admission/model tests."""
import collections,fcntl,hashlib,io,json,os,shutil,time,urllib.request,urllib.parse,urllib.error,threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from PIL import Image,ImageFile
ImageFile.LOAD_TRUNCATED_IMAGES=False
ROOT=Path.cwd();OUT=ROOT/"master30k_commons";OUT.mkdir(exist_ok=True)
TOPICS=("rural village","city square","public park","historic architecture","train station","railway landscape","road landscape","harbor boats","airport exterior","mountain trail","snow landscape","desert landscape","lake shoreline","forest path","waterfall","coastal cliffs","garden flowers","wild birds","wild mammals","insects macro","fruit vegetables","cooked food","kitchen objects","indoor architecture","night city","sunset clouds","rain landscape","autumn trees","spring landscape","museum exterior","bridge architecture","bicycle landscape","camping landscape","market produce","interior room","public monument")
OLD_PIN="a4e37bcb15245a87b2ed316ebde0adea1bcb6a40471b8a462f7b8df834d01d4c"
REPLACEMENT_PIN="4891fd91ae0d47cd4a0e7a20cd4969cef9915258b0a63fdfba061a47cc70d97b"
UA="AlbumistResearch/1.0 (bounded public photo provenance research; https://github.com/fuxinger/Albumist-Research)"
MAX_IMAGES=240;MAX_BYTES=600*1024*1024;MAX_SECONDS=510;MIN_FREE=2*1024**3;MAX_FILE=4*1024*1024
# Wikimedia robot policy: <=2 simultaneous requests; aggregate <=25 Mbps.
# Serial metadata, two bounded media workers, global start and byte pacing.
WORKERS=2; RATE=2*1024*1024; pacing=threading.Lock(); next_start=0.; next_byte=0.; stop_event=threading.Event()
def sha(b):return hashlib.sha256(b).hexdigest()
def get(url,cap):
 u=urllib.parse.urlparse(url)
 if u.scheme!="https" or u.hostname not in ("commons.wikimedia.org","upload.wikimedia.org"):raise ValueError("unexpected source")
 global next_start,next_byte
 if stop_event.is_set():raise ValueError("source stopped")
 with pacing:
  delay=max(0.,next_start-time.monotonic())
  if delay:time.sleep(delay)
  next_start=time.monotonic()+1.2
 if stop_event.is_set():raise ValueError("source stopped")
 req=urllib.request.Request(url,headers={"User-Agent":UA,"Accept":"*/*"})
 with urllib.request.urlopen(req,timeout=18) as q:
  if urllib.parse.urlparse(q.geturl()).hostname not in ("commons.wikimedia.org","upload.wikimedia.org"):raise ValueError("unexpected redirect")
  chunks=[];total=0
  while True:
   if stop_event.is_set():raise ValueError("source stopped")
   chunk=q.read(min(65536,cap+1-total))
   if not chunk:break
   total+=len(chunk)
   if total>cap:raise ValueError("byte limit")
   with pacing:
    now=time.monotonic();due=max(now,next_byte)+len(chunk)/RATE;next_byte=due
   delay=due-time.monotonic()
   if delay>0:time.sleep(delay)
   chunks.append(chunk)
  return b"".join(chunks)
def stop(e):return isinstance(e,urllib.error.HTTPError) and e.code in (403,429,503) or "maxlag" in str(e).lower() or "ratelimit" in str(e).lower()
def append(p,x):
 with p.open("a",encoding="utf-8") as f:
  f.write(json.dumps(x,ensure_ascii=False)+"\n");f.flush();os.fsync(f.fileno())
def read_rows(p):return [json.loads(l) for l in p.read_text().splitlines()] if p.exists() else []
def atomic(p,x):
 q=p.with_suffix(".tmp");q.write_text(json.dumps(x,indent=2));os.replace(q,p)
def main():
 raw=(ROOT/"master10k_reconciled_latest/candidate_manifest.json").read_bytes()
 rep=(ROOT/"master10k_commons_replacement/rows.jsonl").read_bytes()
 if sha(raw)!=OLD_PIN or sha(rep)!=REPLACEMENT_PIN:raise ValueError("prior inventory pin mismatch")
 old=json.loads(raw)["rows"];previous=[json.loads(l) for l in rep.splitlines()]
 journal=OUT/"rows.jsonl";attempts=OUT/"attempts.jsonl";rows=read_rows(journal)
 old_hash={x["sha256"] for x in old+previous};old_pages={x.get("attribution",{}).get("page","") for x in old}|{x["source_page"] for x in previous}
 seen={x["pageid"] for x in previous+rows};hashes={x["sha256"] for x in rows}
 if len(hashes)!=len(rows) or hashes&old_hash:raise ValueError("checkpoint duplicate")
 for x in rows:
  p=ROOT/x["path"]
  if not p.is_file() or p.stat().st_size!=x["bytes"]:raise ValueError("checkpoint size missing")
 processed={x["pageid"] for x in read_rows(attempts)}|seen
 state=OUT/"cursor.json";cursor=json.loads(state.read_text()) if state.exists() else {"topic":0,"offsets":{},"exhausted":[]}
 start=time.monotonic();added=0;added_bytes=0;skips=collections.Counter();errors=[];halt=None;batches=0
 def time_left():return time.monotonic()-start<MAX_SECONDS
 while added<MAX_IMAGES and added_bytes<MAX_BYTES and time_left() and len(cursor["exhausted"])<len(TOPICS):
  if shutil.disk_usage(OUT).free<MIN_FREE+MAX_FILE:halt="free_space_safety_floor";break
  i=cursor["topic"]%len(TOPICS);topic=TOPICS[i];key=str(i)
  if key in cursor["exhausted"]:
   cursor["topic"]=(i+1)%len(TOPICS);atomic(state,cursor);continue
  offset=cursor["offsets"].get(key,0);cache=OUT/f"search_{i:02d}_{offset:06d}.json"
  try:
   if cache.exists():raw=cache.read_bytes()
   else:
    params={"action":"query","format":"json","formatversion":"2","generator":"search","gsrsearch":topic+' filetype:bitmap incategory:"CC-Zero"',"gsrnamespace":"6","gsrlimit":"30","gsroffset":str(offset),"prop":"imageinfo","iiprop":"url|mime|size|sha1|timestamp|extmetadata","iiextmetadatafilter":"LicenseShortName|LicenseUrl|Artist|Credit|AttributionRequired|Restrictions|ImageDescription|ObjectName","maxlag":"5"}
    time.sleep(1.2);raw=get("https://commons.wikimedia.org/w/api.php?"+urllib.parse.urlencode(params),5*1024*1024)
    result=json.loads(raw)
    if "error" in result:raise ValueError(str(result["error"])[:200])
    cache.write_bytes(raw)
   result=json.loads(raw);pages=result.get("query",{}).get("pages",[]);batches+=1
  except Exception as e:
   errors.append({"topic":topic,"step":"search","error":str(e)[:200]});halt="source_refusal_or_search_error";break
  completed=True
  pending=[]
  # Metadata query is finished before any concurrent media request starts.
  for page in sorted(pages,key=lambda x:(x.get("index",9999),x["pageid"])):
   pid=page["pageid"]
   if pid in processed:continue
   info=(page.get("imageinfo") or [{}])[0];m={k:v.get("value") for k,v in info.get("extmetadata",{}).items()}
   reason=None
   if not(m.get("LicenseShortName")=="CC0" and "creativecommons.org/publicdomain/zero/1.0" in (m.get("LicenseUrl") or "") and m.get("Artist") and not m.get("Restrictions")):reason="rights_metadata_filter"
   elif info.get("mime")!="image/jpeg" or not(0<info.get("size",0)<=MAX_FILE) or min(info.get("width",0),info.get("height",0))<480:reason="format_or_size"
   elif not info.get("descriptionurl") or info["descriptionurl"] in old_pages:reason="existing_or_missing_page"
   if reason:
    append(attempts,{"pageid":pid,"topic":topic,"status":reason});processed.add(pid);skips[reason]+=1;continue
   pending.append((page,info,m))
  def fetch(task):
   page,info,m=task
   try:
    b=get(info["url"],MAX_FILE);h=sha(b)
    if len(b)!=info["size"] or hashlib.sha1(b).hexdigest()!=info["sha1"]:raise ValueError("original size/hash mismatch")
    with Image.open(io.BytesIO(b)) as im:im.verify()
    with Image.open(io.BytesIO(b)) as im:
     im.load();w,ht=im.size
     if im.format!="JPEG" or (w,ht)!=(info["width"],info["height"]):raise ValueError("decode/dimensions mismatch")
    return (b,h,w,ht),None
   except Exception as e:
    if stop(e):stop_event.set()
    return None,e
  with ThreadPoolExecutor(max_workers=WORKERS) as executor:
   while pending:
    if stop_event.is_set():halt="source_refusal_or_throttle";completed=False;break
    if not time_left() or shutil.disk_usage(OUT).free<MIN_FREE+2*MAX_FILE:completed=False;break
    count=min(WORKERS,len(pending),MAX_IMAGES-added,(MAX_BYTES-added_bytes)//MAX_FILE)
    if count<1:completed=False;break
    chunk,pending=pending[:count],pending[count:]
    # Single coordinator owns cursor, dedup and physical journal.
    results=list(executor.map(fetch,chunk))
    for (page,info,m),(payload,e) in zip(chunk,results):
     pid=page["pageid"]
     if e is not None:
      errors.append({"topic":topic,"pageid":pid,"step":"download","error":str(e)[:200]})
      if stop_event.is_set():halt="source_refusal_or_throttle";completed=False;continue
      append(attempts,{"pageid":pid,"topic":topic,"status":"download_error","error":str(e)[:200]});processed.add(pid);continue
     b,h,w,ht=payload
     if h in hashes or h in old_hash:
      append(attempts,{"pageid":pid,"topic":topic,"status":"exact_duplicate","sha256":h,"source_page":info["descriptionurl"]});processed.add(pid);skips["exact_duplicate"]+=1;continue
     dest=OUT/(h+".jpg");tmp=dest.with_suffix(".part");tmp.write_bytes(b);os.replace(tmp,dest)
     x={"id":"commons-cc0:"+str(pid),"pageid":pid,"title":page["title"],"source":"commons-cc0-30k","topic":topic,"path":str(dest.relative_to(ROOT)),"sha256":h,"bytes":len(b),"width":w,"height":ht,"source_page":info["descriptionurl"],"source_file":info["url"],"source_file_sha1":info["sha1"],"source_timestamp":info["timestamp"],"source_metadata":m,"source_response_sha256":sha(raw),"kind":"unreviewed_photo_candidate","rights_status":"pending","privacy_status":"pending","split":"unassigned"}
     append(journal,x);rows.append(x);processed.add(pid);hashes.add(h);added+=1;added_bytes+=len(b)
    if stop_event.is_set():halt="source_refusal_or_throttle";completed=False;break
  if completed:
   next_offset=result.get("continue",{}).get("gsroffset")
   if type(next_offset) is int and next_offset>offset:cursor["offsets"][key]=next_offset
   else:cursor["exhausted"].append(key)
   cursor["topic"]=(i+1)%len(TOPICS);atomic(state,cursor)
  if halt or not completed:break
 result={"status":"CANDIDATE_ACQUISITION_ONLY","added":added,"added_bytes":added_bytes,"physical_unique_jpeg_candidates":len(rows),"bytes":sum(x["bytes"] for x in rows),"topic_counts":dict(collections.Counter(x["topic"] for x in rows)),"search_batches":batches,"download_workers":WORKERS,"aggregate_target_bytes_per_second":RATE,"skip_counts":dict(skips),"errors":errors,"halt_reason":halt,"journal_sha256":sha(journal.read_bytes()) if journal.exists() else None,"cursor":cursor,"free_bytes":shutil.disk_usage(OUT).free,"rights_review_complete":False,"privacy_review_complete":False,"model_tests_authorized":False,"scope":"Source-reported CC0 originals, exact original byte hash and strict JPEG decode; candidate topics not confirmed labels. Incremental near-duplicate, group/source and rights/privacy review pending."}
 atomic(OUT/"summary.json",result);print(json.dumps(result),flush=True)
if __name__=="__main__":
 with (OUT/"writer.lock").open("a") as lock:
  fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB);main()
