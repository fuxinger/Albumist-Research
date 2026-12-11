"""Read-only quarantine manifest and image-object verification, local catalog only."""
import datetime as dt, fcntl, gzip, hashlib, io, json, os, re, shutil, subprocess, sys, tarfile, tempfile, time
from pathlib import Path, PurePosixPath
R=Path.home()/".albumist-oci"
OUT=R/"public-corpus"/"master30k_crowdsource_bulk"
JOB=R/"archive-reference-v1"
NAME="extended-crowdsourced-images-0.tar.gz"
SIZE=6445457585
SHA="007fee21b120030672586b4165ad0d3b85f3fec14c3a8042446cc54bc557b501"
MAX_EXPANDED=40*1024**3
MAX_MEMBERS=250000
MAX_MEMBER=128*1024**2
MAX_META=65536
HARD_SECONDS=600
sys.path.insert(0,str(R))
import telemetry as t
class AuditError(ValueError):pass
def need(ok,reason):
    if not ok:raise AuditError(reason)
def read_json(p):
    need(p.is_file() and not p.is_symlink() and p.stat().st_size<=2*1024**2,"STATE_BOUNDS")
    return json.loads(p.read_text())
def publish(status,**details):
    from dulwich import porcelain
    from dulwich.client import get_transport_and_path
    out=dict(schema="albumist-archive-reference-v1",status=status,utc=dt.datetime.now(dt.timezone.utc).isoformat(),archive_size_bytes=SIZE,admitted_images=0,model_tests_authorized=False,**details)
    p=JOB/"status.tmp";p.write_text(json.dumps(out,sort_keys=True)+"\n");os.replace(p,JOB/"status.json")
    with tempfile.TemporaryDirectory(prefix="archive-structure-report-",dir=str(R)) as tmp:
        repo=Path(tmp)/"repo";r=porcelain.clone(t.REMOTE,str(repo),branch="main",ssh_command=t.SSH);r.close()
        dest=repo/"oracle-corpus-reference-v1.json";need(not dest.is_symlink(),"REPORT_PATH")
        dest.write_text(json.dumps(out,sort_keys=True,indent=2)+"\n")
        porcelain.add(str(repo),paths=[str(dest)])
        ident=b"Albumist Oracle Master <oracle-master@users.noreply.github.com>"
        commit=porcelain.commit(str(repo),message=b"Private photo catalog verification aggregate evidence",author=ident,committer=ident)
        ref=("refs/heads/oracle-corpus-reference-v1-"+("started" if status=="RUNNING" else "terminal")).encode()
        porcelain.push(str(repo),t.REMOTE,refspecs=[t.BRANCH+b":"+ref],ssh_command=t.SSH)
        client,path=get_transport_and_path(t.REMOTE,ssh_command=t.SSH)
        need(client.get_refs(path).get(ref)==commit,"REPORT_READBACK")

import csv,urllib.request,urllib.parse,base64,collections
EX=R/"archive-extract-v1"
MANIFEST_SHA="39bcb618dc2310bb87d167872a176258a96ca9c01b4bd48071f08bb7dcbf0a6d"
SOURCES={
 "ids":("open-images-extended","extended-crowdsourced-image-ids.csv"),
 "labels":("open-images-extended","extended-crowdsourced-image-labels.csv"),
 "classes":("openimages","2018_04/class-descriptions.csv")
}
def sha(p):
    h=hashlib.sha256()
    with p.open("rb") as f:
        for b in iter(lambda:f.read(1024**2),b""):h.update(b)
    return h.hexdigest()
def download(key):
    bucket,obj=SOURCES[key]
    metaurl="https://storage.googleapis.com/storage/v1/b/"+bucket+"/o/"+urllib.parse.quote(obj,safe="")
    with urllib.request.urlopen(metaurl,timeout=20) as r:
        m=json.loads(r.read(65536))
    size=int(m["size"]);md5=m["md5Hash"];gen=str(m["generation"])
    need(m["bucket"]==bucket and m["name"]==obj and 0<size<=256*1024**2 and re.fullmatch(r"[0-9]+",gen),"SOURCE_METADATA")
    need(shutil.disk_usage(JOB).free>=10*1024**3+size,"DISK_RESERVE")
    url="https://storage.googleapis.com/"+bucket+"/"+urllib.parse.quote(obj,safe="/")+"?generation="+gen
    p=JOB/(key+".csv.partial");h=hashlib.md5();n=0
    with urllib.request.urlopen(url,timeout=30) as r,p.open("xb") as out:
        for b in iter(lambda:r.read(1024**2),b""):
            n+=len(b);need(n<=size,"DOWNLOAD_BOUND");h.update(b);out.write(b)
        out.flush();os.fsync(out.fileno())
    need(n==size and base64.b64encode(h.digest()).decode()==md5,"PUBLISHER_MD5")
    dest=JOB/(key+".csv");p.chmod(0o400);os.rename(p,dest)
    return dest,{"bytes":size,"sha256":sha(dest),"generation":gen,"publisher_md5_verified":True}
def worker():
    result={};stage="preflight"
    with (JOB/"worker.lock").open("a") as own:
        fcntl.flock(own,fcntl.LOCK_EX|fcntl.LOCK_NB)
        try:
            need(dt.datetime.now(dt.timezone.utc)+dt.timedelta(seconds=HARD_SECONDS)<t.DEADLINE,"DEADLINE")
            os.umask(0o077)
            mf=EX/"manifest.jsonl";need(mf.is_file() and not mf.is_symlink() and mf.stat().st_size<=128*1024**2 and sha(mf)==MANIFEST_SHA,"MANIFEST")
            stage="download";publish("RUNNING")
            files={};pins={}
            for key in SOURCES:files[key],pins[key]=download(key)
            result["source_pins"]=pins
            stage="join"
            # Exact basename stem match only. No guessed/substring joins, no raw URLs or metadata exported.
            mapping={};ambiguous=set();rows=0
            with mf.open("rb") as f:
                for line in f:
                    need(len(line)<=8192 and rows<31946,"ROW_BOUND")
                    row=json.loads(line);key=PurePosixPath(row["source_member"]).stem;digest=row["sha256"]
                    need(re.fullmatch(r"[a-f0-9]{64}",digest),"HASH")
                    if key in mapping and mapping[key]!=digest:ambiguous.add(key)
                    mapping[key]=digest;rows+=1
            need(rows==31946,"MANIFEST_COUNT")
            for key in ambiguous:mapping.pop(key,None)
            csv.field_size_limit(1024*1024)
            ids=set()
            with files["ids"].open(encoding="utf-8-sig",newline="") as f:
                reader=csv.DictReader(f);need("ImageID" in (reader.fieldnames or []),"ID_SCHEMA")
                for i,row in enumerate(reader):
                    need(i<1_000_000,"ID_BOUND")
                    key=row["ImageID"]
                    if key in mapping:ids.add(key)
            result.update(exact_id_matches=len(ids),ambiguous_manifest_ids=len(ambiguous))
            need(bool(ids),"NO_EXACT_ID_MATCH")
            labelrows=0;bad=0;matched=set();classids=set();by_source=collections.Counter();pairs={}
            with files["labels"].open(encoding="utf-8-sig",newline="") as f:
                reader=csv.DictReader(f)
                need({"ImageID","Source","LabelName","Confidence"}.issubset(reader.fieldnames or []),"LABEL_SCHEMA")
                for i,row in enumerate(reader):
                    need(i<3_000_000,"LABEL_BOUND")
                    key=row["ImageID"]
                    if key not in ids:continue
                    mid,conf,source=row["LabelName"],row["Confidence"],row["Source"]
                    if not re.fullmatch(r"/[mg]/[A-Za-z0-9_]+",mid) or conf not in ("0","1","0.0","1.0") or not re.fullmatch(r"[A-Za-z0-9_-]{1,60}",source):
                        bad+=1;continue
                    labelrows+=1;matched.add(key);classids.add(mid);by_source[source]+=1
                    h=mapping[key];pairs.setdefault((h,mid),set()).add(int(float(conf)))
            # Preserve raw candidate label provenance locally, isolate contradictory labels.
            path=JOB/"reference-candidates.jsonl.partial";conflict=0
            with path.open("xb") as out:
                for (h,mid),values in sorted(pairs.items()):
                    if len(values)>1:conflict+=1
                    out.write((json.dumps({"sha256":h,"label":mid,"votes":sorted(values),"reference_state":"PENDING_PROTOCOL_REVIEW"},sort_keys=True)+"\n").encode())
                out.flush();os.fsync(out.fileno())
            digest=sha(path);path.chmod(0o400);os.rename(path,JOB/"reference-candidates.jsonl")
            result.update(matched_images=len(matched),unique_matched_objects=len({mapping[k] for k in matched}),candidate_label_rows=labelrows,label_classes=len(classids),malformed_label_rows=bad,contradictory_hash_class_pairs=conflict,source_counts=dict(by_source),reference_candidates_sha256=digest,reference_and_split_pending=True)
            publish("REFERENCE_CANDIDATES_JOINED",**result);return 0
        except Exception as e:
            result.update(stage=stage,error_type=type(e).__name__,reason=str(e) if isinstance(e,AuditError) and re.fullmatch(r"[A-Z_]{1,60}",str(e)) else "FORMAT_OR_RUNTIME_ERROR")
            publish("REFERENCE_BLOCKED",**result);return 75
def launch():
    need(os.getuid()!=0 and dt.datetime.now(dt.timezone.utc)+dt.timedelta(seconds=HARD_SECONDS+180)<t.DEADLINE,"SCOPE")
    JOB.mkdir(mode=0o700);shutil.copyfile(__file__,JOB/"worker.py")
    with (JOB/"worker.log").open("xb") as log:
        proc=subprocess.Popen(["/usr/bin/timeout","--kill-after=5",str(HARD_SECONDS),sys.executable,str(JOB/"worker.py"),"--worker"],cwd=str(JOB),stdin=subprocess.DEVNULL,stdout=log,stderr=log,start_new_session=True,close_fds=True)
    time.sleep(2);need(proc.poll() is None,"WORKER_EXITED");print("REFERENCE_ACQUISITION_LAUNCHED_NOT_COMPLETED")
if __name__=="__main__":sys.exit(worker() if sys.argv[1:]==["--worker"] else launch())
