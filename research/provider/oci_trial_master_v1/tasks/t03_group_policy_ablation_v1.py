"""Ablate cached grouping policies without changing any split or reading photo pixels/labels."""
import datetime as dt, fcntl, gzip, hashlib, io, json, os, re, shutil, subprocess, sys, tarfile, tempfile, time
from pathlib import Path, PurePosixPath
R=Path.home()/".albumist-oci"
OUT=R/"public-corpus"/"master30k_crowdsource_bulk"
JOB=R/"t03-group-policy-ablation-v1"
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
    out=dict(schema="albumist-t03-group-policy-ablation-v1",status=status,utc=dt.datetime.now(dt.timezone.utc).isoformat(),archive_size_bytes=SIZE,admitted_images=0,model_tests_authorized=False,**details)
    p=JOB/"status.tmp";p.write_text(json.dumps(out,sort_keys=True)+"\n");os.replace(p,JOB/"status.json")
    with tempfile.TemporaryDirectory(prefix="archive-structure-report-",dir=str(R)) as tmp:
        repo=Path(tmp)/"repo";r=porcelain.clone(t.REMOTE,str(repo),branch="main",ssh_command=t.SSH);r.close()
        dest=repo/"oracle-t03-group-policy-ablation-v1.json";need(not dest.is_symlink(),"REPORT_PATH")
        dest.write_text(json.dumps(out,sort_keys=True,indent=2)+"\n")
        porcelain.add(str(repo),paths=[str(dest)])
        ident=b"Albumist Oracle Master <oracle-master@users.noreply.github.com>"
        commit=porcelain.commit(str(repo),message=b"Private grouping policy ablation aggregate evidence",author=ident,committer=ident)
        ref=("refs/heads/oracle-t03-group-policy-ablation-v1-"+("started" if status=="RUNNING" else "terminal")).encode()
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
    import csv,collections,unicodedata
    refdir=R/"archive-reference-v1";gp=GROUP/"grouped-provisional.jsonl";ids=refdir/"ids.csv";manifest=EX/"manifest.jsonl";dc=DEC/"decoded.jsonl";previous=R/"t03-credit-phash-group-audit-v1"/"conservative-groups.jsonl"
    pins={gp:"9ddb9b5f25c8c4cde209d32b5fb14c702844838ce0c86f040906d00654f12cda",ids:"74d9317588f53f6389930bf9d18cf4b75d0ed149e556dc03525ecb046d39a6a5",manifest:"39bcb618dc2310bb87d167872a176258a96ca9c01b4bd48071f08bb7dcbf0a6d",dc:DEC_SHA,previous:"f1a6900534286789729ac4e927f4be17ed57fdeabe9184586faaf12ec4b63b0d"}
    need(all(p.is_file() and not p.is_symlink() and digest(p)==sha for p,sha in pins.items()),"INPUT_PINS")
    hmap={};members={};dh={};ph={};old={}
    for line in gp.open("rb"):
        x=json.loads(line);h=x["sha256"];need(h not in hmap and x["admitted"] is False,"GROUP_ROW");hmap[h]=(x["group"],x["split"])
    for line in manifest.open("rb"):
        x=json.loads(line);key=PurePosixPath(x["source_member"]).stem;h=x["sha256"];need(key not in members and h in hmap,"MANIFEST_JOIN");members[key]=h
    for line in dc.open("rb"):
        x=json.loads(line);h=x["sha256"];need(h in hmap and h not in dh and x["technical_state"]=="DECODE_OK","DECODE_ROW");dh[h]=int(x["dhash64"],16)
    for line in previous.open("rb"):
        x=json.loads(line);h=x["sha256"];need(h in hmap and h not in ph and x["original_split"]==hmap[h][1] and x["admitted"] is False,"PHASH_ROW")
        ph[h]=int(x["phash63"],16);old[h]=x["group"]
    need(len(hmap)==len(dh)==len(ph)==31902 and len(members)==31946,"COUNTS")
    keys=sorted(hmap);ix={h:i for i,h in enumerate(keys)}
    class UF:
        def __init__(self):self.p=list(range(len(keys)));self.sz=[1]*len(keys)
        def root(self,a):
            while self.p[a]!=a:self.p[a]=self.p[self.p[a]];a=self.p[a]
            return a
        def join(self,a,b):
            a,b=self.root(a),self.root(b)
            if a==b:return
            if self.sz[a]<self.sz[b]:a,b=b,a
            self.p[b]=a;self.sz[a]+=self.sz[b]
        def components(self):
            c=collections.defaultdict(list)
            for i,h in enumerate(keys):c[self.root(i)].append(h)
            return list(c.values())
    def group_by(uf,mapping):
        seen={}
        for h,g in mapping.items():uf.join(ix[h],seen.setdefault(g,ix[h]))
    prior=UF();group_by(prior,{h:g for h,(g,s) in hmap.items()})
    combined=UF();group_by(combined,old)
    credits=UF();credit_names={};credit_sets=collections.defaultdict(set);seen=set()
    with ids.open(encoding="utf-8-sig",newline="") as f:
        csv.field_size_limit(1024*1024);reader=csv.DictReader(f);need({"ImageID","Author"}.issubset(reader.fieldnames),"ID_HEADER")
        for j,x in enumerate(reader):
            need(j<1_000_000,"ID_BOUND");key=x["ImageID"]
            if key not in members:continue
            need(key not in seen,"DUPLICATE_ID");seen.add(key);h=members[key]
            name=" ".join(unicodedata.normalize("NFKC",x.get("Author") or "").casefold().split())
            if not name or len(name)>1024 or name in {"unknown","none","null","n/a","anonymous","crowdsource","google crowdsource","google","not available","unattributed"}:continue
            credits.join(ix[h],credit_names.setdefault(name,ix[h]));credit_sets[h].add(name)
    need(len(seen)==31946,"ID_COUNT")
    # Candidate edge ablation on already persisted hashes, no images or labels
    # reread. Exact duplicates already collapsed in the input. Hamming <=4 on
    # both families is a more selective screen, not independently verified truth.
    both=UF();p_only=UF();d_only=UF();union_both=UF()
    bins=[{} for _ in range(5)];comp=0;ph_edges=0;both_edges=0;cap=30_000_000
    def blocks(v,widths):
        out=[];offset=0
        for w in widths:out.append((v>>offset)&((1<<w)-1));offset+=w
        return out
    for i,h in enumerate(keys):
        v=ph[h];parts=blocks(v,(13,13,13,12,12));cands=set()
        for b,p in zip(bins,parts):cands.update(b.get(p,()))
        comp+=len(cands);need(comp<=cap,"PAIR_LIMIT")
        for j in cands:
            k=keys[j]
            if (v^ph[k]).bit_count()<=4:
                ph_edges+=1;p_only.join(i,j);union_both.join(i,j)
                if (dh[h]^dh[k]).bit_count()<=4:both_edges+=1;both.join(i,j)
        for b,p in zip(bins,parts):b.setdefault(p,[]).append(i)
    bins=[{} for _ in range(5)];dcomp=0;d_edges=0
    for i,h in enumerate(keys):
        v=dh[h];parts=blocks(v,(13,13,13,13,12));cands=set()
        for b,p in zip(bins,parts):cands.update(b.get(p,()))
        dcomp+=len(cands);need(dcomp<=cap,"PAIR_LIMIT")
        for j in cands:
            if (v^dh[keys[j]]).bit_count()<=4:d_edges+=1;d_only.join(i,j);union_both.join(i,j)
        for b,p in zip(bins,parts):b.setdefault(p,[]).append(i)
    def summary(uf):
        cs=uf.components();over=[z for z in cs if len({hmap[h][1] for h in z})>1]
        largest=max(cs,key=len)
        return {"components":len(cs),"largest_component":len(largest),"non_singleton_images":sum(len(z) for z in cs if len(z)>1),"cross_original_split_components":len(over),"cross_original_split_images":sum(map(len,over)),"largest_component_distinct_credit_strings":len(set().union(*(credit_sets[h] for h in largest)))}
    result={name:summary(uf) for name,uf in (("original_dhash_groups",prior),("credit_only",credits),("phash_only",p_only),("dhash_only",d_only),("both_hashes_required",both),("either_hash",union_both),("previous_credit_plus_hash_chain",combined))}
    need(result["previous_credit_plus_hash_chain"]["largest_component"]==15104 and result["previous_credit_plus_hash_chain"]["cross_original_split_images"]==29760,"PREVIOUS_RECEIPT_REPRODUCTION")
    need(result["both_hashes_required"]["non_singleton_images"]<=result["either_hash"]["non_singleton_images"],"ABLATION_INVARIANT")
    print(json.dumps({"objects_processed":len(keys),"tested_real_dev_images":0,"policies":result,"phash_candidate_comparisons":comp,"dhash_candidate_comparisons":dcomp,"phash_edges":ph_edges,"dhash_edges":d_edges,"both_hash_edges":both_edges,"holdout_used":False,"scientific_release":False,"scope":"Read-only ablation of prior candidate grouping; no photo reads, labels, model scoring, person identity inference or changed split. Same-credit is not proof of same contributor. Both hashes is a candidate screen, not duplicate truth. No automatic release or reassignment."},sort_keys=True))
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
            publish("T03_GROUP_POLICY_ABLATION_VERIFIED",**result);return 0
        except Exception as e:
            result.update(stage=stage,error_type=type(e).__name__,reason=str(e) if isinstance(e,AuditError) and re.fullmatch(r"[A-Z_]{1,60}",str(e)) else "FORMAT_OR_RUNTIME_ERROR")
            publish("T03_GROUP_POLICY_ABLATION_BLOCKED",**result);return 75
def launch():
    need(os.getuid()!=0 and dt.datetime.now(dt.timezone.utc)+dt.timedelta(seconds=HARD_SECONDS+180)<t.DEADLINE,"SCOPE")
    JOB.mkdir(mode=0o700);shutil.copyfile(__file__,JOB/"worker.py")
    with (JOB/"worker.log").open("xb") as log:
        proc=subprocess.Popen(["/usr/bin/timeout","--kill-after=5",str(HARD_SECONDS),sys.executable,str(JOB/"worker.py"),"--worker"],cwd=str(JOB),stdin=subprocess.DEVNULL,stdout=log,stderr=log,start_new_session=True,close_fds=True)
    time.sleep(2);need(proc.poll() is None,"WORKER_EXITED");print("T03_GROUP_POLICY_ABLATION_LAUNCHED_NOT_COMPLETED")
if __name__=="__main__":
    if sys.argv[1:]==["--compare"]:compare()
    else:sys.exit(worker() if sys.argv[1:]==["--worker"] else launch())
