#!/usr/bin/env python3
"""Bounded, resumable Commons photo acquisition; no generated images or URL-only counts."""
import argparse, hashlib, html, io, json, re, subprocess, time, urllib.parse, urllib.request
from pathlib import Path
from PIL import Image, ImageOps
ROOT=Path("research/datasets/git2000")
API="https://commons.wikimedia.org/w/api.php"
AGENT="AlbumistPublicResearchCorpus/1.0 (https://github.com/fuxinger/Albumist-Research)"
GROUPS={
 "landscape":["mountain landscape","waterfall landscape","coastal landscape","desert landscape","forest landscape"],
 "architecture":["historic building exterior","castle architecture","bridge architecture","church exterior","temple architecture"],
 "travel":["national park landscape","public square architecture","archaeological site ruins","lighthouse exterior","railway station exterior"],
 "animals":["wild bird photograph","butterfly insect photograph","wild mammal photograph","fish underwater photograph"],
 "plants":["flower photograph","tree photograph","mushroom photograph","leaf photograph"],
 "food":["food dish photograph","fruit photograph","bread photograph","vegetable photograph"],
 "transport":["train locomotive photograph","aircraft photograph","ship photograph","car photograph"],
 "objects":["ceramic vessel photograph","musical instrument photograph","tool photograph","furniture photograph"],
}
BAD=re.compile(r"\b(portraits?|people|persons?|children|child|weddings?|selfies?|faces?|nude|naked|passport|screenshots?|drawings?|illustrations?|paintings?|maps?|logos?|AI.generated|synthetic|renderings?)\b",re.I)
LICENSES={"CC0":"https://creativecommons.org/publicdomain/zero/1.0/"}
for kind in ("by","by-sa"):
 for v in ("2.0","2.5","3.0","4.0"):
  LICENSES["CC "+kind.upper()+" "+v]="https://creativecommons.org/licenses/"+kind+"/"+v+"/"
Image.MAX_IMAGE_PIXELS=25_000_000
def clean(s): return html.unescape(re.sub(r"<[^>]+>"," ",s or "")).strip()
def fetch(url,limit):
 u=urllib.parse.urlparse(url)
 if u.scheme!="https" or u.hostname not in ("commons.wikimedia.org","upload.wikimedia.org"):
  raise ValueError("unexpected source host")
 for n in range(4):
  try:
   time.sleep(.65)
   req=urllib.request.Request(url,headers={"User-Agent":AGENT,"Accept":"application/json,image/jpeg,*/*"})
   with urllib.request.urlopen(req,timeout=40) as f:
    end=urllib.parse.urlparse(f.geturl())
    if end.scheme!="https" or end.hostname not in ("commons.wikimedia.org","upload.wikimedia.org"):raise ValueError("unexpected redirect")
    b=f.read(limit+1)
    if len(b)>limit: raise ValueError("size limit")
    return b
  except Exception:
   if n==3: raise
   time.sleep(2**n*3)
def pages(query):
 p=dict(action="query",format="json",formatversion=2,generator="search",gsrsearch="filetype:bitmap "+query,gsrnamespace=6,gsrlimit=40,prop="imageinfo|categories",iiprop="url|size|sha1|mime|extmetadata",iiurlwidth=960,cllimit=50)
 for _ in range(125):
  o=json.loads(fetch(API+"?"+urllib.parse.urlencode(p),12_000_000))
  if "error" in o:raise ValueError(str(o["error"]))
  yield from o.get("query",{}).get("pages",[])
  if not o.get("continue"):break
  p.update(o["continue"])
def dhash(im):
 a=im.convert("L").resize((9,8),Image.Resampling.LANCZOS)
 z=list(a.getdata());return sum((z[y*9+x]>z[y*9+x+1])<<(y*8+x) for y in range(8) for x in range(8))
def admissible(page):
 ii=page.get("imageinfo",[{}])[0];meta=ii.get("extmetadata",{})
 get=lambda k:clean(meta.get(k,{}).get("value",""))
 lic=get("LicenseShortName");url=get("LicenseUrl").replace("http://","https://")
 author=get("Artist")
 desc=get("ImageDescription")
 categories=" ".join(c.get("title","") for c in page.get("categories",[]))
 title=page.get("title","")
 if ii.get("mime")!="image/jpeg" or not title.lower().endswith((".jpg",".jpeg")):return
 if lic not in LICENSES or url.rstrip("/")!=LICENSES[lic].rstrip("/") or not author:return
 if BAD.search(title+" "+desc+" "+categories):return
 if not ii.get("sha1") or not ii.get("thumburl") or not ii.get("descriptionurl"):return
 return ii,dict(title=title,author=author,license=lic,license_url=LICENSES[lic],credit=get("Credit"),source_page=ii["descriptionurl"],source_sha1=ii["sha1"],source_url=ii["url"],download_url=ii["thumburl"],description=desc[:500],source_width=ii.get("width"),source_height=ii.get("height"))
def normalize(data):
 with Image.open(io.BytesIO(data)) as x:
  if x.format!="JPEG":raise ValueError("not JPEG")
  x.verify()
 with Image.open(io.BytesIO(data)) as x:
  im=ImageOps.exif_transpose(x).convert("RGB")
  if min(im.size)<240:raise ValueError("too small")
  im.thumbnail((960,960),Image.Resampling.LANCZOS)
  h=dhash(im);o=io.BytesIO();im.save(o,"JPEG",quality=88,optimize=True)
  return o.getvalue(),h,im.size
def save_json(path, obj):
 t=path.with_suffix(path.suffix+".tmp");t.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+"\n");t.replace(path)
def commit():
 subprocess.run(["git","add",str(ROOT)],check=True)
 diff=subprocess.run(["git","diff","--cached","--quiet"]).returncode
 if diff==1:
  subprocess.run(["git","commit","-m","Acquire verified public research photo batch"],check=True)
  subprocess.run(["git","push","origin","HEAD:main"],check=True)
 elif diff!=0:raise RuntimeError("git diff failed")
def main():
 p=argparse.ArgumentParser();p.add_argument("--target",type=int,default=2000);p.add_argument("--push",action="store_true");p.add_argument("--max-minutes",type=int,default=48);a=p.parse_args()
 if not 1<=a.target<=2000 or not 1<=a.max_minutes<=50:raise ValueError("bounded run")
 ROOT.mkdir(parents=True,exist_ok=True);(ROOT/"photos").mkdir(exist_ok=True)
 initial=[]
 for f in sorted(ROOT.glob("batch-*.json")):initial+=json.loads(f.read_text())["items"]
 mf=ROOT/"bulk-manifest.json";bulk=json.loads(mf.read_text()) if mf.exists() else []
 prior=initial+bulk
 # Verify every counted file; counts concern this directory, not historic external references.
 for r in prior:
  fp=Path(r["destination"]);b=fp.read_bytes()
  if len(b)!=r["bytes"] or hashlib.sha256(b).hexdigest()!=r["sha256"]:raise ValueError("existing bytes mismatch "+str(fp))
  with Image.open(io.BytesIO(b)) as x:x.verify()
 hashes={r["sha256"] for r in prior}
 if len(hashes)!=len(prior):raise ValueError("duplicate stored exact hashes")
 titles={urllib.parse.unquote(r.get("source_page",r.get("page",""))).replace("_"," ").lower() for r in prior}
 sourcehash={r.get("source_sha1") for r in prior}
 # Do not count exact or near-duplicate derivative pictures from already stored files.
 dh=[]
 for r in prior:
  with Image.open(r["destination"]) as im:dh.append(dhash(ImageOps.exif_transpose(im)))
 start=time.monotonic();groups={k:sum(r.get("group")==k for r in bulk) for k in GROUPS}
 errors=0;seen=set();added=0;stopped=False
 def flush():
  save_json(mf,bulk)
  save_json(ROOT/"BULK_PROGRESS.json",{"target":a.target,"verified_materialized":len(hashes),"new_bulk":len(bulk),"bytes":sum(r["bytes"] for r in initial+bulk),"groups":groups,"errors":errors,"complete":len(hashes)>=a.target,"limits":"metadata license screening and decode, not final human rights/privacy/family review; no model test or scientific independence claim"})
  if a.push:commit()
 # Interleave groups, balancing 250 each until exhausted, then continue eligible groups.
 streams=[(g,pages(q)) for g,qs in GROUPS.items() for q in qs]
 while streams and len(hashes)<a.target:
  if time.monotonic()-start>a.max_minutes*60:break
  active=[]
  for group,it in streams:
   if len(hashes)>=a.target or time.monotonic()-start>a.max_minutes*60:stopped=True;break
   try:page=next(it)
   except StopIteration:continue
   except Exception as e:
    errors+=1;print("search error",group,type(e).__name__,flush=True);continue
   active.append((group,it))
   pid=page.get("pageid")
   if pid in seen:continue
   seen.add(pid)
   result=admissible(page)
   if not result:continue
   ii,r=result;title=urllib.parse.unquote(r["source_page"]).replace("_"," ").lower()
   if title in titles or r["source_sha1"] in sourcehash:continue
   try:
    original=fetch(r["download_url"],4_000_000);b,h,size=normalize(original)
    digest=hashlib.sha256(b).hexdigest()
    if digest in hashes or any((h^j).bit_count()<=3 for j in dh):continue
    path=ROOT/"photos"/(digest+".jpg");path.write_bytes(b)
    r.update(group=group,sha256=digest,bytes=len(b),destination=str(path),width=size[0],height=size[1],download_sha256=hashlib.sha256(original).hexdigest(),dhash=f"{h:016x}",transformation="source thumbnail, EXIF orientation applied, max 960px, JPEG q88, metadata stripped",review="source metadata screened; visual privacy, rights and family review pending")
    bulk.append(r);hashes.add(digest);dh.append(h);titles.add(title);sourcehash.add(r["source_sha1"]);groups[group]+=1;added+=1
    if added%50==0:flush();print("verified",len(hashes),flush=True)
   except Exception as e:
    errors+=1;print("image error",type(e).__name__,flush=True)
  streams=active
  if stopped:break
 flush()
 print("verified photos",len(hashes),"new",added,"errors",errors,flush=True)
 if len(hashes)<a.target:raise SystemExit(2)
if __name__=="__main__":main()
