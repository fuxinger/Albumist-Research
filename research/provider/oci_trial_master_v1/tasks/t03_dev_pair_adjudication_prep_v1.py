"""Prepare independent dev-only pair review using direct and transitive candidate strata."""
import datetime as dt, fcntl, gzip, hashlib, io, json, os, re, shutil, subprocess, sys, tarfile, tempfile, time
from pathlib import Path, PurePosixPath
R=Path.home()/".albumist-oci"
OUT=R/"public-corpus"/"master30k_crowdsource_bulk"
JOB=R/"t03-dev-pair-adjudication-prep-v1"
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
    out=dict(schema="albumist-t03-dev-pair-adjudication-prep-v1",status=status,utc=dt.datetime.now(dt.timezone.utc).isoformat(),archive_size_bytes=SIZE,admitted_images=0,model_tests_authorized=False,**details)
    p=JOB/"status.tmp";p.write_text(json.dumps(out,sort_keys=True)+"\n");os.replace(p,JOB/"status.json")
    with tempfile.TemporaryDirectory(prefix="archive-structure-report-",dir=str(R)) as tmp:
        repo=Path(tmp)/"repo";r=porcelain.clone(t.REMOTE,str(repo),branch="main",ssh_command=t.SSH);r.close()
        dest=repo/"oracle-t03-dev-pair-adjudication-prep-v1.json";need(not dest.is_symlink(),"REPORT_PATH")
        dest.write_text(json.dumps(out,sort_keys=True,indent=2)+"\n")
        porcelain.add(str(repo),paths=[str(dest)])
        ident=b"Albumist Oracle Master <oracle-master@users.noreply.github.com>"
        commit=porcelain.commit(str(repo),message=b"Private development pair review diagnostic aggregate evidence",author=ident,committer=ident)
        ref=("refs/heads/oracle-t03-dev-pair-adjudication-prep-v1-"+("started" if status=="RUNNING" else "terminal")).encode()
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
    from PIL import Image,ImageOps,ImageFile
    import collections,math,statistics,PIL,warnings
    need(PIL.__version__=="13.0.0","PILLOW_PIN");Image.MAX_IMAGE_PIXELS=60_000_000;ImageFile.LOAD_TRUNCATED_IMAGES=False
    warnings.simplefilter("error",Image.DecompressionBombWarning)
    gp=GROUP/"grouped-provisional.jsonl";dc=DEC/"decoded.jsonl";prev=R/"t03-credit-phash-group-audit-v1"/"conservative-groups.jsonl"
    pins={gp:"9ddb9b5f25c8c4cde209d32b5fb14c702844838ce0c86f040906d00654f12cda",dc:DEC_SHA,prev:"f1a6900534286789729ac4e927f4be17ed57fdeabe9184586faaf12ec4b63b0d"}
    need(all(p.is_file() and not p.is_symlink() and digest(p)==sha for p,sha in pins.items()),"INPUT_PINS")
    hmap={};dh={};ph={}
    for line in gp.open("rb"):
        x=json.loads(line);h=x["sha256"]
        if x["split"]=="dev":need(h not in hmap and x["admitted"] is False,"GROUP_ROW");hmap[h]=x["group"]
    for line in dc.open("rb"):
        x=json.loads(line);h=x["sha256"]
        if h in hmap:need(h not in dh and x["technical_state"]=="DECODE_OK","DECODE_ROW");dh[h]=int(x["dhash64"],16)
    for line in prev.open("rb"):
        x=json.loads(line);h=x["sha256"]
        if h in hmap:need(h not in ph and x["original_split"]=="dev","PHASH_ROW");ph[h]=int(x["phash63"],16)
    need(len(hmap)==len(dh)==len(ph)==16279,"DEV_COUNTS")
    keys=sorted(hmap);n=len(keys)
    # Construct direct dev-only edge inventory without reading holdout pixels/labels.
    def edges(values,widths):
        bins=[{} for _ in widths];count=0;edges=set()
        for i,h in enumerate(keys):
            v=values[h];parts=[];s=0
            for w in widths:parts.append((v>>s)&((1<<w)-1));s+=w
            cand=set()
            for b,p in zip(bins,parts):cand.update(b.get(p,()))
            count+=len(cand);need(count<=30_000_000,"PAIR_BOUND")
            for j in cand:
                if (v^values[keys[j]]).bit_count()<=4:edges.add((keys[j],h))
            for b,p in zip(bins,parts):b.setdefault(p,[]).append(i)
        return edges,count
    ds,dcnt=edges(dh,(13,13,13,13,12));ps,pcnt=edges(ph,(13,13,13,12,12))
    union=ds|ps
    # Compare edge chains to their nonadjacent pairs; no inferred labels.
    adjacency=collections.defaultdict(set)
    for a,b in union:adjacency[a].add(b);adjacency[b].add(a)
    chains=set();chain_candidates=0
    for b in sorted(adjacency):
        neigh=sorted(adjacency[b])
        if len(neigh)>512:neigh=neigh[:512]
        for j,a in enumerate(neigh):
            for c in neigh[j+1:]:
                chain_candidates+=1;need(chain_candidates<=5_000_000,"CHAIN_BOUND")
                if (a,c) not in union:chains.add((a,c))
    # Deterministic independent sample, cap each stratum and avoid a single
    # original dHash group dominating. Sample selection never uses pixel scores.
    strata={"both_hashes":ds&ps,"dhash_only":ds-ps,"phash_only":ps-ds,"transitive_nonedge":chains}
    negatives=set()
    for i,a in enumerate(keys):
        b=keys[(i+7919)%n];pair=tuple(sorted((a,b)))
        if hmap[a]!=hmap[b] and pair not in union:negatives.add(pair)
    strata["different_group_proxy"]=negatives
    def select(pairs,cap=64):
        result=[];used=collections.Counter()
        for a,b in sorted(pairs,key=lambda p:hashlib.sha256(("albumist-dev-pair-review-v1:"+":".join(p)).encode()).hexdigest()):
            g=tuple(sorted((hmap[a],hmap[b])))
            if used[g]>=4:continue
            used[g]+=1;result.append((a,b))
            if len(result)>=cap:break
        return result
    cache={}
    def pixels(h):
        if h not in cache:
            p=EX/"objects"/h[:2]/h;need(p.is_file() and not p.is_symlink() and not p.parent.is_symlink() and digest(p)==h,"OBJECT_PIN")
            with Image.open(p,formats=["JPEG"]) as im:
                im.draft("RGB",(128,128));im=ImageOps.exif_transpose(im).convert("RGB");w,ht=im.size
                a=list(im.resize((32,32),Image.Resampling.LANCZOS).getdata())
            hist=[[0]*16 for _ in range(3)]
            for pix in a:
                for k,v in enumerate(pix):hist[k][v//16]+=1
            cache[h]=(a,hist,w/ht)
        return cache[h]
    def metrics(a,b):
        x,h1,r1=pixels(a);y,h2,r2=pixels(b)
        mse=sum((u-v)**2 for p,q in zip(x,y) for u,v in zip(p,q))/(3072*255**2)
        hist=sum(min(u,v) for p,q in zip(h1,h2) for u,v in zip(p,q))/3072
        return {"normalized_pixel_rmse":math.sqrt(mse),"rgb_histogram_intersection":hist,"aspect_ratio_log_difference":abs(math.log(r1/r2)),"dhash_distance":(dh[a]^dh[b]).bit_count(),"phash_distance":(ph[a]^ph[b]).bit_count()}
    out=JOB/"dev-pair-review-candidates.jsonl.partial";agg={}
    with out.open("xb") as f:
        for name,pairs in strata.items():
            selected=select(pairs);vals=collections.defaultdict(list)
            for a,b in selected:
                m=metrics(a,b)
                for k,v in m.items():vals[k].append(v)
                f.write((json.dumps({"left":a,"right":b,"stratum":name,"metrics":m,"truth":None,"review_status":"PENDING_BLIND_INDEPENDENT_ADJUDICATION"},sort_keys=True)+"\n").encode())
            agg[name]={"candidate_pairs":len(pairs),"review_pairs":len(selected),"median_metrics":{k:statistics.median(v) for k,v in vals.items()},"max_pixel_rmse":max(vals["normalized_pixel_rmse"],default=0)}
        f.flush();os.fsync(f.fileno())
    sha=digest(out);out.chmod(0o400);os.rename(out,JOB/"dev-pair-review-candidates.jsonl")
    print(json.dumps({"objects_processed":len(hmap),"tested_real_dev_images":len(cache),"dhash_candidate_comparisons":dcnt,"phash_candidate_comparisons":pcnt,"chain_candidates":chain_candidates,"review_pair_count":sum(a["review_pairs"] for a in agg.values()),"strata":agg,"pair_manifest_sha256":sha,"holdout_used":False,"scientific_release":False,"scope":"Dev-only direct/indirect hash candidate triage with actual pixel and histogram diagnostics. No duplicate truth, no threshold tuning, no model competition; independent reviewer still required; local private manifest only."},sort_keys=True))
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
            need(result.get("objects_processed",0)==16279 and result.get("holdout_used") is False,"RECEIPT")
            publish("T03_DEV_PAIR_ADJUDICATION_PREP_VERIFIED",**result);return 0
        except Exception as e:
            result.update(stage=stage,error_type=type(e).__name__,reason=str(e) if isinstance(e,AuditError) and re.fullmatch(r"[A-Z_]{1,60}",str(e)) else "FORMAT_OR_RUNTIME_ERROR")
            publish("T03_DEV_PAIR_ADJUDICATION_PREP_BLOCKED",**result);return 75
def launch():
    need(os.getuid()!=0 and dt.datetime.now(dt.timezone.utc)+dt.timedelta(seconds=HARD_SECONDS+180)<t.DEADLINE,"SCOPE")
    JOB.mkdir(mode=0o700);shutil.copyfile(__file__,JOB/"worker.py")
    with (JOB/"worker.log").open("xb") as log:
        proc=subprocess.Popen(["/usr/bin/timeout","--kill-after=5",str(HARD_SECONDS),sys.executable,str(JOB/"worker.py"),"--worker"],cwd=str(JOB),stdin=subprocess.DEVNULL,stdout=log,stderr=log,start_new_session=True,close_fds=True)
    time.sleep(2);need(proc.poll() is None,"WORKER_EXITED");print("T03_DEV_PAIR_ADJUDICATION_PREP_LAUNCHED_NOT_COMPLETED")
if __name__=="__main__":
    if sys.argv[1:]==["--compare"]:compare()
    else:sys.exit(worker() if sys.argv[1:]==["--worker"] else launch())
