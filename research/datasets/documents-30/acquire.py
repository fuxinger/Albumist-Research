"""Public benchmark document acquisition, no user documents; no content in chat."""
import base64,collections,concurrent.futures as cf,hashlib,io,json,re,tarfile,time,urllib.request,urllib.parse
from pathlib import Path
from PIL import Image,ImageFile
ImageFile.LOAD_TRUNCATED_IMAGES=False
ROOT=Path("documents30");ROOT.mkdir(exist_ok=True)
DATA=ROOT/"media";DATA.mkdir(exist_ok=True)
rows=[];fail=[];sources=[];seen=set()
def digest(b):return hashlib.sha256(b).hexdigest()
def get(url,cap,timeout=35):
    req=urllib.request.Request(url,headers={"User-Agent":"Albumist-public-research/1.0"})
    with urllib.request.urlopen(req,timeout=timeout) as f:
        b=f.read(cap+1)
        if len(b)>cap:raise ValueError("size bound")
    return b
def js(url,cap=16*1024**2):return json.loads(get(url,cap))
def save():
    obj={"protocol":"documents30","sources":sources,"rows":rows,"failures":fail}
    p=ROOT/"manifest.tmp";p.write_text(json.dumps(obj,indent=2));p.replace(ROOT/"manifest.json")
    s={"images":len(rows),"pdf_files":sum("pdf_sha256" in x for x in rows),"by_source":dict(collections.Counter(x["source"] for x in rows)),"groups":len({x["group"] for x in rows}),"bytes":sum(x["bytes"]+x.get("pdf_bytes",0) for x in rows),"failure_count":len(fail),"failures":fail[-12:]}
    p=ROOT/"summary.tmp";p.write_text(json.dumps(s,indent=2));p.replace(ROOT/"summary.json");print(json.dumps(s),flush=True)
def record(b,source,ident,group,meta,pdf=None):
    h=digest(b)
    if h in seen:return
    with Image.open(io.BytesIO(b)) as im:
        fmt=im.format;im.verify()
    with Image.open(io.BytesIO(b)) as im:im.load();w,ht=im.size
    assert fmt in ("PNG","JPEG","WEBP","TIFF","BMP") and min(w,ht)>=32
    ext={"PNG":"png","JPEG":"jpg","WEBP":"webp","TIFF":"tif","BMP":"bmp"}[fmt]
    p=DATA/(source+"_"+h+"."+ext);p.write_bytes(b);assert digest(p.read_bytes())==h
    row={"source":source,"id":str(ident),"group":group,"sha256":h,"bytes":len(b),"width":w,"height":ht,"path":str(p),"metadata":meta,"status":"quarantine pending content/privacy/rights and grouped split review"}
    if pdf is not None:
        assert pdf.startswith(b"%PDF-") and len(pdf)<=20*1024**2
        ph=digest(pdf);q=DATA/(source+"_"+ph+".pdf");q.write_bytes(pdf);assert digest(q.read_bytes())==ph
        row.update(pdf_sha256=ph,pdf_bytes=len(pdf),pdf_path=str(q))
    rows.append(row);seen.add(h)
def smartdoc():
    url="https://zenodo.org/records/1230218/files/sampleDataset.tar.gz?download=1"
    b=get(url,30*1024**2,45)
    assert hashlib.md5(b).hexdigest()=="1ee5b7c290d707bd51c59f0b1c1a36f5"
    p=ROOT/"smartdoc_sample.tar.gz";p.write_bytes(b)
    sources.append({"source":"smartdoc-sample","url":url,"sha256":digest(b),"license":"CC BY 4.0","credit":"Burie et al., ICDAR2015 SmartDoc competition, DOI 10.1109/ICDAR.2015.7333943"})
    with tarfile.open(fileobj=io.BytesIO(b),mode="r:gz") as t:
        members=[m for m in t if m.isfile()]
        # No extraction of untrusted archive paths. If video only, retain raw file archive and record separately.
        video=[{"member":m.name,"bytes":m.size} for m in members if m.name.lower().endswith((".mp4",".avi",".mov"))]
        sources[-1]["video_members"]=video
        for m in sorted(members,key=lambda x:x.name):
            if m.name.lower().endswith((".jpg",".jpeg",".png",".tif",".tiff",".bmp")) and m.size<=20*1024**2:
                try:record(t.extractfile(m).read(),"smartdoc",m.name,"smartdoc:"+str(Path(m.name).parent),{"archive_sha256":digest(b),"member":m.name,"license":"CC BY 4.0"})
                except Exception as e:fail.append({"source":"smartdoc","error":str(e)[:150]})
    save()
# Public viewer downloads, revision observed before and after; dataset server renditions, not claimed original bytes.
def hf(source,repo,config,split,offsets,length,license,synthetic=False):
    base="https://datasets-server.huggingface.co/"
    info=js("https://huggingface.co/api/datasets/"+repo)
    assert info.get("gated") in (False,None) and not info.get("private")
    rev=info["sha"]
    available=js(base+"splits?"+urllib.parse.urlencode({"dataset":repo}))["splits"]
    options=[x for x in available if x["split"]==split]
    assert options,"split absent"
    if not any(x["config"]==config for x in options):
        assert len(options)==1,"config ambiguous"
        config=options[0]["config"]
    sources.append({"source":source,"repo":repo,"observed_revision":rev,"license":license,"config":config,"split":split,"synthetic":synthetic,"acquisition":"dataset viewer rows API; revision not enforced by rows endpoint"})
    for offset in offsets:
        try:
            url=base+"rows?"+urllib.parse.urlencode(dict(dataset=repo,config=config,split=split,offset=offset,length=length))
            z=js(url,40*1024**2)
            records=z["rows"]
            assert len(records)>0
            def one(item):
                i=item["row_idx"];x=item["row"]
                image=x.get("image") or x.get("screenshot")
                if isinstance(image,list):image=image[0]
                assert isinstance(image,dict) and image.get("src")
                u=image["src"]
                assert urllib.parse.urlparse(u).hostname=="datasets-server.huggingface.co"
                b=get(u,20*1024**2)
                m=x.get("metadata") or {}
                if not isinstance(m,dict):m={}
                group=(m.get("collection","")+":"+m.get("original_filename","")) if source=="doclaynet" else source+":"+str(i)
                # Retain exact annotations locally for future scoring only, not in Git or chat.
                ann={k:v for k,v in x.items() if k not in ("image","screenshot","pdf")}
                pdf=None
                if source=="doclaynet":
                    p=x.get("pdf")
                    if isinstance(p,list) and all(isinstance(a,int) and 0<=a<=255 for a in p):pdf=bytes(p)
                    elif isinstance(p,str):
                        try:pdf=base64.b64decode(p,validate=True)
                        except Exception:pdf=None
                    if pdf is not None and not pdf.startswith(b"%PDF-"):pdf=None
                return i,b,group,ann,pdf
            with cf.ThreadPoolExecutor(max_workers=4) as pool:
                tasks={pool.submit(one,item):item["row_idx"] for item in records}
                for fut in cf.as_completed(tasks):
                    try:
                        i,b,g,ann,pdf=fut.result()
                        ap=ROOT/(source+"_"+str(i)+"_annotation.json")
                        ap.write_text(json.dumps(ann,ensure_ascii=False))
                        record(b,source,i,g,{"license":license,"annotation_sha256":digest(ap.read_bytes()),"annotation_path":str(ap),"synthetic":synthetic,"split":split,"observed_revision":rev},pdf)
                    except Exception as e:fail.append({"source":source,"row":tasks[fut],"error":str(e).split("?")[0][:160]})
            save()
        except Exception as e:fail.append({"source":source,"offset":offset,"error":str(e).split("?")[0][:160]});save()
    assert js("https://huggingface.co/api/datasets/"+repo)["sha"]==rev,"source changed during run"
# Fixed offsets before any pixels, no model-dependent choice. Distinct layouts/receipt sources.
for source,fn in [
    ("smartdoc",smartdoc),
    ("cord",lambda:hf("cord","naver-clova-ix/cord-v2","default","test",[0,20,40,60,80],20,"CC BY 4.0")),
    ("doclaynet",lambda:hf("doclaynet","docling-project/DocLayNet-v1.2","default","test",[0,800,1600,2400,3200,4000],10,"CDLA-Permissive-1.0; underlying rights review")),
    ("websight",lambda:hf("websight","HuggingFaceM4/WebSight","v0.1","train",[0,1000,2000,3000,4000],10,"CC BY 4.0; source content rights review",True))
]:
    try:fn()
    except Exception as e:fail.append({"source":source,"error":str(e).split("?")[0][:160]});save()
save()
assert rows or any(s.get("video_members") for s in sources),"no usable document assets"
