"""Localize cross-split candidate edges and rebuild conservative devval candidate references."""
import datetime as dt, fcntl, gzip, hashlib, io, json, os, re, shutil, subprocess, sys, tarfile, tempfile, time
from pathlib import Path, PurePosixPath
R=Path.home()/".albumist-oci"
OUT=R/"public-corpus"/"master30k_crowdsource_bulk"
JOB=R/"t03-cross-split-review-v1"
NAME="extended-crowdsourced-images-0.tar.gz"
SIZE=6445457585
SHA="007fee21b120030672586b4165ad0d3b85f3fec14c3a8042446cc54bc557b501"
MAX_EXPANDED=40*1024**3
MAX_MEMBERS=250000
MAX_MEMBER=128*1024**2
MAX_META=65536
HARD_SECONDS=1500
sys.path.insert(0,str(R))
if sys.argv[1:]!=["--compare"]:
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
    out=dict(schema="albumist-t03-cross-split-review-v1",status=status,utc=dt.datetime.now(dt.timezone.utc).isoformat(),archive_size_bytes=SIZE,admitted_images=0,model_tests_authorized=False,**details)
    p=JOB/"status.tmp";p.write_text(json.dumps(out,sort_keys=True)+"\n");os.replace(p,JOB/"status.json")
    with tempfile.TemporaryDirectory(prefix="archive-structure-report-",dir=str(R)) as tmp:
        repo=Path(tmp)/"repo";r=porcelain.clone(t.REMOTE,str(repo),branch="main",ssh_command=t.SSH);r.close()
        dest=repo/"oracle-t03-cross-split-review-v1.json";need(not dest.is_symlink(),"REPORT_PATH")
        dest.write_text(json.dumps(out,sort_keys=True,indent=2)+"\n")
        porcelain.add(str(repo),paths=[str(dest)])
        ident=b"Albumist Oracle Master <oracle-master@users.noreply.github.com>"
        commit=porcelain.commit(str(repo),message=b"Private cross-split review and retained candidate aggregate evidence",author=ident,committer=ident)
        ref=("refs/heads/oracle-t03-cross-split-review-v1-"+("started" if status=="RUNNING" else "terminal")).encode()
        porcelain.push(str(repo),t.REMOTE,refspecs=[t.BRANCH+b":"+ref],ssh_command=t.SSH)
        client,path=get_transport_and_path(t.REMOTE,ssh_command=t.SSH)
        need(client.get_refs(path).get(ref)==commit,"REPORT_READBACK")



EX=R/"archive-extract-v1"
DEC=R/"archive-decode-v1"
GROUP=R/"archive-groups-v1"
DEC_SHA="18aa73e4638ff859a12d63912ea855d61dec171e324bf4b835eb296f2133d55d"
# Predeclared development-only technical regression, not an Albumist model arm.
# Choose one deterministic real file per provisional dev group; max 512 groups.
# Expected truth: unchanged previously decoded JPEG valid; deterministic
# signature damage and 50% truncation invalid. Preserve failed arms.
def digest(p):
    h=hashlib.sha256()
    with p.open("rb") as f:
        for b in iter(lambda:f.read(1024**2),b""):h.update(b)
    return h.hexdigest()
def compare():
    import csv,collections
    gp=GROUP/"grouped-provisional.jsonl";dc=DEC/"decoded.jsonl";previous=R/"t03-credit-phash-group-audit-v1"/"conservative-groups.jsonl";rp=R/"archive-reference-v1"/"reference-candidates.jsonl";cp=R/"archive-reference-v1"/"classes.csv"
    pins={gp:"9ddb9b5f25c8c4cde209d32b5fb14c702844838ce0c86f040906d00654f12cda",dc:DEC_SHA,previous:"f1a6900534286789729ac4e927f4be17ed57fdeabe9184586faaf12ec4b63b0d",rp:"6d7a1318029650236936a23aa2bcb154f227d95af4d1bf231d0def0af4b509a6",cp:"6301d51a91632a2199060d3a0c8cd70904c95863f6867a5a7c4d24a031ee4062"}
    need(all(p.is_file() and not p.is_symlink() and digest(p)==sha for p,sha in pins.items()),"INPUT_PINS")
    hmap={};dh={};ph={}
    for line in gp.open("rb"):
        x=json.loads(line);h=x["sha256"];need(h not in hmap and x["admitted"] is False,"GROUP_ROW");hmap[h]=(x["group"],x["split"])
    for line in dc.open("rb"):
        x=json.loads(line);h=x["sha256"];need(h in hmap and h not in dh and x["technical_state"]=="DECODE_OK","DECODE_ROW");dh[h]=int(x["dhash64"],16)
    for line in previous.open("rb"):
        x=json.loads(line);h=x["sha256"];need(h in hmap and h not in ph and x["original_split"]==hmap[h][1] and x["admitted"] is False,"PHASH_ROW")
        ph[h]=int(x["phash63"],16)
    need(len(hmap)==len(dh)==len(ph)==31902,"COUNTS")
    keys=sorted(hmap);ix={h:i for i,h in enumerate(keys)};parent=list(range(len(keys)));sz=[1]*len(keys)
    def root(i):
        while parent[i]!=i:parent[i]=parent[parent[i]];i=parent[i]
        return i
    def union(a,b):
        a,b=root(a),root(b)
        if a==b:return
        if sz[a]<sz[b]:a,b=b,a
        parent[b]=a;sz[a]+=sz[b]
    # Original dHash groups already exist, reconstruct the union using pHash
    # direct edges and record exact cross-split edge endpoints locally.
    prior={}
    for h,(g,s) in hmap.items():union(ix[h],prior.setdefault(g,ix[h]))
    bins=[{} for _ in range(5)];comp=0;direct=[]
    def blocks(v):
        return tuple((v>>s)&((1<<w)-1) for s,w in ((0,13),(13,13),(26,13),(39,12),(51,12)))
    for i,h in enumerate(keys):
        v=ph[h];parts=blocks(v);cands=set()
        for b,p in zip(bins,parts):cands.update(b.get(p,()))
        comp+=len(cands);need(comp<=30_000_000,"PAIR_LIMIT")
        for j in cands:
            k=keys[j];pd=(v^ph[k]).bit_count()
            if pd<=4:
                union(i,j)
                if hmap[h][1]!=hmap[k][1]:direct.append((h,k,pd,(dh[h]^dh[k]).bit_count()))
        for b,p in zip(bins,parts):b.setdefault(p,[]).append(i)
    components=collections.defaultdict(list)
    for h in keys:components[root(ix[h])].append(h)
    cross={k:hs for k,hs in components.items() if len({hmap[h][1] for h in hs})>1}
    quarantined={h for hs in cross.values() for h in hs}
    need(len(cross)==18 and len(quarantined)==712,"PRIOR_ABLATION_REPRODUCTION")
    # Cross-edge endpoints vs indirectly implicated images: not a duplicate verdict.
    ep={h for h,k,p,d in direct}|{k for h,k,p,d in direct}
    need(ep<=quarantined,"EDGE_ENDPOINTS")
    edgefile=JOB/"cross-split-edge-review.jsonl.partial";review=collections.Counter();dists=collections.Counter()
    with edgefile.open("xb") as f:
        for h,k,p,d in sorted(direct):
            s1,s2=hmap[h][1],hmap[k][1];review["holdout_connected_direct_edges" if "holdout_provisional" in (s1,s2) else "dev_validation_direct_edges"]+=1
            dists[str(p)]+=1
            f.write((json.dumps({"left":h,"right":k,"left_split":s1,"right_split":s2,"phash_distance":p,"dhash_distance":d,"review_state":"PENDING_INDEPENDENT_DUPLICATE_ADJUDICATION"},sort_keys=True)+"\n").encode())
        f.flush();os.fsync(f.fileno())
    # No holdout pixels or labels inspected. Preserve existing splits and build
    # a smaller conservative candidate development/validation gallery from all
    # non-cross-split components, without treating author strings as unique IDs.
    proposed={};rows=collections.Counter();groups=collections.Counter();excluded=collections.Counter()
    out=JOB/"retained-devval-candidates.jsonl.partial"
    with out.open("xb") as f:
        for k,hs in sorted(components.items(),key=lambda z:z[1][0]):
            if k in cross:
                for h in hs:excluded[hmap[h][1]]+=1
                continue
            s=hmap[hs[0]][1]
            if s=="holdout_provisional":continue
            g=hashlib.sha256(("albumist-either-hash-review-v1:"+":".join(hs)).encode()).hexdigest();groups[s]+=1;rows[s]+=len(hs)
            for h in hs:
                proposed[h]=(g,s)
                f.write((json.dumps({"sha256":h,"group":g,"original_split":s,"proposed_split":s,"credit_risk_review":"pending","admitted":False},sort_keys=True)+"\n").encode())
        f.flush();os.fsync(f.fileno())
    need(sum(rows.values())+excluded["dev"]+excluded["validation"]==22523,"DEVVAL_COUNTS")
    names={}
    with cp.open(encoding="utf-8-sig",newline="") as f:
        for m,n in csv.reader(f):names[m]=n.strip()
    aliases=collections.Counter(n.casefold() for n in names.values());refs=collections.defaultdict(list);support=collections.defaultdict(set)
    for line in rp.open("rb"):
        x=json.loads(line);h=x["sha256"]
        if h not in proposed:continue
        g,s=proposed[h];v=x["votes"];m=x["label"]
        if m not in names or v not in ([0],[1]):continue
        support[(m,s,v[0])].add(g);refs[(m,s,v[0])].append(h)
    clean={};conf=collections.Counter()
    for m in names:
        for s in ("dev","validation"):
            overlap=support[(m,s,0)]&support[(m,s,1)];conf[s]+=len(overlap)
            for v in (0,1):clean[(m,s,v)]=support[(m,s,v)]-overlap
    supported=[m for m,n in names.items() if aliases[n.casefold()]==1 and all(len(clean[(m,s,v)])>=5 for s in ("dev","validation") for v in (0,1))]
    rf=JOB/"retained-devval-reference-candidates.jsonl.partial";included=collections.Counter()
    with rf.open("xb") as f:
        for m in sorted(supported):
            for s in ("dev","validation"):
                pos=sorted(h for h in refs[(m,s,1)] if proposed[h][0] in clean[(m,s,1)])
                neg=sorted(h for h in refs[(m,s,0)] if proposed[h][0] in clean[(m,s,0)])
                need(not set(pos)&set(neg),"LABEL_OVERLAP")
                f.write((json.dumps({"concept_id":m,"concept_name":names[m],"split":s,"positive":pos,"negative":neg,"reference_state":"PENDING_INDEPENDENT_REVIEW","admitted":False},sort_keys=True)+"\n").encode())
                included[s+"_positive"]+=len(pos);included[s+"_negative"]+=len(neg)
        f.flush();os.fsync(f.fileno())
    pinsout={}
    for p,n in ((edgefile,"cross-split-edge-review.jsonl"),(out,"retained-devval-candidates.jsonl"),(rf,"retained-devval-reference-candidates.jsonl")):
        pinsout[n]=digest(p);p.chmod(0o400);os.rename(p,JOB/n)
    print(json.dumps({"objects_processed":len(keys),"tested_real_dev_images":0,"cross_split_component_rows":len(quarantined),"cross_split_components":len(cross),"direct_cross_split_edges":len(direct),"direct_cross_split_endpoint_rows":len(ep),"indirectly_implicated_rows":len(quarantined-ep),"direct_edge_slices":dict(review),"phash_distance_counts":dict(dists),"largest_cross_component":max(map(len,cross.values())),"excluded_by_original_split":dict(excluded),"retained_devval_rows":dict(rows),"retained_devval_groups":dict(groups),"supported_provisional_classes":len(supported),"gallery_count":2*len(supported),"included_labels":dict(included),"conflicting_label_groups":dict(conf),"manifest_pins":pinsout,"holdout_used":False,"scientific_release":False,"scope":"Localize direct cross-split perceptual edges and preserve original split; retain non-overlap devval candidate galleries with credit/privacy/independent references pending. No new scientific admission, no pixel or holdout label review."},sort_keys=True))
def worker():
    stage="preflight";result={}
    with (JOB/"worker.lock").open("a") as own:
        fcntl.flock(own,fcntl.LOCK_EX|fcntl.LOCK_NB)
        try:
            need(dt.datetime.now(dt.timezone.utc)+dt.timedelta(seconds=HARD_SECONDS)<t.DEADLINE,"DEADLINE")
            os.umask(0o077)
            need(shutil.disk_usage(JOB).free>=11*1024**3,"DISK_RESERVE")
            need(read_json(DEC/"status.json").get("status")=="DECODE_VERIFIED","DECODE_STATE")
            need(read_json(GROUP/"status.json").get("status")=="PROVISIONAL_GROUPS_VERIFIED","GROUP_STATE")
            py=DEC/"venv"/"bin"/"python";need(py.is_file(),"RUNTIME")
            publish("RUNNING");stage="comparison"
            env={k:os.environ[k] for k in ("PATH","HOME","LANG","LC_ALL") if k in os.environ};env["PYTHONNOUSERSITE"]="1"
            p=subprocess.run([str(py),str(JOB/"worker.py"),"--compare"],cwd=str(JOB),env=env,capture_output=True,text=True,timeout=HARD_SECONDS-90)
            need(p.returncode==0 and len(p.stdout)<8192,"COMPARISON_PROCESS")
            result=json.loads(p.stdout)
            need(result.get("objects_processed",0)==31902 and result.get("holdout_used") is False,"RECEIPT")
            publish("T03_CROSS_SPLIT_REVIEW_VERIFIED",**result);return 0
        except Exception as e:
            result.update(stage=stage,error_type=type(e).__name__,reason=str(e) if isinstance(e,AuditError) and re.fullmatch(r"[A-Z_]{1,60}",str(e)) else "FORMAT_OR_RUNTIME_ERROR")
            publish("T03_CROSS_SPLIT_REVIEW_BLOCKED",**result);return 75
def launch():
    need(os.getuid()!=0 and dt.datetime.now(dt.timezone.utc)+dt.timedelta(seconds=HARD_SECONDS+180)<t.DEADLINE,"SCOPE")
    JOB.mkdir(mode=0o700);shutil.copyfile(__file__,JOB/"worker.py")
    with (JOB/"worker.log").open("xb") as log:
        proc=subprocess.Popen(["/usr/bin/timeout","--kill-after=5",str(HARD_SECONDS),sys.executable,str(JOB/"worker.py"),"--worker"],cwd=str(JOB),stdin=subprocess.DEVNULL,stdout=log,stderr=log,start_new_session=True,close_fds=True)
    time.sleep(2);need(proc.poll() is None,"WORKER_EXITED");print("T03_CROSS_SPLIT_REVIEW_LAUNCHED_NOT_COMPLETED")
if __name__=="__main__":
    if sys.argv[1:]==["--compare"]:compare()
    else:sys.exit(worker() if sys.argv[1:]==["--worker"] else launch())
