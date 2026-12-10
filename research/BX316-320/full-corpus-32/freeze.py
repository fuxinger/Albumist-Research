"""Frozen full acquired corpus. Rights-quarantined docs excluded from semantic benchmarking until cleared; include only public catalog/Commons/landmark fixtures."""
import hashlib,json,collections,zipfile,io,time,os
from pathlib import Path
from PIL import Image,ImageFile
ImageFile.LOAD_TRUNCATED_IMAGES=False
R=Path("full_corpus32");R.mkdir(exist_ok=True)
def digest(b):return hashlib.sha256(b).hexdigest()
def load(p):return json.loads(Path(p).read_text())
rows=[];seen=set();dups=[];fail=[]
for source in ["landmark27","bulk_public28","bulk_public29"]:
    p=Path(source)/"manifest.json";m=load(p)
    for x in m["rows"]:
        h=x["sha256"]
        if h in seen:
            dups.append({"source":source,"sha256":h});continue
        row=dict(x);row["manifest_source"]=source
        if source=="landmark27":row.update(source="gldv2",group="gld:"+str(x["label"]),split="dev",role="inspected_pilot")
        elif source=="bulk_public28":
            assert x["source"]=="gldv2"
            row["role"]="new_landmark"
        elif source=="bulk_public29":
            assert x["source"] in ("commons-quality","abo-catalog")
            row["role"]="cross_domain"
            row["zip_path"]="bulk_public29/libphash.zip"
        rows.append(row);seen.add(h)
assert len(rows)+len(dups)==1849,(len(rows),len(dups))
# Store only frozen manifest; no media copying; read directly from disk or pinned archive.
m={"scope":"all acquired 1849 natural/catalog photos before exact cross-dedup; separate 210 document images quarantined, 60 PDF excluded; historical Git-only photographs not accessible in this execution environment","rows":rows,"duplicates":dups,"source_sha256":{p:digest((Path(p)/"manifest.json").read_bytes()) for p in ["landmark27","bulk_public28","bulk_public29"]}}
(R/"manifest.json").write_text(json.dumps(m,indent=2))
s={"rows":len(rows),"duplicates":len(dups),"sources":dict(collections.Counter(x["source"] for x in rows)),"splits":dict(collections.Counter(x["split"] for x in rows)),"groups":len({x["group"] for x in rows}),"sha256":digest((R/"manifest.json").read_bytes())}
(R/"manifest-summary.json").write_text(json.dumps(s,indent=2))
print(json.dumps(s),flush=True)
