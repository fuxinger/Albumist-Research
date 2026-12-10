import csv, hashlib, io, json, os, re, tarfile, urllib.request, collections
from pathlib import Path
from PIL import Image, ImageFile
ROOT=Path("landmark27"); ROOT.mkdir(exist_ok=True)
BASE="https://s3.amazonaws.com/google-landmark/"
def fetch(rel, dest, cap):
    p=ROOT/dest
    if not p.exists():
        tmp=p.with_suffix(p.suffix+".partial")
        with urllib.request.urlopen(BASE+rel,timeout=40) as f, tmp.open("wb") as w:
            n=0
            while b:=f.read(1024*1024):
                n+=len(b)
                if n>cap: raise ValueError("size cap "+rel)
                w.write(b)
        tmp.replace(p)
    if p.stat().st_size>cap: raise ValueError("size cap")
    return p
def digest(p,alg="sha256"):
    with p.open("rb") as f:return hashlib.file_digest(f,alg).hexdigest()
md=fetch("md5sum/index/md5.images_000.txt","md5.txt",10000)
expected=re.search(r"\b[0-9a-fA-F]{32}\b",md.read_text()).group().lower()
meta=fetch("metadata/index_image_to_landmark.csv","labels.csv",100*1024*1024)
archive=fetch("index/images_000.tar","images_000.tar",1200*1024*1024)
assert digest(archive,"md5")==expected,"official archive checksum mismatch"
mapping={}
with meta.open() as f:
    for row in csv.DictReader(f):mapping[row["id"]]=row["landmark_id"]
def order(s):return hashlib.sha256(("albumist27:"+str(s)).encode()).hexdigest()
groups=collections.defaultdict(list)
with tarfile.open(archive,"r:") as t:
    for m in t:
        stem=Path(m.name).stem
        if m.isfile() and re.fullmatch("[0-9a-f]{16}",stem) and m.name.lower().endswith(".jpg") and stem in mapping:
            groups[mapping[stem]].append((stem,m.name))
labels=sorted([k for k,v in groups.items() if len(v)>=4],key=order)[:24]
assert len(labels)>=12,("too few groups",len(labels))
rows=[];seen=set();(ROOT/"photos").mkdir(exist_ok=True)
ImageFile.LOAD_TRUNCATED_IMAGES=False
with tarfile.open(archive,"r:") as t:
    for i,k in enumerate(labels):
        for stem,name in sorted(groups[k],key=lambda x:order(x[0]))[:4]:
            m=t.getmember(name); assert m.size<25*1024*1024
            b=t.extractfile(m).read()
            sha=hashlib.sha256(b).hexdigest()
            assert sha not in seen;seen.add(sha)
            with Image.open(io.BytesIO(b)) as im:
                assert im.format=="JPEG";im.verify()
            with Image.open(io.BytesIO(b)) as im:
                im.load(); width,height=im.size
            path=ROOT/"photos"/(stem+".jpg");path.write_bytes(b)
            rows.append({"id":stem,"label":k,"split":"dev" if i%2==0 else "heldout","path":str(path),"sha256":sha,"bytes":len(b),"width":width,"height":height})
manifest={"source":BASE+"index/images_000.tar","license_scope":"GLDv2 index publisher CC0/PD; individual rights before Git redistribution; annotations CC BY 4.0","archive_bytes":archive.stat().st_size,"archive_md5":expected,"archive_sha256":digest(archive),"labels_sha256":digest(meta),"eligible_groups":sum(len(v)>=4 for v in groups.values()),"rows":rows}
(ROOT/"manifest.json").write_text(json.dumps(manifest,indent=2))
print(json.dumps({"photos":len(rows),"groups":len(labels),"eligible_groups":manifest["eligible_groups"],"archive_bytes":manifest["archive_bytes"],"archive_sha256":manifest["archive_sha256"],"selected_bytes":sum(x["bytes"] for x in rows)}))
