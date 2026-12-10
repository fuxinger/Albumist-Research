#!/usr/bin/env python3
"""Read-only public media audit. Preserves duplicates and quarantine; no model inference."""
import hashlib,io,json,time,zipfile,shutil,os,uuid
from pathlib import Path
from collections import Counter,defaultdict
from PIL import Image,ImageFile,ImageOps
ImageFile.LOAD_TRUNCATED_IMAGES=False
ROOT=Path.cwd().resolve()
OUT=ROOT/"master10k_audit";OUT.mkdir(exist_ok=True)
DIRS=["openimages33","openimages33_shard_1500_4000","openimages33_shard_4000_6500","openimages33_shard_6500_9000","openimages33_parallel_tail"]
def sha(b):return hashlib.sha256(b).hexdigest()
def safe(p):
    p=(ROOT/p).resolve()
    if not p.is_relative_to(ROOT):raise ValueError("outside project")
    return p
def atomic(p,obj):
    tmp=p.with_name(p.name+"."+uuid.uuid4().hex+".tmp")
    tmp.write_text(json.dumps(obj,ensure_ascii=False,indent=2));os.replace(tmp,p)
def main():
    t0=time.monotonic();zips={};cache={}
    cachefile=OUT/"verified.jsonl"
    if cachefile.exists():
        for line in cachefile.read_text().splitlines():
            x=json.loads(line);cache[x["key"]]=x
    rows=[];pins={};errors=[]
    f=ROOT/"full_corpus32/manifest.json";raw=f.read_bytes();pins[str(f.relative_to(ROOT))]=sha(raw)
    for x in json.loads(raw)["rows"]:
        rows.append(dict(x,kind="catalog" if x["source"]=="abo-catalog" else "natural_photo"))
    for d in DIRS:
        f=ROOT/d/"rows.jsonl";raw=f.read_bytes()
        # A concurrent writer may have an incomplete last line; snapshot only complete records.
        if raw and not raw.endswith(b"\n"):raw=raw[:raw.rfind(b"\n")+1]
        pins[str(f.relative_to(ROOT))]=sha(raw)
        for line in raw.splitlines():
            x=json.loads(line);rows.append(dict(x,kind="natural_photo"))
    ids=set();hashes=defaultdict(list);groups=defaultdict(set);kinds=Counter();verified=[];pending=0
    try:
        with cachefile.open("a",encoding="utf-8") as journal:
            for x in rows:
                key=sha(json.dumps({k:x.get(k) for k in ("source","id","path","zip_path","member","sha256","bytes","archive")},sort_keys=True).encode())
                if time.monotonic()-t0>650 and key not in cache:
                    pending+=1;continue
                try:
                    if key not in cache:
                        if "zip_path" in x:
                            p=safe(x["zip_path"])
                            if p not in zips:
                                local=Path("/tmp")/("master10k-"+x["archive"]+".zip")
                                if not local.exists():shutil.copyfile(p,local)
                                with local.open("rb") as h:
                                    if hashlib.file_digest(h,"sha256").hexdigest()!=x["archive"]:raise ValueError("archive SHA mismatch")
                                zips[p]=zipfile.ZipFile(local)
                            b=zips[p].read(x["member"])
                        else:b=safe(x["path"]).read_bytes()
                        if len(b)!=x["bytes"] or sha(b)!=x["sha256"]:raise ValueError("size/hash mismatch")
                        with Image.open(io.BytesIO(b)) as im:im.verify()
                        with Image.open(io.BytesIO(b)) as im:
                            im.load()
                            # dHash is a candidate index, not duplicate truth.
                            a=list(ImageOps.exif_transpose(im).convert("L").resize((9,8),Image.Resampling.LANCZOS).getdata())
                            dh=sum((a[y*9+j]>a[y*9+j+1])<<(y*8+j) for y in range(8) for j in range(8))
                            w,h=im.size
                        if x.get("width",w)!=w or x.get("height",h)!=h:raise ValueError("dimension mismatch")
                        rec={"key":key,"sha256":x["sha256"],"dhash":f"{dh:016x}","bytes":len(b)}
                        journal.write(json.dumps(rec)+"\n");journal.flush();cache[key]=rec
                    rec=cache[key];identity=x["source"]+":"+x["id"]
                    if identity in ids:errors.append({"id":identity,"reason":"duplicate source ID"})
                    ids.add(identity)
                    v={"source":x["source"],"id":x["id"],"sha256":x["sha256"],"kind":x["kind"],"group":x.get("group"),"split":x.get("split"),"dhash":rec["dhash"],"path":x.get("path"),"zip_path":x.get("zip_path"),"member":x.get("member")}
                    hashes[x["sha256"]].append(v);groups[x.get("group")].add(x.get("split"));kinds[x["kind"]]+=1;verified.append(v)
                except Exception as e:errors.append({"id":x.get("id"),"reason":str(e)})
    finally:
        for z in zips.values():z.close()
    # Entire exact duplicate families retained as additional test fixtures.
    duplicates=[v for v in hashes.values() if len(v)>1]
    natural_unique=sum(any(x["kind"]=="natural_photo" for x in v) for v in hashes.values())
    result={"scope":"Snapshot audit, not frozen or rights-cleared final corpus. Cache verifies earlier reads; final independent readback remains required.","pins":pins,"rows":len(rows),"verified":len(verified),"pending":pending,"errors":errors,"counts":dict(kinds),"unique_natural_exact":natural_unique,"exact_duplicate_families":len(duplicates),"group_split_conflicts":sum(len(v)>1 for v in groups.values()),"missing_group":sum(x["group"] is None for x in verified),"seconds":round(time.monotonic()-t0,1),"rights_review_complete":False,"near_duplicate_review_complete":False,"model_tests_authorized":False}
    atomic(OUT/"exact_duplicate_families.json",duplicates)
    atomic(OUT/"verified_snapshot.json",verified)
    atomic(OUT/"summary.json",result);print(json.dumps({k:v for k,v in result.items() if k not in ("pins","errors")}),flush=True)
if __name__=="__main__":main()
