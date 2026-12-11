"""Read-only quarantine manifest and image-object verification, local catalog only."""
import datetime as dt, fcntl, gzip, hashlib, io, json, os, re, shutil, subprocess, sys, tarfile, tempfile, time
from pathlib import Path, PurePosixPath
R=Path.home()/".albumist-oci"
OUT=R/"public-corpus"/"master30k_crowdsource_bulk"
JOB=R/"archive-groups-v1"
NAME="extended-crowdsourced-images-0.tar.gz"
SIZE=6445457585
SHA="007fee21b120030672586b4165ad0d3b85f3fec14c3a8042446cc54bc557b501"
MAX_EXPANDED=40*1024**3
MAX_MEMBERS=250000
MAX_MEMBER=128*1024**2
MAX_META=65536
HARD_SECONDS=900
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
    out=dict(schema="albumist-archive-groups-v1",status=status,utc=dt.datetime.now(dt.timezone.utc).isoformat(),archive_size_bytes=SIZE,admitted_images=0,model_tests_authorized=False,**details)
    p=JOB/"status.tmp";p.write_text(json.dumps(out,sort_keys=True)+"\n");os.replace(p,JOB/"status.json")
    with tempfile.TemporaryDirectory(prefix="archive-structure-report-",dir=str(R)) as tmp:
        repo=Path(tmp)/"repo";r=porcelain.clone(t.REMOTE,str(repo),branch="main",ssh_command=t.SSH);r.close()
        dest=repo/"oracle-corpus-groups-v1.json";need(not dest.is_symlink(),"REPORT_PATH")
        dest.write_text(json.dumps(out,sort_keys=True,indent=2)+"\n")
        porcelain.add(str(repo),paths=[str(dest)])
        ident=b"Albumist Oracle Master <oracle-master@users.noreply.github.com>"
        commit=porcelain.commit(str(repo),message=b"Private photo catalog verification aggregate evidence",author=ident,committer=ident)
        ref=("refs/heads/oracle-corpus-groups-v1-"+("started" if status=="RUNNING" else "terminal")).encode()
        porcelain.push(str(repo),t.REMOTE,refspecs=[t.BRANCH+b":"+ref],ssh_command=t.SSH)
        client,path=get_transport_and_path(t.REMOTE,ssh_command=t.SSH)
        need(client.get_refs(path).get(ref)==commit,"REPORT_READBACK")


import csv, collections, itertools
EX=R/"archive-extract-v1"
DEC=R/"archive-decode-v1"
REF=R/"archive-reference-v1"
PINS={"manifest": "39bcb618dc2310bb87d167872a176258a96ca9c01b4bd48071f08bb7dcbf0a6d", "decode":"18aa73e4638ff859a12d63912ea855d61dec171e324bf4b835eb296f2133d55d","references":"6d7a1318029650236936a23aa2bcb154f227d95af4d1bf231d0def0af4b509a6","ids":"74d9317588f53f6389930bf9d18cf4b75d0ed149e556dc03525ecb046d39a6a5","classes":"6301d51a91632a2199060d3a0c8cd70904c95863f6867a5a7c4d24a031ee4062","labels":"0bda48baadeacf6e89755287707d03147d0c4e635cc3dc6bfa2dbd3221c644fb"}
def digest(p):
    h=hashlib.sha256()
    with p.open("rb") as f:
        for b in iter(lambda:f.read(1024**2),b""):h.update(b)
    return h.hexdigest()
def pinned(p,key):
    need(p.is_file() and not p.is_symlink() and p.stat().st_size<=256*1024**2 and digest(p)==PINS[key],"INPUT_PIN")
    return p
def rows(p,cap):
    with p.open("rb") as f:
        for i,line in enumerate(f):
            need(i<cap and len(line)<=8192,"ROW_BOUND")
            yield json.loads(line)
def validsha(s):return isinstance(s,str) and re.fullmatch(r"[a-f0-9]{64}",s) is not None
class Union:
    def __init__(self,n):self.parent=list(range(n));self.size=[1]*n
    def root(self,a):
        while self.parent[a]!=a:
            self.parent[a]=self.parent[self.parent[a]];a=self.parent[a]
        return a
    def join(self,a,b):
        a,b=self.root(a),self.root(b)
        if a==b:return
        if self.size[a]<self.size[b] or (self.size[a]==self.size[b] and a>b):a,b=b,a
        self.parent[b]=a;self.size[a]+=self.size[b]
def splitbits(x):
    # Five disjoint blocks. Any two 64-bit values at Hamming distance <=4
    # must share at least one full block. Candidate screening, NOT a truth label.
    return tuple((x>>shift)&((1<<width)-1) for shift,width in ((0,13),(13,13),(26,13),(39,13),(52,12)))
def group_hashes(values,uf,cap=80_000_000):
    bins=[{} for _ in range(5)];compared=edges=0
    # collapse equal perceptual fingerprints before pair screening
    representatives={}
    for i,x in enumerate(values):
        if x in representatives:uf.join(i,representatives[x]);edges+=1
        else:representatives[x]=i
    for x,i in sorted(representatives.items()):
        parts=splitbits(x);candidates=set()
        for b,p in zip(bins,parts):candidates.update(b.get(p,()))
        compared+=len(candidates);need(compared<=cap,"PAIR_LIMIT")
        for y in candidates:
            if bin(x^y).count('1')<=4:uf.join(i,representatives[y]);edges+=1
        for b,p in zip(bins,parts):b.setdefault(p,[]).append(x)
    return compared,edges,len(representatives)
def fixtures():
    vals=[0,1,15,31,0xffffffffffffffff,0xfffffffffffffff0,0]
    u=Union(len(vals));comp,edges,distinct=group_hashes(vals,u,100)
    need(u.root(0)==u.root(6)==u.root(3) and u.root(4)==u.root(5) and u.root(0)!=u.root(4),"GROUP_FIXTURE")
    for x in (0,0x13572468abcdef01):
        for shifts in ((0,13,26,39),(12,25,38,63),(1,3,7,9)):
            y=x
            for b in shifts:y^=1<<b
            need(bin(x^y).count('1')==4 and any(a==b for a,b in zip(splitbits(x),splitbits(y))),"BLOCK_FIXTURE")
    return 7
def worker():
    stage="preflight";result={}
    with (JOB/"worker.lock").open("a") as own:
        fcntl.flock(own,fcntl.LOCK_EX|fcntl.LOCK_NB)
        try:
            need(dt.datetime.now(dt.timezone.utc)+dt.timedelta(seconds=HARD_SECONDS)<t.DEADLINE,"DEADLINE")
            os.umask(0o077);need(shutil.disk_usage(JOB).free>=11*1024**3,"DISK_RESERVE")
            a=read_json(DEC/"status.json");b=read_json(REF/"status.json")
            need(a.get("status")=="DECODE_VERIFIED" and a.get("decoded_ok")==31902 and b.get("status")=="REFERENCE_CANDIDATES_JOINED" and b.get("unique_matched_objects")==31902,"PRIOR_EVIDENCE")
            paths={"manifest":EX/"manifest.jsonl","decode":DEC/"decoded.jsonl","references":REF/"reference-candidates.jsonl","ids":REF/"ids.csv","classes":REF/"classes.csv","labels":REF/"labels.csv"}
            for k,p in paths.items():pinned(p,k)
            result["fixture_checks"]=fixtures();publish("RUNNING",**result)
            stage="group"
            records={}
            for r in rows(paths["decode"],31902):
                k=r["sha256"];need(validsha(k) and k not in records and r.get("technical_state")=="DECODE_OK" and r.get("admitted") is False and re.fullmatch(r"[a-f0-9]{16}",r.get("dhash64","")) is not None,"DECODER_ROW")
                records[k]=r
            need(len(records)==31902,"DECODE_COUNT")
            hashes=sorted(records);idx={s:i for i,s in enumerate(hashes)};uf=Union(len(hashes))
            idmap={};members=0
            for r in rows(paths["manifest"],31946):
                sha=r["sha256"];key=PurePosixPath(r["source_member"]).stem
                need(sha in idx and key not in idmap,"MANIFEST_JOIN");idmap[key]=sha;members+=1
            need(members==31946,"MANIFEST_COUNT")
            compared,edges,distinct=group_hashes([int(records[s]["dhash64"],16) for s in hashes],uf)
            # If publisher provides explicit stable contributor/profile IDs, group by those.
            # Do not infer identity from photos, free text names, URLs or labels.
            csv.field_size_limit(1024*1024)
            fields=("AuthorProfileURL","ContributorID","ContributorId","PhotographerID","PhotographerId")
            seen_id=set();contributors={};grouped_objects=set();available=[]
            with paths["ids"].open(encoding="utf-8-sig",newline="") as g:
                reader=csv.DictReader(g);need("ImageID" in (reader.fieldnames or []),"ID_SCHEMA")
                available=[k for k in fields if k in reader.fieldnames]
                for i,row in enumerate(reader):
                    need(i<1_000_000,"ID_BOUND")
                    key=row["ImageID"]
                    if key not in idmap:continue
                    seen_id.add(key);pos=idx[idmap[key]]
                    for field in available:
                        value=(row.get(field) or "").strip()
                        if not value or len(value)>1024 or value.lower() in ("unknown","none","null","n/a","anonymous"):continue
                        local=(field,value)
                        if local in contributors:uf.join(pos,contributors[local])
                        else:contributors[local]=pos
                        grouped_objects.add(pos)
            need(len(seen_id)==31946,"ID_MATCH")
            clusters=collections.defaultdict(list)
            for i,s in enumerate(hashes):clusters[uf.root(i)].append(s)
            # Predeclare deterministic group split by a fixed salt. Provisional only:
            # no independent-source holdout or proof of photographer independence.
            split_counts=collections.Counter();group_counts=collections.Counter();by_hash={}
            outpath=JOB/"grouped-provisional.jsonl.partial"
            with outpath.open("xb") as out:
                for members in sorted(clusters.values(),key=lambda g:g[0]):
                    gid=hashlib.sha256(("albumist-group-v1:"+":".join(members)).encode()).hexdigest()
                    r=int(hashlib.sha256(("albumist-fixed-split-v1:"+gid).encode()).hexdigest()[:16],16)%100
                    split="dev" if r<50 else "validation" if r<70 else "holdout_provisional"
                    group_counts[split]+=1;split_counts[split]+=len(members)
                    for h in members:
                        by_hash[h]=split
                        out.write((json.dumps({"sha256":h,"group":gid,"split":split,"admitted":False},sort_keys=True)+"\n").encode())
                out.flush();os.fsync(out.fileno())
            need(sum(split_counts.values())==31902 and len(by_hash)==31902 and all(split_counts[s]>0 for s in ("dev","validation","holdout_provisional")),"SPLIT_COUNT")
            result.update(verified_unique_objects=31902,perceptual_distinct_fingerprints=distinct,screened_candidate_pairs=compared,perceptual_group_edges=edges,provisional_groups=len(clusters),largest_group=max(map(len,clusters.values())),contributor_fields_available=available,objects_with_contributor_key=len(grouped_objects),split_image_counts=dict(split_counts),split_group_counts=dict(group_counts),independent_source_holdout_verified=False)
            stage="labels"
            # Check known positive/negative labels separately. Do not invent negatives for missing labels.
            # Only development labels inspected for class coverage. Validation/holdout labels not scored.
            counts=collections.Counter();dev_classes=set();dev_positive=collections.Counter();dev_negative=collections.Counter();dev_seen=set()
            for r in rows(paths["references"],100000):
                sha=r["sha256"];mid=r["label"];votes=r["votes"]
                need(sha in by_hash and re.fullmatch(r"/[mg]/[A-Za-z0-9_]+",mid) and votes in ([0],[1],[0,1]),"REFERENCE_ROW")
                if by_hash[sha]!="dev":continue
                need((sha,mid) not in dev_seen,"DUPLICATE_REFERENCE");dev_seen.add((sha,mid))
                if votes==[0,1]:counts["conflict"]+=1;continue
                counts["positive" if votes==[1] else "negative"]+=1
                dev_classes.add(mid)
                (dev_positive if votes==[1] else dev_negative)[mid]+=1
            result.update(dev_known_label_counts=dict(counts),dev_classes=len(dev_classes),dev_classes_with_both_signs=len(set(dev_positive)&set(dev_negative)),holdout_scored=False,reference_and_split_pending=True)
            result["provisional_group_sha256"]=digest(outpath);outpath.chmod(0o400);os.rename(outpath,JOB/"grouped-provisional.jsonl")
            publish("PROVISIONAL_GROUPS_VERIFIED",**result);return 0
        except Exception as e:
            result.update(stage=stage,error_type=type(e).__name__,reason=str(e) if isinstance(e,AuditError) and re.fullmatch(r"[A-Z_]{1,60}",str(e)) else "FORMAT_OR_RUNTIME_ERROR")
            publish("GROUPS_BLOCKED",**result);return 75
def launch():
    need(os.getuid()!=0 and dt.datetime.now(dt.timezone.utc)+dt.timedelta(seconds=HARD_SECONDS+180)<t.DEADLINE,"SCOPE")
    JOB.mkdir(mode=0o700);shutil.copyfile(__file__,JOB/"worker.py")
    with (JOB/"worker.log").open("xb") as log:
        proc=subprocess.Popen(["/usr/bin/timeout","--kill-after=5",str(HARD_SECONDS),sys.executable,str(JOB/"worker.py"),"--worker"],cwd=str(JOB),stdin=subprocess.DEVNULL,stdout=log,stderr=log,start_new_session=True,close_fds=True)
    time.sleep(2);need(proc.poll() is None,"WORKER_EXITED");print("GROUP_SCREEN_LAUNCHED_NOT_COMPLETED")
if __name__=="__main__":sys.exit(worker() if sys.argv[1:]==["--worker"] else launch())
