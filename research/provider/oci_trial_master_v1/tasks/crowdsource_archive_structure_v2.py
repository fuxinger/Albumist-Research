"""Read-only format-aware structural audit of the verified public archive.
No extraction, image admission, inference, new compute or server shutdown.
Supports bounded local PAX metadata and GNU long names, never links/sparse files.
"""
import datetime as dt, fcntl, gzip, hashlib, io, json, os, re, shutil, subprocess, sys, tarfile, tempfile, time
from pathlib import Path, PurePosixPath
R=Path.home()/".albumist-oci"
OUT=R/"public-corpus"/"master30k_crowdsource_bulk"
JOB=R/"archive-structure-v2"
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
    out=dict(schema="albumist-archive-structure-v2",status=status,utc=dt.datetime.now(dt.timezone.utc).isoformat(),archive_size_bytes=SIZE,admitted_images=0,model_tests_authorized=False,extracted_images=0,**details)
    p=JOB/"status.tmp";p.write_text(json.dumps(out,sort_keys=True)+"\n");os.replace(p,JOB/"status.json")
    with tempfile.TemporaryDirectory(prefix="archive-structure-report-",dir=str(R)) as tmp:
        repo=Path(tmp)/"repo";r=porcelain.clone(t.REMOTE,str(repo),branch="main",ssh_command=t.SSH);r.close()
        dest=repo/"oracle-corpus-structure-v2.json";need(not dest.is_symlink(),"REPORT_PATH")
        dest.write_text(json.dumps(out,sort_keys=True,indent=2)+"\n")
        porcelain.add(str(repo),paths=[str(dest)])
        ident=b"Albumist Oracle Master <oracle-master@users.noreply.github.com>"
        commit=porcelain.commit(str(repo),message=b"Format-aware quarantined archive structural evidence",author=ident,committer=ident)
        ref=("refs/heads/oracle-corpus-structure-v2-"+("started" if status=="RUNNING" else "terminal")).encode()
        porcelain.push(str(repo),t.REMOTE,refspecs=[t.BRANCH+b":"+ref],ssh_command=t.SSH)
        client,path=get_transport_and_path(t.REMOTE,ssh_command=t.SSH)
        need(client.get_refs(path).get(ref)==commit,"REPORT_READBACK")
def parse_pax(raw,global_header=False):
    out={};pos=0
    allowed={"path","size","mtime","atime","ctime","uid","gid","uname","gname","charset","comment"}
    while pos<len(raw):
        sep=raw.find(b" ",pos,min(len(raw),pos+12))
        need(sep>pos and raw[pos:sep].isdigit(),"PAX_LENGTH")
        length=int(raw[pos:sep]);end=pos+length
        need(sep+3<end<=len(raw) and raw[end-1:end]==b"\n","PAX_LENGTH")
        pair=raw[sep+1:end-1].split(b"=",1)
        need(len(pair)==2,"PAX_RECORD")
        k=pair[0].decode("ascii");v=pair[1].decode("utf-8","strict")
        need(k in allowed and k not in out,"PAX_KEY_UNSUPPORTED")
        need(not global_header or k not in ("path","size"),"PAX_GLOBAL_OVERRIDE")
        need("\0" not in v and len(v)<=4096,"PAX_VALUE")
        if k=="size":need(v.isascii() and v.isdigit() and len(v)<=12,"PAX_SIZE")
        out[k]=v;pos=end
    return out
def scan(stream,counts):
    total=0;members=0;files=0;images=0;image_bytes=0;seen={};parents=set();pending={};root_seen=False
    def take(n,exact=True):
        nonlocal total
        b=stream.read(n);total+=len(b);counts["expanded_bytes_read"]=total
        need(total<=MAX_EXPANDED,"EXPANDED_LIMIT")
        if exact:need(len(b)==n,"TRUNCATED_TAR")
        return b
    def padding(n):
        pad=(-n)%512
        if pad:need(not any(take(pad)),"NONZERO_PADDING")
    while True:
        head=take(512)
        if head==b"\0"*512:
            need(not pending,"DANGLING_METADATA")
            need(take(512)==b"\0"*512,"END_BLOCK")
            while True:
                tail=take(1024**2,False)
                if not tail:break
                need(not any(tail),"TRAILING_DATA")
            break
        counts["last_type_hex"]=head[156:157].hex()
        m=tarfile.TarInfo.frombuf(head,"utf-8","strict")
        members+=1;counts["headers"]=members;need(members<=MAX_MEMBERS,"MEMBER_LIMIT")
        if m.type in (tarfile.XHDTYPE,tarfile.XGLTYPE,tarfile.GNUTYPE_LONGNAME):
            need(0<m.size<=MAX_META,"METADATA_LIMIT")
            raw=take(m.size);padding(m.size)
            if m.type==tarfile.GNUTYPE_LONGNAME:
                need("path" not in pending and raw.endswith(b"\0") and b"\0" not in raw[:-1],"GNU_NAME")
                pending["path"]=raw[:-1].decode("utf-8","strict")
            else:
                extra=parse_pax(raw,m.type==tarfile.XGLTYPE)
                if m.type==tarfile.XHDTYPE:
                    need(not set(extra)&set(pending),"DUPLICATE_METADATA")
                    pending.update(extra)
            counts["extended_headers"]=counts.get("extended_headers",0)+1
            continue
        need(m.type in (tarfile.REGTYPE,tarfile.AREGTYPE,tarfile.DIRTYPE),"UNSUPPORTED_MEMBER_TYPE")
        name=pending.get("path",m.name)
        size=int(pending.get("size",m.size));pending={}
        need(size==m.size,"PAX_SIZE_OVERRIDE")
        need(name and not name.startswith("/") and "\\" not in name and not any(ord(c)<32 or ord(c)==127 for c in name) and len(name)<=1024,"UNSAFE_PATH")
        p=PurePosixPath(name);need(".." not in p.parts,"TRAVERSAL")
        key=str(p)
        if key==".":
            need(m.isdir() and size==0 and not root_seen,"ROOT_MEMBER")
            root_seen=True;continue
        need(key not in seen,"DUPLICATE_PATH")
        anc=[str(a) for a in p.parents if str(a)!="."]
        need(all(seen.get(a)!="file" for a in anc),"FILE_PARENT_CONFLICT")
        need(m.isdir() or key not in parents,"FILE_DIRECTORY_CONFLICT")
        parents.update(anc);seen[key]="dir" if m.isdir() else "file"
        need(0<=size<=MAX_MEMBER,"MEMBER_SIZE_LIMIT")
        if m.isdir():need(size==0,"DIRECTORY_PAYLOAD")
        else:
            files+=1
            if p.suffix.lower() in (".jpg",".jpeg",".png",".webp",".bmp",".tif",".tiff"):
                images+=1;image_bytes+=size
        left=size
        while left:
            n=min(left,4*1024**2);take(n);left-=n
        padding(size)
    return dict(members=members,regular_files=files,image_extension_candidates=images,image_candidate_bytes=image_bytes,expanded_bytes=total,extended_headers=counts.get("extended_headers",0))
def fixtures():
    def make(spec,fmt):
        buf=io.BytesIO()
        with tarfile.open(fileobj=buf,mode="w",format=fmt) as a:
            for name,kind in spec:
                m=tarfile.TarInfo(name);m.type=kind
                if kind==tarfile.REGTYPE:m.size=3;a.addfile(m,io.BytesIO(b"abc"))
                else:a.addfile(m)
        return buf.getvalue()
    long="photos/"+"a"*120+".jpg"
    n=0
    for fmt in (tarfile.USTAR_FORMAT,tarfile.PAX_FORMAT,tarfile.GNU_FORMAT):
        name="photo.jpg" if fmt==tarfile.USTAR_FORMAT else long
        need(scan(io.BytesIO(make([(name,tarfile.REGTYPE)],fmt)),{})["image_extension_candidates"]==1,"FIXTURE_VALID");n+=1
    for spec in ([("../x",tarfile.REGTYPE)],[("/x",tarfile.REGTYPE)],[("a",tarfile.SYMTYPE)],[("x",tarfile.REGTYPE),("./x",tarfile.REGTYPE)],[("x",tarfile.REGTYPE),("x/y",tarfile.REGTYPE)],[("x/y",tarfile.REGTYPE),("x",tarfile.REGTYPE)]):
        try:scan(io.BytesIO(make(spec,tarfile.USTAR_FORMAT)),{})
        except AuditError:n+=1
        else:raise AuditError("FIXTURE_UNSAFE_ACCEPTED")
    for raw in (b"\0"*512,make([("a",tarfile.REGTYPE)],tarfile.USTAR_FORMAT)[:1536]):
        try:scan(io.BytesIO(raw),{})
        except AuditError:n+=1
        else:raise AuditError("FIXTURE_TRUNCATION_ACCEPTED")
    return n
def worker():
    stage="preflight";result={};counts={}
    with (JOB/"worker.lock").open("a") as own,(R/"archive-verify-v1"/"worker.lock").open("rb") as prior,(OUT/"writer.lock").open("rb") as lock:
        fcntl.flock(own,fcntl.LOCK_EX|fcntl.LOCK_NB);fcntl.flock(prior,fcntl.LOCK_EX|fcntl.LOCK_NB);fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        try:
            need(dt.datetime.now(dt.timezone.utc)+dt.timedelta(seconds=HARD_SECONDS)<t.DEADLINE,"DEADLINE")
            prev=read_json(R/"archive-verify-v1"/"status.json")
            need(prev.get("archive_sha256")==SHA and prev.get("publisher_md5_verified") is True and prev.get("publisher_crc32c_verified") is True and prev.get("stage")=="structure","PRIOR_EVIDENCE")
            part=OUT/(NAME+".part");need(not part.is_symlink() and part.stat().st_size==SIZE,"ARCHIVE_LENGTH")
            stage="fixtures";result["fixture_checks"]=fixtures()
            publish("RUNNING",committed_bytes=SIZE,fixture_checks=result["fixture_checks"])
            stage="sha256";h=hashlib.sha256()
            with part.open("rb") as f:
                for raw in iter(lambda:f.read(8*1024**2),b""):h.update(raw)
            need(h.hexdigest()==SHA,"ARCHIVE_HASH_CHANGED")
            result.update(committed_bytes=SIZE,archive_sha256=SHA,publisher_checksum_verified=True,publisher_md5_verified=True,publisher_crc32c_verified=True)
            stage="structure"
            with gzip.open(part,"rb") as f:result.update(scan(f,counts))
            free=shutil.disk_usage(OUT).free
            result.update(structure_verified=True,gzip_stream_verified=True,extraction_space_available_bytes=free,extraction_space_with_reserve=free>=result["expanded_bytes"]+int(8.5*1024**3))
            publish("VERIFIED_QUARANTINE",**result);return 0
        except Exception as e:
            result.update(stage=stage,error_type=type(e).__name__,reason=str(e) if isinstance(e,AuditError) and re.fullmatch(r"[A-Z_]{1,60}",str(e)) else "FORMAT_OR_RUNTIME_ERROR",diagnostic_counts=counts)
            publish("AUDIT_BLOCKED",**result);return 75
def launch():
    need(os.getuid()!=0 and dt.datetime.now(dt.timezone.utc)+dt.timedelta(seconds=HARD_SECONDS+180)<t.DEADLINE,"SCOPE")
    JOB.mkdir(mode=0o700);shutil.copyfile(__file__,JOB/"worker.py")
    with (JOB/"worker.log").open("xb") as log:
        proc=subprocess.Popen(["/usr/bin/timeout","--kill-after=5",str(HARD_SECONDS),sys.executable,str(JOB/"worker.py"),"--worker"],cwd=str(JOB),stdin=subprocess.DEVNULL,stdout=log,stderr=log,start_new_session=True,close_fds=True)
    time.sleep(2);need(proc.poll() is None,"WORKER_EXITED");print("STRUCTURE_AUDIT_LAUNCHED_NOT_COMPLETED")
if __name__=="__main__":sys.exit(worker() if sys.argv[1:]==["--worker"] else launch())
