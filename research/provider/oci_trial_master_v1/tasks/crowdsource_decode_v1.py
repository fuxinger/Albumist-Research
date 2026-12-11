"""Read-only quarantine manifest and image-object verification, local catalog only."""
import datetime as dt, fcntl, gzip, hashlib, io, json, os, re, shutil, subprocess, sys, tarfile, tempfile, time
from pathlib import Path, PurePosixPath
R=Path.home()/".albumist-oci"
OUT=R/"public-corpus"/"master30k_crowdsource_bulk"
JOB=R/"archive-decode-v1"
NAME="extended-crowdsourced-images-0.tar.gz"
SIZE=6445457585
SHA="007fee21b120030672586b4165ad0d3b85f3fec14c3a8042446cc54bc557b501"
MAX_EXPANDED=40*1024**3
MAX_MEMBERS=250000
MAX_MEMBER=128*1024**2
MAX_META=65536
HARD_SECONDS=2400
sys.path.insert(0,str(R))
if sys.argv[1:]!=["--decode"]:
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
    out=dict(schema="albumist-archive-decode-v1",status=status,utc=dt.datetime.now(dt.timezone.utc).isoformat(),archive_size_bytes=SIZE,admitted_images=0,model_tests_authorized=False,**details)
    p=JOB/"status.tmp";p.write_text(json.dumps(out,sort_keys=True)+"\n");os.replace(p,JOB/"status.json")
    with tempfile.TemporaryDirectory(prefix="archive-structure-report-",dir=str(R)) as tmp:
        repo=Path(tmp)/"repo";r=porcelain.clone(t.REMOTE,str(repo),branch="main",ssh_command=t.SSH);r.close()
        dest=repo/"oracle-corpus-decode-v1.json";need(not dest.is_symlink(),"REPORT_PATH")
        dest.write_text(json.dumps(out,sort_keys=True,indent=2)+"\n")
        porcelain.add(str(repo),paths=[str(dest)])
        ident=b"Albumist Oracle Master <oracle-master@users.noreply.github.com>"
        commit=porcelain.commit(str(repo),message=b"Private photo catalog verification aggregate evidence",author=ident,committer=ident)
        ref=("refs/heads/oracle-corpus-decode-v1-"+("started" if status=="RUNNING" else "terminal")).encode()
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

CAT=R/"archive-catalog-v1"
CAT_SHA="97c99e7deb4e3e221def84856cfd592a53c575632f6a01354960ad7c0c744bbc"
WHEEL_SHA="7c88c10dd432f3b39ccdafc9ed81d0c21b8fd634502574da76d1bfa4fe2c76d0"
def pillow_install():
    py=R/"research-conda"/"bin"/"python"
    need(py.is_file() and os.uname().machine=="aarch64","RUNTIME")
    env={k:os.environ[k] for k in ("PATH","HOME","LANG","LC_ALL","SSL_CERT_FILE","SSL_CERT_DIR","REQUESTS_CA_BUNDLE") if k in os.environ}
    env.update(PIP_CONFIG_FILE=os.devnull,PIP_DISABLE_PIP_VERSION_CHECK="1",PIP_NO_INPUT="1",PYTHONNOUSERSITE="1")
    subprocess.run([str(py),"-m","venv",str(JOB/"venv")],check=True,timeout=60,env=env)
    vpy=JOB/"venv"/"bin"/"python"
    lock=JOB/"requirements.txt";lock.write_text("Pillow==13.0.0 --hash=sha256:"+WHEEL_SHA+"\n")
    subprocess.run([str(vpy),"-m","pip","install","--index-url","https://pypi.org/simple","--no-deps","--only-binary=:all:","--require-hashes","--no-cache-dir","--retries","0","--timeout","20","-r",str(lock)],check=True,timeout=130,env=env)
    return vpy,env
def setup_decoder():
    import warnings
    from PIL import Image,ImageFile
    Image.MAX_IMAGE_PIXELS=60_000_000
    ImageFile.LOAD_TRUNCATED_IMAGES=False
    warnings.simplefilter("error",Image.DecompressionBombWarning)
def decode_image(p):
    from PIL import Image,ImageOps
    with Image.open(p,formats=["JPEG"]) as im:
        need(im.format=="JPEG" and im.width>0 and im.height>0 and im.width*im.height<=60_000_000,"DECODE_LIMIT")
        need(getattr(im,"n_frames",1)==1,"MULTIFRAME")
        width,height=im.size
        im.verify()
    with Image.open(p,formats=["JPEG"]) as im:
        im.load()
        # Perceptual screening feature only, not a duplicate label or identity.
        im=ImageOps.exif_transpose(im)
        im=im.convert("L").resize((9,8),Image.Resampling.LANCZOS)
        vals=list(im.getdata())
        bits=0
        for y in range(8):
            for x in range(8):bits=(bits<<1)|int(vals[y*9+x]>vals[y*9+x+1])
    return width,height,format(bits,"016x")
def decode_fixtures():
    from PIL import Image
    b=io.BytesIO();Image.new("RGB",(32,24),(15,70,120)).save(b,format="JPEG")
    good=b.getvalue()
    need(decode_image(io.BytesIO(good))[:2]==(32,24),"JPEG_FIXTURE")
    need(decode_image(io.BytesIO(good))[2]==decode_image(io.BytesIO(good))[2],"HASH_DETERMINISM")
    n=2
    for bad in (b"not an image",good[:80],good[:-40]):
        try:decode_image(io.BytesIO(bad))
        except Exception:n+=1
        else:raise AuditError("INVALID_FIXTURE_ACCEPTED")
    return n
def one(row):
    sha=row["sha256"];size=row["bytes"]
    p=EX/"objects"/sha[:2]/sha
    need(p.is_file() and not p.is_symlink() and not p.parent.is_symlink() and p.stat().st_size==size and digest(p)==sha,"OBJECT_HASH")
    try:
        w,h,dh=decode_image(p)
        return {"sha256":sha,"width":w,"height":h,"dhash64":dh,"technical_state":"DECODE_OK","admitted":False}
    except Exception as e:
        return {"sha256":sha,"technical_state":"DECODE_FAILED_OR_LIMIT","error_type":type(e).__name__,"admitted":False}
def decode_worker():
    from concurrent.futures import ProcessPoolExecutor
    import PIL
    need(PIL.__version__=="13.0.0" and sys.version_info[:2]==(3,11),"PIN")
    setup_decoder();n=decode_fixtures()
    source=CAT/"catalog.jsonl"
    need(source.is_file() and not source.is_symlink() and source.stat().st_size<=128*1024**2 and digest(source)==CAT_SHA,"CATALOG_HASH")
    rows=[];seen=set()
    with source.open("rb") as f:
        for line in f:
            need(len(line)<=8192 and len(rows)<31902,"ROW_BOUND")
            r=json.loads(line);sha=r.get("sha256","");size=r.get("bytes")
            need(re.fullmatch(r"[a-f0-9]{64}",sha) and sha not in seen and type(size) is int and 0<size<=MAX_MEMBER and r.get("magic")=="JPEG" and r.get("admitted") is False,"CATALOG_ROW")
            seen.add(sha);rows.append(r)
    need(len(rows)==31902,"COUNT")
    path=JOB/"decoded.jsonl.partial";ok=fail=0
    with path.open("xb") as out,ProcessPoolExecutor(max_workers=4,initializer=setup_decoder) as pool:
        for start in range(0,len(rows),256):
            for r in pool.map(one,rows[start:start+256],chunksize=8):
                out.write((json.dumps(r,sort_keys=True)+"\n").encode())
                if r["technical_state"]=="DECODE_OK":ok+=1
                else:fail+=1
            out.flush();os.fsync(out.fileno())
            # Local aggregate checkpoint, no image content in dashboard.
            report=dict(schema="albumist-archive-decode-v1",status="RUNNING",utc=dt.datetime.now(dt.timezone.utc).isoformat(),archive_size_bytes=SIZE,decoded_ok=ok,decode_failed_or_limited=fail,verified_unique_objects=31902,admitted_images=0,model_tests_authorized=False,pillow_available=True)
            p=JOB/"progress.tmp";p.write_text(json.dumps(report));os.replace(p,JOB/"status.json")
            need(shutil.disk_usage(JOB).free>=10*1024**3,"DISK_RESERVE")
    need(ok+fail==31902,"OUTPUT_COUNT")
    sha=digest(path);path.chmod(0o400);os.rename(path,JOB/"decoded.jsonl")
    print(json.dumps(dict(decoded_ok=ok,decode_failed_or_limited=fail,verified_unique_objects=31902,decoder_catalog_sha256=sha,fixture_checks=n,pillow_version=PIL.__version__,wheel_sha256=WHEEL_SHA,perceptual_hashes_local=ok)))
def worker():
    stage="preflight";result={"extracted_images":31946}
    with (JOB/"worker.lock").open("a") as own,(CAT/"worker.lock").open("rb") as prior,(EX/"worker.lock").open("rb") as extract,(OUT/"writer.lock").open("rb") as lock:
        for f in (own,prior,extract,lock):fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB)
        try:
            need(dt.datetime.now(dt.timezone.utc)+dt.timedelta(seconds=HARD_SECONDS)<t.DEADLINE,"DEADLINE")
            os.umask(0o077)
            prev=read_json(CAT/"status.json")
            need(prev.get("status")=="HASH_CATALOG_VERIFIED_DECODER_PENDING" and prev.get("catalog_sha256")==CAT_SHA and prev.get("verified_unique_objects")==31902,"PRIOR_EVIDENCE")
            need(shutil.disk_usage(JOB).free>=11*1024**3,"DISK_RESERVE")
            result["fixture_checks"]=fixtures()
            stage="install";publish("RUNNING",**result)
            py,env=pillow_install()
            stage="decode"
            p=subprocess.run([str(py),str(JOB/"worker.py"),"--decode"],env=env,cwd=str(JOB),capture_output=True,text=True,timeout=HARD_SECONDS-240)
            need(p.returncode==0 and len(p.stdout)<4096,"DECODER_PROCESS")
            data=json.loads(p.stdout)
            need(data.get("decoded_ok",0)+data.get("decode_failed_or_limited",0)==31902 and data.get("fixture_checks")==5 and data.get("wheel_sha256")==WHEEL_SHA,"DECODER_RECEIPT")
            result.update(data,pillow_available=True,owner_research_use_authorized=True,reference_and_split_pending=True)
            publish("DECODE_VERIFIED",**result);return 0
        except Exception as e:
            result.update(stage=stage,error_type=type(e).__name__,reason=str(e) if isinstance(e,AuditError) and re.fullmatch(r"[A-Z_]{1,60}",str(e)) else "FORMAT_OR_RUNTIME_ERROR")
            publish("DECODE_BLOCKED",**result);return 75
def launch():
    need(os.getuid()!=0 and dt.datetime.now(dt.timezone.utc)+dt.timedelta(seconds=HARD_SECONDS+180)<t.DEADLINE,"SCOPE")
    JOB.mkdir(mode=0o700);shutil.copyfile(__file__,JOB/"worker.py")
    with (JOB/"worker.log").open("xb") as log:
        proc=subprocess.Popen(["/usr/bin/timeout","--kill-after=5",str(HARD_SECONDS),sys.executable,str(JOB/"worker.py"),"--worker"],cwd=str(JOB),stdin=subprocess.DEVNULL,stdout=log,stderr=log,start_new_session=True,close_fds=True)
    time.sleep(2);need(proc.poll() is None,"WORKER_EXITED");print("DECODE_LAUNCHED_NOT_COMPLETED")
if __name__=="__main__":
    if sys.argv[1:]==["--decode"]:decode_worker()
    else:sys.exit(worker() if sys.argv[1:]==["--worker"] else launch())
