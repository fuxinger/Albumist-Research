"""Bounded local quarantine extraction of structurally and publisher verified archive. No image admission, inference, or redistribution."""
import datetime as dt, fcntl, gzip, hashlib, io, json, os, re, shutil, subprocess, sys, tarfile, tempfile, time
from pathlib import Path, PurePosixPath
R=Path.home()/".albumist-oci"
OUT=R/"public-corpus"/"master30k_crowdsource_bulk"
JOB=R/"archive-extract-v1"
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
    out=dict(schema="albumist-archive-extract-v1",status=status,utc=dt.datetime.now(dt.timezone.utc).isoformat(),archive_size_bytes=SIZE,admitted_images=0,model_tests_authorized=False,**details)
    p=JOB/"status.tmp";p.write_text(json.dumps(out,sort_keys=True)+"\n");os.replace(p,JOB/"status.json")
    with tempfile.TemporaryDirectory(prefix="archive-structure-report-",dir=str(R)) as tmp:
        repo=Path(tmp)/"repo";r=porcelain.clone(t.REMOTE,str(repo),branch="main",ssh_command=t.SSH);r.close()
        dest=repo/"oracle-corpus-extract-v1.json";need(not dest.is_symlink(),"REPORT_PATH")
        dest.write_text(json.dumps(out,sort_keys=True,indent=2)+"\n")
        porcelain.add(str(repo),paths=[str(dest)])
        ident=b"Albumist Oracle Master <oracle-master@users.noreply.github.com>"
        commit=porcelain.commit(str(repo),message=b"Private quarantine extraction aggregate evidence",author=ident,committer=ident)
        ref=("refs/heads/oracle-corpus-extract-v1-"+("started" if status=="RUNNING" else "terminal")).encode()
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
def scan(stream,counts,sink=None):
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
        if sink is not None and not m.isdir():
            sink(key,size,take)
        else:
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
    stage="preflight";result={"extracted_images":0};counts={}
    with (JOB/"worker.lock").open("a") as own,(R/"archive-structure-v2"/"worker.lock").open("rb") as prior,(OUT/"writer.lock").open("rb") as lock:
        fcntl.flock(own,fcntl.LOCK_EX|fcntl.LOCK_NB);fcntl.flock(prior,fcntl.LOCK_EX|fcntl.LOCK_NB);fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        try:
            need(dt.datetime.now(dt.timezone.utc)+dt.timedelta(seconds=HARD_SECONDS)<t.DEADLINE,"DEADLINE")
            os.umask(0o077)
            prev=read_json(R/"archive-structure-v2"/"status.json")
            need(prev.get("status")=="VERIFIED_QUARANTINE" and prev.get("archive_sha256")==SHA and prev.get("publisher_md5_verified") is True and prev.get("publisher_crc32c_verified") is True and prev.get("regular_files")==31946 and prev.get("image_extension_candidates")==31946 and prev.get("expanded_bytes")==6542859776,"PRIOR_EVIDENCE")
            part=OUT/(NAME+".part");need(not part.is_symlink() and part.stat().st_size==SIZE,"ARCHIVE_LENGTH")
            reserve=10*1024**3
            need(shutil.disk_usage(JOB).free>=prev["expanded_bytes"]+reserve+512*1024**2,"DISK_RESERVE")
            stage="fixtures";result["fixture_checks"]=fixtures()
            stage="sha256";h=hashlib.sha256()
            with part.open("rb") as f:
                for raw in iter(lambda:f.read(8*1024**2),b""):h.update(raw)
            need(h.hexdigest()==SHA,"ARCHIVE_HASH_CHANGED")
            result["archive_sha256"]=SHA
            publish("RUNNING",**result)
            stage="extract"
            # Use generated safe names rather than trusting archive paths as filesystem destinations.
            # Original member paths stay in the local private manifest, never in the published receipt.
            store=JOB/"objects";store.mkdir(mode=0o700)
            manifest=JOB/"manifest.jsonl.partial";mh=hashlib.sha256();seen_hash=set();unique=0;written=0;bytes_out=0
            suffixes={".jpg",".jpeg",".png",".webp",".bmp",".tif",".tiff"}
            with manifest.open("xb") as mf:
                def sink(key,size,take):
                    nonlocal unique,written,bytes_out
                    suffix=PurePosixPath(key).suffix.lower()
                    need(suffix in suffixes and size>0,"NON_IMAGE_MEMBER")
                    need(shutil.disk_usage(JOB).free>=reserve+size,"DISK_RESERVE")
                    need(written<31946 and bytes_out+size<=6485642622,"OUTPUT_BOUND")
                    temp=store/("pending-"+str(written))
                    digest=hashlib.sha256();left=size
                    with temp.open("xb") as fo:
                        while left:
                            raw=take(min(left,4*1024**2));fo.write(raw);digest.update(raw);left-=len(raw)
                    sha=digest.hexdigest()
                    bucket=store/sha[:2];bucket.mkdir(mode=0o700,exist_ok=True)
                    dest=bucket/sha
                    if sha in seen_hash:
                        need(dest.is_file() and not dest.is_symlink() and dest.stat().st_size==size,"DUPLICATE_CONFLICT");temp.unlink()
                    else:
                        need(not dest.exists(),"DESTINATION_CONFLICT");os.rename(temp,dest);seen_hash.add(sha);unique+=1
                    row={"source_member":key,"source_archive_sha256":SHA,"sha256":sha,"bytes":size,"suffix":suffix,"object":str(dest.relative_to(JOB)),"rights":"UNREVIEWED","privacy":"UNREVIEWED","reference":"UNREVIEWED","admitted":False}
                    line=(json.dumps(row,sort_keys=True,ensure_ascii=True)+"\n").encode()
                    mf.write(line);mh.update(line);written+=1;bytes_out+=size
                    result["extracted_images"]=written
                with gzip.open(part,"rb") as stream:scan_result=scan(stream,counts,sink)
                mf.flush();os.fsync(mf.fileno())
            need(written==31946 and bytes_out==6485642622 and scan_result["expanded_bytes"]==6542859776,"OUTPUT_COUNT")
            stage="manifest_verify";check=hashlib.sha256()
            with manifest.open("rb") as mf:
                for line in mf:check.update(line)
            need(check.hexdigest()==mh.hexdigest(),"MANIFEST_HASH")
            manifest.chmod(0o400);os.rename(manifest,JOB/"manifest.jsonl")
            result.update(extracted_images=written,unique_exact_hashes=unique,exact_duplicate_members=written-unique,manifest_sha256=mh.hexdigest(),logical_image_bytes=bytes_out,free_after_bytes=shutil.disk_usage(JOB).free,source_terms_reference="https://support.google.com/crowdsource/answer/7680293?hl=en",source_dataset_reference="https://storage.googleapis.com/openimages/web/extended.html",rights_review_pending=True,privacy_review_pending=True,reference_review_pending=True)
            publish("EXTRACTED_QUARANTINE",**result);return 0
        except Exception as e:
            result.update(stage=stage,error_type=type(e).__name__,reason=str(e) if isinstance(e,AuditError) and re.fullmatch(r"[A-Z_]{1,60}",str(e)) else "FORMAT_OR_RUNTIME_ERROR",diagnostic_counts=counts)
            publish("EXTRACTION_BLOCKED",**result);return 75
def launch():
    need(os.getuid()!=0 and dt.datetime.now(dt.timezone.utc)+dt.timedelta(seconds=HARD_SECONDS+180)<t.DEADLINE,"SCOPE")
    JOB.mkdir(mode=0o700);shutil.copyfile(__file__,JOB/"worker.py")
    with (JOB/"worker.log").open("xb") as log:
        proc=subprocess.Popen(["/usr/bin/timeout","--kill-after=5",str(HARD_SECONDS),sys.executable,str(JOB/"worker.py"),"--worker"],cwd=str(JOB),stdin=subprocess.DEVNULL,stdout=log,stderr=log,start_new_session=True,close_fds=True)
    time.sleep(2);need(proc.poll() is None,"WORKER_EXITED");print("QUARANTINE_EXTRACTION_LAUNCHED_NOT_COMPLETED")
if __name__=="__main__":sys.exit(worker() if sys.argv[1:]==["--worker"] else launch())
