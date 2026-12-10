import csv,collections,concurrent.futures as cf,hashlib,io,json,os,re,time,urllib.request
from pathlib import Path
from PIL import Image,ImageFile
ImageFile.LOAD_TRUNCATED_IMAGES=False
SHARED=Path("openimages33")
import argparse
ap=argparse.ArgumentParser();ap.add_argument("--start",type=int,required=True);ap.add_argument("--end",type=int,required=True);ap.add_argument("--workers",type=int,default=24);args=ap.parse_args()
START,END,WORKERS=args.start,args.end,args.workers
assert 1500<=START<END<=9000 and 1<=WORKERS<=32
R=Path(f"openimages33_shard_{START}_{END}");R.mkdir(exist_ok=True)
P=R/"photos";P.mkdir(exist_ok=True)
B="https://storage.googleapis.com/openimages/"
FILES={"metadata":B+"2018_04/validation/validation-images-with-rotation.csv","labels":B+"v7/oidv7-val-annotations-human-imagelabels.csv","classes":B+"v7/oidv7-class-descriptions.csv"}
def sha(b):return hashlib.sha256(b).hexdigest()
def get(url,cap,timeout=35):
    with urllib.request.urlopen(url,timeout=timeout) as f:
        b=f.read(cap+1)
        if len(b)>cap:raise ValueError("size bound")
        return b
for name,url in FILES.items():
    p=SHARED/(name+".csv")
    if not p.exists():
        b=get(url,300*1024**2,90);tmp=p.with_suffix(".tmp");tmp.write_bytes(b);tmp.replace(p)
pins={k:sha((SHARED/(k+".csv")).read_bytes()) for k in FILES}
with (SHARED/"classes.csv").open(encoding="utf-8-sig") as f:classes={x[0]:x[1] for x in csv.reader(f) if len(x)>=2}
with (SHARED/"metadata.csv").open(encoding="utf-8-sig") as f:
    meta={x["ImageID"]:x for x in csv.DictReader(f) if re.fullmatch("[0-9a-f]{16}",x["ImageID"]) and "creativecommons.org/licenses/by/2.0" in x.get("License","") and x.get("Author") and x.get("OriginalLandingURL")}
# All human verified positives and negatives retained. Missing is unknown, not negative.
lab=collections.defaultdict(dict)
with (SHARED/"labels.csv").open() as f:
    for x in csv.DictReader(f):
        i=x["ImageID"]
        if i in meta and x["Confidence"] in ("0","1"):lab[i][x["LabelName"]]=int(x["Confidence"])
# Broad category balancing via rarest positive label, then round-robin groups, not model scores.
freq=collections.Counter(k for i,a in lab.items() for k,v in a.items() if v==1)
buckets=collections.defaultdict(list)
def key(s):return sha(("albumist-oi33:"+s).encode())
for i,a in lab.items():
    pos=[k for k,v in a.items() if v==1]
    if pos:buckets[min(pos,key=lambda k:(freq[k],k))].append(i)
for k in buckets:buckets[k].sort(key=key)
order=[]
while buckets and len(order)<12000:
    for k in sorted(list(buckets),key=key):
        if len(order)>=12000:break
        order.append(buckets[k].pop())
        if not buckets[k]:del buckets[k]
assert len(order)>=9000,("eligible",len(order))
selection={"source_urls":FILES,"source_sha256":pins,"ids":order,"eligible_images":len(lab),"classes":len(freq),"rule":"rarest positive then deterministic round-robin; author-group split; rights metadata only, individual review before Git"}
sp=SHARED/"selection.json"
assert sp.exists() and json.loads(sp.read_text())==selection,"selection drift"
order=order[START:END]
assert len(order)==END-START
# Prior exact hashes checked against actual existing manifests, never count a URL as a file.
seen=set()
for name in ["landmark27","bulk_public28","bulk_public29","documents30"]:
    p=Path(name)/"manifest.json"
    if p.exists():seen.update(x["sha256"] for x in json.loads(p.read_text())["rows"])
target=END-START
# The completed original phase tried exactly the first 1500 IDs. Verify boundaries before using independent ranges.
base_rows=[json.loads(line) for line in (SHARED/'rows.jsonl').read_text().splitlines()]
base_fail=[json.loads(line) for line in (SHARED/'failures.jsonl').read_text().splitlines()]
assert len(base_rows)==1496 and len(base_fail)==4
assert not ({x['id'] for x in base_rows+base_fail}&set(order)), 'overlap original'
assert len({x['id'] for x in base_rows+base_fail})==1500
seen.update(x['sha256'] for x in base_rows)
journal=R/"rows.jsonl";failure=R/"failures.jsonl"
rows=[];done=set();old_fail=set()
if journal.exists():
    for line in journal.read_text().splitlines():
        x=json.loads(line);assert sha(Path(x["path"]).read_bytes())==x["sha256"]
        assert x["sha256"] not in seen;seen.add(x["sha256"]);rows.append(x);done.add(x["id"])
if failure.exists():
    for line in failure.read_text().splitlines():old_fail.add(json.loads(line)["id"])
def save():
    stats={"photos":len(rows),"target":target,"workers":WORKERS,"candidate_range":[START,END],"seconds_this_phase":round(time.monotonic()-start,1),"bytes":sum(x["bytes"] for x in rows),"authors":len({x["group"] for x in rows}),"positive_classes":len({k for x in rows for k,v in x["labels"].items() if v==1}),"splits":dict(collections.Counter(x["split"] for x in rows)),"failures":len(old_fail),"selection_sha256":sha(sp.read_bytes())}
    tmp=R/"summary.tmp";tmp.write_text(json.dumps(stats,indent=2));tmp.replace(R/"summary.json");print(json.dumps(stats),flush=True)
def fetch(i):
    url="https://open-images-dataset.s3.amazonaws.com/validation/"+i+".jpg"
    b=get(url,12*1024**2,25);h=sha(b)
    with Image.open(io.BytesIO(b)) as im:
        assert im.format=="JPEG";im.verify()
    with Image.open(io.BytesIO(b)) as im:im.load();w,ht=im.size
    assert min(w,ht)>=64
    x=meta[i];g="oi-author:"+x["Author"].strip().casefold();v=int(key(g)[:8],16)%100
    return b,{"id":i,"source":"openimages-v7","sha256":h,"bytes":len(b),"width":w,"height":ht,"group":g,"split":"dev" if v<50 else "validation" if v<70 else "holdout","path":str(P/(i+".jpg")),"source_url":url,"attribution":{k:x.get(k) for k in ("Author","AuthorProfileURL","Title","OriginalURL","OriginalLandingURL","License","OriginalMD5","Rotation")},"labels":lab[i],"status":"public-source license metadata verified; individual rights and cross-source perceptual dedup pending"}
# 500 per phase checkpoint; independent job bounded, rerun safely using journal.
start=time.monotonic();save()
with cf.ThreadPoolExecutor(max_workers=WORKERS) as pool, journal.open("a",encoding="utf8") as j, failure.open("a",encoding="utf8") as f:
    pending=[i for i in order if i not in done and i not in old_fail]
    for k in range(0,len(pending),96):
        if len(rows)>=target or time.monotonic()-start>720:break
        ids=pending[k:k+96];futs=[pool.submit(fetch,i) for i in ids]
        # deterministic commit order despite concurrent IO
        for i,job in zip(ids,futs):
            if len(rows)>=target:break
            try:
                b,x=job.result()
                if x["sha256"] in seen:raise ValueError("exact duplicate")
                p=Path(x["path"]);p.write_bytes(b);assert sha(p.read_bytes())==x["sha256"]
                j.write(json.dumps(x,ensure_ascii=False)+"\n");j.flush();rows.append(x);seen.add(x["sha256"]);done.add(i)
            except Exception as e:
                f.write(json.dumps({"id":i,"error":str(e).split("?")[0][:160]})+"\n");f.flush();old_fail.add(i)
        save()
save()
assert rows,"no photos acquired"
