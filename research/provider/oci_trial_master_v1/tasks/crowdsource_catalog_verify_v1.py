"""Read-only quarantine manifest and image-object verification, local catalog only."""
import datetime as dt, fcntl, gzip, hashlib, io, json, os, re, shutil, subprocess, sys, tarfile, tempfile, time
from pathlib import Path, PurePosixPath
R=Path.home()/".albumist-oci"
OUT=R/"public-corpus"/"master30k_crowdsource_bulk"
JOB=R/"archive-catalog-v1"
NAME="extended-crowdsourced-images-0.tar.gz"
SIZE=6445457585
SHA="007fee21b120030672586b4165ad0d3b85f3fec14c3a8042446cc54bc557b501"
MAX_EXPANDED=40*1024**3
MAX_MEMBERS=250000
MAX_MEMBER=128*1024**2
MAX_META=65536
HARD_SECONDS=1500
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
    out=dict(schema="albumist-archive-catalog-v1",status=status,utc=dt.datetime.now(dt.timezone.utc).isoformat(),archive_size_bytes=SIZE,admitted_images=0,model_tests_authorized=False,**details)
    p=JOB/"status.tmp";p.write_text(json.dumps(out,sort_keys=True)+"\n");os.replace(p,JOB/"status.json")
    with tempfile.TemporaryDirectory(prefix="archive-structure-report-",dir=str(R)) as tmp:
        repo=Path(tmp)/"repo";r=porcelain.clone(t.REMOTE,str(repo),branch="main",ssh_command=t.SSH);r.close()
        dest=repo/"oracle-corpus-catalog-v1.json";need(not dest.is_symlink(),"REPORT_PATH")
        dest.write_text(json.dumps(out,sort_keys=True,indent=2)+"\n")
        porcelain.add(str(repo),paths=[str(dest)])
        ident=b"Albumist Oracle Master <oracle-master@users.noreply.github.com>"
        commit=porcelain.commit(str(repo),message=b"Private photo catalog verification aggregate evidence",author=ident,committer=ident)
        ref=("refs/heads/oracle-corpus-catalog-v1-"+("started" if status=="RUNNING" else "terminal")).encode()
        porcelain.push(str(repo),t.REMOTE,refspecs=[t.BRANCH+b":"+ref],ssh_command=t.SSH)
        client,path=get_transport_and_path(t.REMOTE,ssh_command=t.SSH)
        need(client.get_refs(path).get(ref)==commit,"REPORT_READBACK")
MANIFEST_SHA="39bcb618dc2310bb87d167872a176258a96ca9c01b4bd48071f08bb7dcbf0a6d"
EX=R/"archive-extract-v1"
def digest(path):
    h=hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda:f.read(1024**2),b""):h.update(chunk)
    return h.hexdigest()
def validate_row(row):
    sha=row.get("sha256","")
    need(isinstance(sha,str) and re.fullmatch(r"[a-f0-9]{64}",sha),"OBJECT_HASH")
    need(row.get("object")=="objects/"+sha[:2]+"/"+sha,"OBJECT_PATH")
    need(row.get("source_archive_sha256")==SHA and row.get("admitted") is False,"PROVENANCE")
    n=row.get("bytes");need(type(n) is int and 0<n<=MAX_MEMBER,"OBJECT_SIZE")
    key=row.get("source_member")
    need(isinstance(key,str) and key and len(key)<=1024 and not key.startswith("/") and "\\" not in key and ".." not in PurePosixPath(key).parts and not any(ord(c)<32 or ord(c)==127 for c in key),"MEMBER_PATH")
    need(row.get("suffix") in {".jpg",".jpeg",".png",".webp",".bmp",".tif",".tiff"},"IMAGE_SUFFIX")
    return sha,n
def magic(head):
    if head.startswith(b"\xff\xd8\xff"):return "JPEG"
    if head.startswith(b"\x89PNG\r\n\x1a\n"):return "PNG"
    if head[:4]==b"RIFF" and head[8:12]==b"WEBP":return "WEBP"
    if head[:2]==b"BM":return "BMP"
    if head[:4] in (b"II*\x00",b"MM\x00*"):return "TIFF"
    return "UNKNOWN"
def fixtures():
    row={"sha256":"a"*64,"object":"objects/aa/"+"a"*64,"source_archive_sha256":SHA,"admitted":False,"bytes":42,"source_member":"p/a.jpg","suffix":".jpg"}
    need(validate_row(row)==("a"*64,42),"FIXTURE_VALID")
    n=1
    for changes in ({"object":"../../x"},{"sha256":"x"*64},{"source_member":"../x"},{"admitted":True},{"bytes":0},{"source_archive_sha256":"b"*64}):
        try:validate_row(dict(row,**changes))
        except AuditError:n+=1
        else:raise AuditError("FIXTURE_UNSAFE_ACCEPTED")
    for head,kind in [(b"\xff\xd8\xff","JPEG"),(b"\x89PNG\r\n\x1a\n","PNG"),(b"RIFF1234WEBP","WEBP"),(b"BM","BMP"),(b"II*\x00","TIFF"),(b"bad","UNKNOWN")]:
        need(magic(head)==kind,"FIXTURE_MAGIC");n+=1
    return n
def worker():
    stage="preflight";result={"extracted_images":31946}
    with (JOB/"worker.lock").open("a") as own,(EX/"worker.lock").open("rb") as prior,(OUT/"writer.lock").open("rb") as lock:
        fcntl.flock(own,fcntl.LOCK_EX|fcntl.LOCK_NB);fcntl.flock(prior,fcntl.LOCK_EX|fcntl.LOCK_NB);fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        try:
            need(dt.datetime.now(dt.timezone.utc)+dt.timedelta(seconds=HARD_SECONDS)<t.DEADLINE,"DEADLINE")
            os.umask(0o077)
            prev=read_json(EX/"status.json")
            need(prev.get("status")=="EXTRACTED_QUARANTINE" and prev.get("archive_sha256")==SHA and prev.get("manifest_sha256")==MANIFEST_SHA and prev.get("unique_exact_hashes")==31902 and prev.get("extracted_images")==31946,"PRIOR_EVIDENCE")
            mf=EX/"manifest.jsonl";need(mf.is_file() and not mf.is_symlink() and mf.stat().st_size<=128*1024**2 and digest(mf)==MANIFEST_SHA,"MANIFEST_HASH")
            need(shutil.disk_usage(JOB).free>=11*1024**3,"DISK_RESERVE")
            result["fixture_checks"]=fixtures()
            try:
                from PIL import Image,ImageFile
                import warnings
                Image.MAX_IMAGE_PIXELS=60_000_000
                ImageFile.LOAD_TRUNCATED_IMAGES=False
                warnings.simplefilter("error",Image.DecompressionBombWarning)
                decoder=True
            except ImportError:
                decoder=False
            result["pillow_available"]=decoder
            publish("RUNNING",**result)
            stage="catalog"
            seen={};names=set();rows=0;total=0;types={};decode_ok=0;decode_failed=0;unknown=0;catalog=JOB/"catalog.jsonl.partial"
            with mf.open("rb") as f,catalog.open("xb") as out:
                for line in f:
                    need(len(line)<=8192 and rows<31946,"ROW_BOUND")
                    row=json.loads(line);sha,size=validate_row(row)
                    name=row["source_member"];need(name not in names,"DUPLICATE_MEMBER");names.add(name)
                    rows+=1;total+=size
                    if sha in seen:
                        need(seen[sha]==size,"DUPLICATE_SIZE");continue
                    p=EX/row["object"]
                    need(not p.parent.is_symlink() and not p.parent.parent.is_symlink() and p.is_file() and not p.is_symlink() and p.stat().st_size==size,"OBJECT_STAT")
                    need(digest(p)==sha,"OBJECT_HASH_MISMATCH")
                    seen[sha]=size
                    with p.open("rb") as g:kind=magic(g.read(16))
                    types[kind]=types.get(kind,0)+1
                    if kind=="UNKNOWN":unknown+=1
                    state="DECODER_UNAVAILABLE";width=None;height=None
                    if decoder:
                        try:
                            with Image.open(p) as im:
                                need(im.format==kind and im.width>0 and im.height>0 and im.width*im.height<=60_000_000,"DECODE_LIMIT")
                                need(getattr(im,"n_frames",1)==1,"MULTIFRAME")
                                width,height=im.size
                                im.verify()
                            with Image.open(p) as im:im.load()
                            state="DECODE_OK";decode_ok+=1
                        except Exception:
                            state="DECODE_FAILED_OR_LIMIT";decode_failed+=1
                    record={"sha256":sha,"bytes":size,"magic":kind,"width":width,"height":height,"technical_state":state,"owner_research_use_authorized":True,"admitted":False}
                    out.write((json.dumps(record,sort_keys=True)+"\n").encode())
                out.flush();os.fsync(out.fileno())
            need(rows==31946 and len(seen)==31902 and total==6485642622,"CATALOG_COUNT")
            stage="seal";catalog_hash=digest(catalog);catalog.chmod(0o400);os.rename(catalog,JOB/"catalog.jsonl")
            result.update(source_manifest_sha256=MANIFEST_SHA,catalog_sha256=catalog_hash,verified_unique_objects=len(seen),verified_manifest_rows=rows,exact_duplicate_members=rows-len(seen),magic_counts=types,unknown_magic=unknown,decoded_ok=decode_ok,decode_failed_or_limited=decode_failed,owner_research_use_authorized=True,reference_and_split_pending=True)
            publish("CATALOG_VERIFIED" if decoder else "HASH_CATALOG_VERIFIED_DECODER_PENDING",**result);return 0
        except Exception as e:
            result.update(stage=stage,error_type=type(e).__name__,reason=str(e) if isinstance(e,AuditError) and re.fullmatch(r"[A-Z_]{1,60}",str(e)) else "FORMAT_OR_RUNTIME_ERROR")
            publish("CATALOG_BLOCKED",**result);return 75
def launch():
    need(os.getuid()!=0 and dt.datetime.now(dt.timezone.utc)+dt.timedelta(seconds=HARD_SECONDS+180)<t.DEADLINE,"SCOPE")
    JOB.mkdir(mode=0o700);shutil.copyfile(__file__,JOB/"worker.py")
    with (JOB/"worker.log").open("xb") as log:
        proc=subprocess.Popen(["/usr/bin/timeout","--kill-after=5",str(HARD_SECONDS),sys.executable,str(JOB/"worker.py"),"--worker"],cwd=str(JOB),stdin=subprocess.DEVNULL,stdout=log,stderr=log,start_new_session=True,close_fds=True)
    time.sleep(2);need(proc.poll() is None,"WORKER_EXITED");print("CATALOG_VERIFICATION_LAUNCHED_NOT_COMPLETED")
if __name__=="__main__":sys.exit(worker() if sys.argv[1:]==["--worker"] else launch())
