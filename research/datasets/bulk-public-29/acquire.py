"""Independent public image-quality and cross-view object collections; acquisition only."""
import csv, collections, hashlib, io, json, os, re, time, urllib.request, zipfile
from pathlib import Path
from PIL import Image,ImageFile
ImageFile.LOAD_TRUNCATED_IMAGES=False
ROOT=Path("bulk_public29"); ROOT.mkdir(exist_ok=True)
PIN="8969aa7af09b3e400395669ae35d3936fb446a90"
URL="https://codeload.github.com/gudoshnikovn/libphash-site-corpus/zip/"+PIN
KONIQ="https://datasets.vqa.mmsp-kn.de/archives/"
rows=[];archives=[];fail=[];seen=set()
for p in [Path("landmark27/manifest.json"),Path("bulk_public28/manifest.json")]:
    if p.exists():
        try:seen.update(x["sha256"] for x in json.loads(p.read_text())["rows"])
        except Exception as e:raise RuntimeError("Cannot verify prior manifest "+str(p)) from e
def digest(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def fetch(url,name,maxbytes,maxtime):
    p=ROOT/name
    if p.exists():
        assert p.stat().st_size<=maxbytes;return p
    tmp=p.with_suffix(p.suffix+".partial");n=0;t=time.monotonic()
    with urllib.request.urlopen(url,timeout=40) as f,tmp.open("wb") as w:
        while b:=f.read(1024*1024):
            n+=len(b)
            if n>maxbytes or time.monotonic()-t>maxtime:raise ValueError("download bound "+name)
            w.write(b)
    tmp.replace(p);return p
def record(b,source,group,metadata,archive,member,expected=None):
    if len(b)>25*1024**2:raise ValueError("image size cap")
    h=hashlib.sha256(b).hexdigest()
    if expected and h!=expected:raise ValueError("source sha mismatch")
    if h in seen:return
    with Image.open(io.BytesIO(b)) as im:
        if im.format not in ("JPEG","PNG","WEBP"):raise ValueError("nonimage format")
        fmt=im.format;im.verify()
    with Image.open(io.BytesIO(b)) as im:im.load();w,ht=im.size
    assert min(w,ht)>=32
    splitnum=int(hashlib.sha256(("bulk29:"+group).encode()).hexdigest()[:8],16)%100
    rows.append({"source":source,"group":group,"split":"dev" if splitnum<50 else "validation" if splitnum<70 else "holdout","archive":archive,"member":member,"sha256":h,"bytes":len(b),"width":w,"height":ht,"format":fmt,"metadata":metadata})
    seen.add(h)
def save():
    obj={"protocol":"bulk-public-29","rows":rows,"archives":archives,"failures":fail,"count":len(rows)}
    tmp=ROOT/"manifest.tmp";tmp.write_text(json.dumps(obj,indent=2));tmp.replace(ROOT/"manifest.json")
    stats={"count":len(rows),"sources":dict(collections.Counter(x["source"] for x in rows)),"groups":len({x["group"] for x in rows}),"splits":dict(collections.Counter(x["split"] for x in rows)),"bytes":sum(x["bytes"] for x in rows),"failures":fail[:30],"failure_count":len(fail)}
    tmp=ROOT/"summary.tmp";tmp.write_text(json.dumps(stats,indent=2));tmp.replace(ROOT/"summary.json");print(json.dumps(stats),flush=True)
try:
    p=fetch(URL,"libphash.zip",900*1024**2,360);ah=digest(p)
    archives.append({"source":"libphash","url":URL,"commit":PIN,"sha256":ah,"bytes":p.stat().st_size})
    with zipfile.ZipFile(p) as z:
        names=z.namelist();base=next(n[:-len("corpus_photos.tsv")] for n in names if n.endswith("/corpus_photos.tsv"))
        for table,folder,source in [("corpus_photos.tsv","photos","commons-quality"),("corpus_products.tsv","products","abo-catalog")]:
            raw=z.read(base+table).decode("utf-8")
            # source TSV exact rows and license/credit retained; source files named by digest
            records=list(csv.DictReader((line for line in raw.splitlines() if not line.startswith("#")),delimiter="\t"))
            assert len(records)==(200 if folder=="photos" else 475)
            byhash={}
            for n in names:
                if n.startswith(base+folder+"/"):
                    stem=Path(n).stem
                    if re.fullmatch("[0-9a-f]{64}",stem):byhash[stem]=n
            for x in records:
                try:
                    if folder=="photos":assert x["license"] in ("CC0","Public domain","PD","CC0 1.0") or x["license"].lower().startswith("public domain")
                    else:assert x["license"]=="CC BY 4.0"
                    member=byhash[x["sha256"]];assert z.getinfo(member).file_size<=25*1024**2
                    # author groups isolate same photographer; product groups isolate model/color families.
                    group="commons-author:"+x["author"] if folder=="photos" else "abo:"+x["group"]
                    record(z.read(member),source,group,x,ah,member,x["sha256"])
                except Exception as e:fail.append({"source":source,"file":x.get("file"),"error":str(e)[:150]})
            save()
except Exception as e:fail.append({"source":"libphash","error":str(e)[:200]});save()
try:
    s=fetch(KONIQ+"koniq10k_scores_and_distributions.zip","koniq-scores.zip",5*1024**2,120)
    sd=digest(s);scores={}
    with zipfile.ZipFile(s) as z:
        for name in z.namelist():
            if not name.lower().endswith(".csv"):continue
            raw=z.read(name).decode("utf-8-sig")
            dialect=csv.Sniffer().sniff(raw[:4096],delimiters=",;\t")
            recs=list(csv.DictReader(io.StringIO(raw),dialect=dialect))
            if recs and "image_name" in recs[0] and "MOS" in recs[0]:
                scores={Path(x["image_name"]).stem:x for x in recs};break
    assert len(scores)==10073,("unexpected score count",len(scores))
    archives.append({"source":"koniq-scores","url":KONIQ+"koniq10k_scores_and_distributions.zip","sha256":sd,"bytes":s.stat().st_size})
    p=fetch(KONIQ+"koniq10k_512x384.zip","koniq-512x384.zip",1024**3,480);ah=digest(p)
    archives.append({"source":"koniq-images","url":KONIQ+"koniq10k_512x384.zip","sha256":ah,"bytes":p.stat().st_size,"rights":"research acquisition only; image-specific YFCC100M licenses must be checked before use/redistribution"})
    with zipfile.ZipFile(p) as z:
        names=sorted([n for n in z.namelist() if Path(n).stem in scores and n.lower().endswith((".jpg",".jpeg",".png"))])
        assert len(names)==10073,("unexpected image count",len(names))
        for i,name in enumerate(names):
            try:
                assert z.getinfo(name).file_size<=25*1024**2
                x=scores[Path(name).stem];mos=float(x["MOS"]);assert 1<=mos<=5
                record(z.read(name),"koniq-quality","koniq:"+Path(name).stem,{"score":x,"license_status":"QUARANTINE individual rights and photographer grouping pending","rendition":"512x384"},ah,name)
            except Exception as e:fail.append({"source":"koniq","file":name,"error":str(e)[:150]})
            if (i+1)%1000==0:save()
    save()
except Exception as e:fail.append({"source":"koniq","error":str(e)[:200]});save()
assert rows
print("FINAL",json.dumps({"rows":len(rows),"manifest_sha256":digest(ROOT/"manifest.json")}),flush=True)
