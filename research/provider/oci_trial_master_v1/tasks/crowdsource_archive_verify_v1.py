"""Read-only integrity and structural audit of the completed quarantined archive.
No extraction, image admission, inference, new resource, or root action.
"""
import base64, datetime as dt, fcntl, gzip, hashlib, io, json, os, re, shutil, subprocess, sys, tarfile, tempfile, time, urllib.request, urllib.parse
from pathlib import Path, PurePosixPath
R=Path.home()/".albumist-oci"
OUT=R/"public-corpus"/"master30k_crowdsource_bulk"
JOB=R/"archive-verify-v1"
NAME="extended-crowdsourced-images-0.tar.gz"
SIZE=6445457585
MAX_EXPANDED=40*1024**3
MAX_MEMBERS=250000
MAX_MEMBER=128*1024**2
HARD_SECONDS=1500
sys.path.insert(0,str(R))
import telemetry as t
def need(ok,msg):
    if not ok:raise ValueError(msg)
def read_json(p):
    need(p.is_file() and not p.is_symlink() and p.stat().st_size<=2*1024**2,"state bounds")
    return json.loads(p.read_text())
def publish(status,**details):
    from dulwich import porcelain
    from dulwich.client import get_transport_and_path
    out=dict(schema="albumist-archive-verify-v1",status=status,utc=dt.datetime.now(dt.timezone.utc).isoformat(),archive_size_bytes=SIZE,admitted_images=0,model_tests_authorized=False,extracted_images=0,**details)
    p=JOB/"status.tmp";p.write_text(json.dumps(out,sort_keys=True)+"\n");os.replace(p,JOB/"status.json")
    with tempfile.TemporaryDirectory(prefix="archive-verify-report-",dir=str(R)) as tmp:
        repo=Path(tmp)/"repo";r=porcelain.clone(t.REMOTE,str(repo),branch="main",ssh_command=t.SSH);r.close()
        dest=repo/"oracle-corpus-verify-v1.json";need(not dest.is_symlink(),"unsafe target")
        dest.write_text(json.dumps(out,sort_keys=True,indent=2)+"\n")
        porcelain.add(str(repo),paths=[str(dest)])
        ident=b"Albumist Oracle Master <oracle-master@users.noreply.github.com>"
        commit=porcelain.commit(str(repo),message=b"Quarantined archive verification evidence",author=ident,committer=ident)
        ref=("refs/heads/oracle-corpus-verify-v1-"+("started" if status=="RUNNING" else "terminal")).encode()
        porcelain.push(str(repo),t.REMOTE,refspecs=[t.BRANCH+b":"+ref],ssh_command=t.SSH)
        client,path=get_transport_and_path(t.REMOTE,ssh_command=t.SSH)
        need(client.get_refs(path).get(ref)==commit,"report readback")
def scan(stream):
    total=0;members=0;files=0;images=0;image_bytes=0;seen=set()
    def take(n,exact=True):
        nonlocal total
        b=stream.read(n);total+=len(b)
        need(total<=MAX_EXPANDED,"expanded size limit")
        if exact:need(len(b)==n,"truncated tar")
        return b
    while True:
        head=take(512)
        if head==b"\0"*512:
            need(take(512)==b"\0"*512,"missing second end block")
            while True:
                tail=take(1024**2,False)
                if not tail:break
                need(not any(tail),"nonzero trailing tar bytes")
            break
        m=tarfile.TarInfo.frombuf(head,"utf-8","strict")
        members+=1;need(members<=MAX_MEMBERS,"member count limit")
        # Fail closed on links, special files, sparse and extended metadata.
        need(m.type in (tarfile.REGTYPE,tarfile.AREGTYPE,tarfile.DIRTYPE),"unsupported member type")
        name=m.name
        need(name and not name.startswith("/") and "\\" not in name and not any(ord(c)<32 or ord(c)==127 for c in name),"unsafe member path")
        p=PurePosixPath(name)
        need(".." not in p.parts and len(name)<=1024,"unsafe member path")
        key=str(p)
        if key==".":
            need(m.isdir() and m.size==0,"invalid root")
            continue
        need(key not in seen,"duplicate member");seen.add(key)
        need(0<=m.size<=MAX_MEMBER,"member size limit")
        if m.isdir():need(m.size==0,"directory payload")
        else:
            files+=1
            if p.suffix.lower() in (".jpg",".jpeg",".png",".webp",".bmp",".tif",".tiff"):
                images+=1;image_bytes+=m.size
        left=m.size
        while left:
            size=min(left,4*1024**2);take(size);left-=size
        pad=(-m.size)%512
        if pad:need(not any(take(pad)),"invalid padding")
    return dict(members=members,regular_files=files,image_extension_candidates=images,image_candidate_bytes=image_bytes,expanded_bytes=total)
def fixtures():
    def make(spec):
        buf=io.BytesIO()
        with tarfile.open(fileobj=buf,mode="w",format=tarfile.USTAR_FORMAT) as a:
            for name,kind in spec:
                m=tarfile.TarInfo(name);m.type=kind
                if kind==tarfile.REGTYPE:m.size=3;a.addfile(m,io.BytesIO(b"abc"))
                else:a.addfile(m)
        return buf.getvalue()
    need(scan(io.BytesIO(make([("photo.jpg",tarfile.REGTYPE)])))["image_extension_candidates"]==1,"valid fixture")
    for spec in ([("../x",tarfile.REGTYPE)],[("/x",tarfile.REGTYPE)],[("a",tarfile.SYMTYPE)],[("x",tarfile.REGTYPE),("./x",tarfile.REGTYPE)]):
        try:scan(io.BytesIO(make(spec)))
        except ValueError:pass
        else:raise AssertionError("unsafe fixture accepted")
    try:scan(io.BytesIO(b"\0"*512))
    except ValueError:pass
    else:raise AssertionError("truncation fixture accepted")
    return 6
def metadata(state):
    # JSON API ETag need not equal XML ETag; bind by generation, name and size.
    query=urllib.parse.urlencode({"fields":"bucket,name,generation,size,crc32c,md5Hash","generation":state["identity"]["generation"]})
    url="https://storage.googleapis.com/storage/v1/b/open-images-extended/o/"+NAME+"?"+query
    try:
        with urllib.request.urlopen(url,timeout=15) as f:
            need(urllib.parse.urlsplit(f.geturl()).hostname=="storage.googleapis.com","metadata redirect")
            raw=f.read(16385);need(len(raw)<=16384,"metadata bound")
        m=json.loads(raw)
    except (OSError,ValueError) as e:
        # Metadata inaccessible is not publisher verification.
        return {},type(e).__name__
    need(m["bucket"]=="open-images-extended" and m["name"]==NAME and str(m["generation"])==str(state["identity"]["generation"]) and int(m["size"])==SIZE,"publisher identity mismatch")
    return m,None
def crc_helper(part,expected):
    # Exact official wheel hash from PyPI, isolated temporary install only.
    py=R/"research-conda"/"bin"/"python"
    need(py.is_file(),"isolated python missing")
    with tempfile.TemporaryDirectory(prefix="crc32c-",dir=str(JOB)) as tmp:
        p=Path(tmp);req=p/"requirements.txt"
        req.write_text("google-crc32c==1.7.1 --hash=sha256:ee6547b657621b6cbed3562ea7826c3e11cab01cd33b74e1f677690652883e77\n")
        subprocess.run([str(py),"-m","pip","--isolated","--disable-pip-version-check","--no-input","install","--no-deps","--only-binary=:all:","--require-hashes","--index-url","https://pypi.org/simple","--timeout","15","--retries","0","--target",str(p/"lib"),"-r",str(req)],check=True,timeout=65,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        script="import sys,base64;sys.path.insert(0,sys.argv[1]);import google_crc32c as c;assert c.value(b'123456789')==0xe3069283;h=c.Checksum();f=open(sys.argv[2],'rb');[(h.update(b)) for b in iter(lambda:f.read(8388608),b'')];print(base64.b64encode(h.digest()).decode())"
        v=subprocess.run([str(py),"-I","-c",script,str(p/"lib"),str(part)],capture_output=True,text=True,check=True,timeout=300)
        need(v.stdout.strip()==expected,"publisher CRC32C mismatch")
    return True
def worker():
    stage="preflight";result={}
    with (JOB/"worker.lock").open("a") as own,(R/"archive-reconcile-resume-v2"/"worker.lock").open("rb") as prior,(OUT/"writer.lock").open("rb") as lock:
        fcntl.flock(own,fcntl.LOCK_EX|fcntl.LOCK_NB);fcntl.flock(prior,fcntl.LOCK_EX|fcntl.LOCK_NB);fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        try:
            need(dt.datetime.now(dt.timezone.utc)+dt.timedelta(seconds=HARD_SECONDS)<t.DEADLINE,"deadline")
            term=read_json(R/"archive-reconcile-resume-v2"/"status.json")
            need(term["committed_bytes"]==SIZE and term["status"] in ("ARCHIVE_BYTES_COMPLETE_PUBLISHER_CHECKSUM_UNVERIFIED","ARCHIVE_BYTES_AND_PUBLISHER_MD5_VERIFIED_QUARANTINE"),"prior completion")
            s=read_json(OUT/"state.json");part=OUT/(NAME+".part")
            need(s["committed_bytes"]==SIZE and s["identity"]["size"]==SIZE and not part.is_symlink() and part.stat().st_size==SIZE,"archive length")
            result["fixture_checks"]=fixtures()
            publish("RUNNING",committed_bytes=SIZE,fixture_checks=result["fixture_checks"])
            stage="checkpoint_hashes"
            sha=hashlib.sha256();md5=hashlib.md5(usedforsecurity=False);pos=0
            with part.open("rb") as f:
                for c in s["chunks"]:
                    n=c["bytes"];need(type(n) is int and 0<n<=16*1024**2 and c["start"]==pos,"checkpoint coverage")
                    raw=f.read(n);need(len(raw)==n and hashlib.sha256(raw).hexdigest()==c["sha256"],"checkpoint digest")
                    sha.update(raw);md5.update(raw);pos+=n
                need(pos==SIZE and not f.read(1),"checkpoint length")
            result.update(committed_bytes=SIZE,archive_sha256=sha.hexdigest(),checkpoint_hashes_verified=True)
            stage="publisher_metadata"
            meta,error=metadata(s);result["metadata_error_type"]=error
            hashes=dict(x.strip().split("=",1) for x in (s["identity"].get("publisher_hash") or "").split(",") if "=" in x)
            expected_md5=meta.get("md5Hash") or hashes.get("md5")
            expected_crc=meta.get("crc32c") or hashes.get("crc32c")
            result["publisher_md5_verified"]=None;result["publisher_crc32c_verified"]=None
            if expected_md5:
                stage="publisher_md5"
                need(base64.b64encode(md5.digest()).decode()==expected_md5,"publisher MD5 mismatch");result["publisher_md5_verified"]=True
            if expected_crc:
                stage="publisher_crc32c"
                result["publisher_crc32c_verified"]=crc_helper(part,expected_crc)
            result["publisher_checksum_verified"]=result["publisher_md5_verified"] is True or result["publisher_crc32c_verified"] is True
            stage="structure"
            with gzip.open(part,"rb") as f:result.update(scan(f))
            result.update(structure_verified=True,gzip_stream_verified=True,extraction_space_available_bytes=shutil.disk_usage(OUT).free)
            publish("VERIFIED_QUARANTINE" if result["publisher_checksum_verified"] else "STRUCTURE_OK_PUBLISHER_CHECKSUM_UNVERIFIED",**result);return 0
        except Exception as e:
            result.update(stage=stage,error_type=type(e).__name__)
            # Fixed error messages only; do not export file names or raw provider output.
            publish("AUDIT_BLOCKED",**result);return 75
def launch():
    need(os.getuid()!=0 and dt.datetime.now(dt.timezone.utc)+dt.timedelta(seconds=HARD_SECONDS+180)<t.DEADLINE,"scope")
    JOB.mkdir(mode=0o700);shutil.copyfile(__file__,JOB/"worker.py")
    with (JOB/"worker.log").open("xb") as log:
        proc=subprocess.Popen(["/usr/bin/timeout","--kill-after=5",str(HARD_SECONDS),sys.executable,str(JOB/"worker.py"),"--worker"],cwd=str(JOB),stdin=subprocess.DEVNULL,stdout=log,stderr=log,start_new_session=True,close_fds=True)
    time.sleep(2);need(proc.poll() is None,"worker exited during launch");print("ARCHIVE_AUDIT_LAUNCHED_NOT_COMPLETED")
if __name__=="__main__":sys.exit(worker() if sys.argv[1:]==["--worker"] else launch())
