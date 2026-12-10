"""Bulk public corpus acquisition, no model decisions and no private data."""
import csv,collections,hashlib,io,json,re,tarfile,urllib.request,zipfile,os,time
from pathlib import Path
from PIL import Image,ImageFile
ImageFile.LOAD_TRUNCATED_IMAGES=False
ROOT=Path("bulk_public28");ROOT.mkdir(exist_ok=True)
PHOTOS=ROOT/"photos";PHOTOS.mkdir(exist_ok=True)
BASE="https://s3.amazonaws.com/google-landmark/"
old=json.loads(Path("landmark27/manifest.json").read_text())
pilot_labels={x["label"] for x in old["rows"]};seen={x["sha256"] for x in old["rows"]}
rows=[];archives=[];failures=[];used_groups=set()
def digest(p,alg="sha256"):
    with p.open("rb") as f:return hashlib.file_digest(f,alg).hexdigest()
def save():
    obj={"protocol":"bulk-public-28","photos":len(rows),"bytes":sum(x["bytes"] for x in rows),"archives":archives,"failures":failures,"rows":rows}
    tmp=ROOT/"manifest.tmp";tmp.write_text(json.dumps(obj,indent=2));tmp.replace(ROOT/"manifest.json")
    stats={"photos":len(rows),"sources":dict(collections.Counter(x["source"] for x in rows)),"groups":len({x["group"] for x in rows}),"splits":dict(collections.Counter(x["split"] for x in rows)),"bytes":obj["bytes"],"failures":failures}
    tmp=ROOT/"summary.tmp";tmp.write_text(json.dumps(stats,indent=2));tmp.replace(ROOT/"summary.json");print(json.dumps(stats),flush=True)
def fetch(url,p,cap):
    if p.exists():
        assert p.stat().st_size<=cap
        return p
    tmp=p.with_suffix(p.suffix+".partial");n=0;t=time.monotonic()
    with urllib.request.urlopen(url,timeout=35) as f,tmp.open("wb") as w:
        while b:=f.read(1024*1024):
            n+=len(b)
            if n>cap or time.monotonic()-t>360:raise ValueError("download bound")
            w.write(b)
    tmp.replace(p);return p
def order(s):return hashlib.sha256(("albumist-bulk28:"+str(s)).encode()).hexdigest()
def split(g):
    v=int(order(g)[:8],16)%100
    return "dev" if v<50 else "validation" if v<70 else "holdout"
def record(b,source,ident,group,archive,member,license):
    h=hashlib.sha256(b).hexdigest()
    if h in seen:return False
    if len(b)>25*1024**2:raise ValueError("image size cap")
    with Image.open(io.BytesIO(b)) as im:
        if im.format not in ("JPEG","PNG"):raise ValueError("unexpected format")
        fmt=im.format;im.verify()
    with Image.open(io.BytesIO(b)) as im:
        im.load();w,ht=im.size
        if w<64 or ht<64:raise ValueError("small image")
    ext=".jpg" if fmt=="JPEG" else ".png"
    path=PHOTOS/(source+"_"+h+ext);path.write_bytes(b)
    assert digest(path)==h
    rows.append({"source":source,"id":ident,"group":group,"split":split(group),"archive":archive,"member":member,"license_scope":license,"sha256":h,"bytes":len(b),"width":w,"height":ht,"path":str(path)})
    seen.add(h);return True
# Entire shard checksummed before any selected pixels. Group balanced, not chosen by model scores.
with Path("landmark27/labels.csv").open() as f:
    mapping={x["id"]:x["landmark_id"] for x in csv.DictReader(f)}
for shard in ["000","001","002"]:
    try:
        tar=Path("landmark27/images_000.tar") if shard=="000" else ROOT/("images_"+shard+".tar")
        md=fetch(BASE+"md5sum/index/md5.images_"+shard+".txt",ROOT/("md5_"+shard+".txt"),10000)
        expected=re.search(r"\b[0-9a-fA-F]{32}\b",md.read_text()).group().lower()
        fetch(BASE+"index/images_"+shard+".tar",tar,1200*1024**2)
        assert digest(tar,"md5")==expected,"official MD5 mismatch"
        ah=digest(tar);archives.append({"source":"gldv2","shard":shard,"url":BASE+"index/images_"+shard+".tar","md5":expected,"sha256":ah,"bytes":tar.stat().st_size})
        groups=collections.defaultdict(list)
        with tarfile.open(tar,"r:") as t:
            for m in t:
                ident=Path(m.name).stem
                if m.isfile() and re.fullmatch("[0-9a-f]{16}",ident) and m.name.lower().endswith(".jpg") and ident in mapping:
                    g=mapping[ident]
                    if g not in pilot_labels and g not in used_groups:groups[g].append((ident,m.name))
        # Up to 150 groups per shard, up to 10 originals per group.
        chosen=sorted((g for g,v in groups.items() if len(v)>=4),key=order)[:150]
        with tarfile.open(tar,"r:") as t:
            for g in chosen:
                n=0
                for ident,name in sorted(groups[g],key=lambda x:order(x[0]))[:10]:
                    try:
                        m=t.getmember(name);assert m.size<=25*1024**2
                        n+=record(t.extractfile(m).read(),"gldv2",ident,"gld:"+g,ah,name,"publisher index CC0/Public Domain; individual provenance before Git redistribution")
                    except Exception as e:failures.append({"source":"gldv2","id":ident,"error":str(e)[:160]})
                if n:used_groups.add(g)
        save()
    except Exception as e:
        failures.append({"source":"gldv2","shard":shard,"error":str(e)[:240]});save()
# Official OSF files API; exact named license-free subset only.
try:
    def getjson(url):
        with urllib.request.urlopen(url,timeout=35) as f:return json.loads(f.read(8*1024**2))
    todo=["https://api.osf.io/v2/nodes/jum2f/files/osfstorage/"];visited=set();entry=None
    while todo and len(visited)<100 and not entry:
        url=todo.pop(0)
        if url in visited:continue
        visited.add(url);j=getjson(url)
        for x in j.get("data",[]):
            a=x.get("attributes",{})
            if a.get("name")=="images_THINGSplus-CC0.zip" and a.get("kind")=="file":entry=x;break
            if a.get("kind")=="folder":
                u=x.get("relationships",{}).get("files",{}).get("links",{}).get("related",{}).get("href")
                if u:todo.append(u)
        nxt=j.get("links",{}).get("next")
        if isinstance(nxt,str):todo.append(nxt)
    assert entry,"official exact CC0 archive not found"
    url=entry["links"]["download"];a=entry["attributes"];p=fetch(url,ROOT/"images_THINGSplus-CC0.zip",1400*1024**2)
    if a.get("size"):assert p.stat().st_size==a["size"]
    ah=digest(p);remote=a.get("extra",{}).get("hashes",{})
    if remote.get("sha256"):assert ah==remote["sha256"]
    archives.append({"source":"thingsplus","url":url,"sha256":ah,"bytes":p.stat().st_size,"upstream_hashes":remote,"osf_id":entry["id"]})
    with zipfile.ZipFile(p) as z:
        names=sorted([x for x in z.namelist() if x.lower().endswith((".jpg",".jpeg",".png")) and not any(y.startswith((".","__MACOSX")) for y in Path(x).parts)],key=order)
        assert len(names)<=2000,("unexpected archive content",len(names))
        for name in names:
            try:
                assert z.getinfo(name).file_size<=25*1024**2
                ident=Path(name).stem
                record(z.read(name),"thingsplus",ident,"things:"+ident,ah,name,"publisher THINGSplus license-free CC0/Public Domain subset; individual provenance before Git redistribution")
            except Exception as e:failures.append({"source":"thingsplus","id":name,"error":str(e)[:160]})
    save()
except Exception as e:
    failures.append({"source":"thingsplus","error":str(e)[:240]});save()
assert rows,"no photos acquired"
print("FINAL",json.dumps({"rows":len(rows),"manifest_sha256":digest(ROOT/"manifest.json")}),flush=True)
