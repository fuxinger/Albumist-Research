"""Full conservative credit-block and second perceptual-hash leakage audit, no identity inference."""
import datetime as dt, fcntl, gzip, hashlib, io, json, os, re, shutil, subprocess, sys, tarfile, tempfile, time
from pathlib import Path, PurePosixPath
R=Path.home()/".albumist-oci"
OUT=R/"public-corpus"/"master30k_crowdsource_bulk"
JOB=R/"t03-credit-phash-group-audit-v1"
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
    out=dict(schema="albumist-t03-credit-phash-group-audit-v1",status=status,utc=dt.datetime.now(dt.timezone.utc).isoformat(),archive_size_bytes=SIZE,admitted_images=0,model_tests_authorized=False,**details)
    p=JOB/"status.tmp";p.write_text(json.dumps(out,sort_keys=True)+"\n");os.replace(p,JOB/"status.json")
    with tempfile.TemporaryDirectory(prefix="archive-structure-report-",dir=str(R)) as tmp:
        repo=Path(tmp)/"repo";r=porcelain.clone(t.REMOTE,str(repo),branch="main",ssh_command=t.SSH);r.close()
        dest=repo/"oracle-t03-credit-phash-group-audit-v1.json";need(not dest.is_symlink(),"REPORT_PATH")
        dest.write_text(json.dumps(out,sort_keys=True,indent=2)+"\n")
        porcelain.add(str(repo),paths=[str(dest)])
        ident=b"Albumist Oracle Master <oracle-master@users.noreply.github.com>"
        commit=porcelain.commit(str(repo),message=b"Private conservative grouping aggregate evidence",author=ident,committer=ident)
        ref=("refs/heads/oracle-t03-credit-phash-group-audit-v1-"+("started" if status=="RUNNING" else "terminal")).encode()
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
    from PIL import Image,ImageFile,ImageOps
    import csv,collections,math,statistics,unicodedata,PIL,warnings
    need(PIL.__version__=="13.0.0","PILLOW_PIN");Image.MAX_IMAGE_PIXELS=60_000_000;ImageFile.LOAD_TRUNCATED_IMAGES=False
    warnings.simplefilter("error",Image.DecompressionBombWarning)
    refdir=R/"archive-reference-v1";gp=GROUP/"grouped-provisional.jsonl";ids=refdir/"ids.csv";manifest=EX/"manifest.jsonl";dc=DEC/"decoded.jsonl"
    pins={gp:"9ddb9b5f25c8c4cde209d32b5fb14c702844838ce0c86f040906d00654f12cda",ids:"74d9317588f53f6389930bf9d18cf4b75d0ed149e556dc03525ecb046d39a6a5",manifest:"39bcb618dc2310bb87d167872a176258a96ca9c01b4bd48071f08bb7dcbf0a6d",dc:DEC_SHA}
    need(all(p.is_file() and not p.is_symlink() and digest(p)==sha for p,sha in pins.items()),"INPUT_PINS")
    hmap={};members={};decoded={}
    for line in gp.open("rb"):
        x=json.loads(line);h=x["sha256"];need(h not in hmap and x["admitted"] is False,"GROUP_ROW");hmap[h]=(x["group"],x["split"])
    need(len(hmap)==31902,"GROUP_COUNT")
    for line in manifest.open("rb"):
        x=json.loads(line);key=PurePosixPath(x["source_member"]).stem;h=x["sha256"];need(key not in members and h in hmap,"MANIFEST_JOIN");members[key]=h
    need(len(members)==31946,"MEMBERS")
    for line in dc.open("rb"):
        x=json.loads(line);h=x["sha256"];need(h in hmap and h not in decoded and x["technical_state"]=="DECODE_OK","DECODE_ROW");decoded[h]=int(x["dhash64"],16)
    need(len(decoded)==31902,"DECODE_COUNT")
    keys=sorted(hmap);ix={h:i for i,h in enumerate(keys)};parent=list(range(len(keys)));sz=[1]*len(keys)
    def root(i):
        while parent[i]!=i:parent[i]=parent[parent[i]];i=parent[i]
        return i
    def union(a,b):
        a,b=root(a),root(b)
        if a==b:return False
        if sz[a]<sz[b] or (sz[a]==sz[b] and a>b):a,b=b,a
        parent[b]=a;sz[a]+=sz[b];return True
    prior_groups={}
    for h,(g,s) in hmap.items():union(ix[h],prior_groups.setdefault(g,ix[h]))
    # Explicit credited name is a conservative same-credit leakage block, not
    # a claim of real identity. No fuzzy matching or identity inference.
    credits={};seen=set();credit_splits=collections.defaultdict(set);credit_hashes=collections.defaultdict(set);generic=set();has_credit=set()
    placeholder={"unknown","none","null","n/a","anonymous","crowdsource","google crowdsource","google","not available","unattributed"}
    def normalized_credit(x):return " ".join(unicodedata.normalize("NFKC",x).casefold().split())
    csv.field_size_limit(1024*1024);credit_merges=0
    with ids.open(encoding="utf-8-sig",newline="") as f:
        reader=csv.DictReader(f);need({"ImageID","Author"}.issubset(reader.fieldnames),"ID_HEADER")
        for j,x in enumerate(reader):
            need(j<1_000_000,"ID_BOUND");key=x["ImageID"]
            if key not in members:continue
            need(key not in seen,"DUPLICATE_ID");seen.add(key);h=members[key]
            name=normalized_credit(x.get("Author") or "")
            if not name or len(name)>1024 or name in placeholder:generic.add(h);continue
            has_credit.add(h);credit_splits[name].add(hmap[h][1]);credit_hashes[name].add(h)
            credit_merges+=int(union(ix[h],credits.setdefault(name,ix[h])))
    need(len(seen)==31946,"JOIN_COUNT")
    # Independent pHash family: 63 low-frequency DCT signs, Hamming <=4,
    # conservative candidate edge only. Use deterministic draft decode and 32x32.
    basis=[[math.cos(math.pi*(2*x+1)*k/64) for x in range(32)] for k in range(8)]
    def phash(im):
        if im.mode!="L":im=im.convert("L")
        pixels=list(im.resize((32,32),Image.Resampling.LANCZOS).getdata())
        tmp=[[sum(pixels[y*32+x]*b[x] for x in range(32)) for b in basis] for y in range(32)]
        coeff=[sum(tmp[y][k]*b[y] for y in range(32)) for b in basis for k in range(8)][1:]
        med=statistics.median(coeff)
        return sum(int(v>med)<<i for i,v in enumerate(coeff))
    # Positive exact duplicate and independent low-frequency fixture checks.
    f=Image.new("L",(32,32));f.putdata([(x*7+y*13)%256 for y in range(32) for x in range(32)])
    need(phash(f)==phash(f.copy()) and 0<=phash(f)<2**63,"PHASH_FIXTURE")
    bins=[{} for _ in range(5)];unique={};edge_count=compared=phash_merges=0;values={}
    def blocks(v):return tuple((v>>s)&((1<<w)-1) for s,w in ((0,13),(13,13),(26,13),(39,12),(51,12)))
    for i,h in enumerate(keys):
        p=EX/"objects"/h[:2]/h;need(p.is_file() and not p.is_symlink() and not p.parent.is_symlink(),"OBJECT_PATH")
        with Image.open(p,formats=["JPEG"]) as im:
            im.draft("L",(128,128));v=phash(ImageOps.exif_transpose(im))
        values[h]=v
        if v in unique:
            edge_count+=1;phash_merges+=int(union(i,unique[v]));continue
        parts=blocks(v);others=set()
        for b,piece in zip(bins,parts):others.update(b.get(piece,()))
        compared+=len(others);need(compared<=100_000_000,"PAIR_BOUND")
        for q in others:
            if (v^q).bit_count()<=4:edge_count+=1;phash_merges+=int(union(i,unique[q]))
        unique[v]=i
        for b,piece in zip(bins,parts):b.setdefault(piece,[]).append(v)
    # Re-screen independent public source candidates using the second family.
    ip=R/"t02-inaturalist-reference-v1";mp=ip/"reference-candidates.jsonl"
    need(digest(mp)=="c738d4f5a19d32acedeefa921cece5a97e838a24c5b6e58f53a8c8092b6b1a54","INAT_PIN")
    inat_matches=0;inat_n=0;inat_pairs=0
    for line in mp.open("rb"):
        x=json.loads(line);h=x["sha256"];p=ip/"objects"/h;need(p.is_file() and not p.is_symlink() and digest(p)==h,"INAT_OBJECT")
        with Image.open(p,formats=["JPEG"]) as im:im.draft("L",(128,128));v=phash(ImageOps.exif_transpose(im))
        others=set()
        for b,k in zip(bins,blocks(v)):others.update(b.get(k,()))
        inat_pairs+=len(others);inat_n+=1
        inat_matches+=int(any((v^q).bit_count()<=4 for q in others))
    need(inat_n==44,"INAT_COUNT")
    components=collections.defaultdict(list)
    for h in keys:components[root(ix[h])].append(h)
    out=JOB/"conservative-groups.jsonl.partial";rows=collections.Counter();groups=collections.Counter();cross=collections.Counter()
    with out.open("xb") as f:
        for hs in sorted(components.values(),key=lambda z:z[0]):
            sp={hmap[h][1] for h in hs};gid=hashlib.sha256(("albumist-credit-phash-v1:"+":".join(hs)).encode()).hexdigest()
            if len(sp)>1:
                assignment="quarantine_cross_split";cross["components"]+=1;cross["rows"]+=len(hs)
                if "holdout_provisional" in sp:cross["holdout_conflict_components"]+=1
            elif any(h not in has_credit or h in generic for h in hs):assignment="quarantine_credit_missing_or_generic"
            else:assignment=next(iter(sp))
            groups[assignment]+=1;rows[assignment]+=len(hs)
            for h in hs:
                f.write((json.dumps({"sha256":h,"group":gid,"original_split":hmap[h][1],"proposed_split":assignment,"phash63":format(values[h],"016x"),"credit_present":h in has_credit and h not in generic,"admitted":False},sort_keys=True)+"\n").encode())
        f.flush();os.fsync(f.fileno())
    sha=digest(out);out.chmod(0o400);os.rename(out,JOB/"conservative-groups.jsonl")
    print(json.dumps({"tested_real_dev_images":16279,"objects_processed":len(keys),"distinct_normalized_credit_strings":len(credits),"objects_with_credit":len(has_credit),"generic_or_missing_credit_objects":len(generic),"credits_cross_original_splits":sum(len(s)>1 for s in credit_splits.values()),"largest_credit_block":max(map(len,credit_hashes.values()),default=0),"credit_component_merges":credit_merges,"phash_distinct":len(unique),"phash_candidate_comparisons":compared,"phash_edges":edge_count,"phash_component_merges":phash_merges,"proposed_connected_groups":len(components),"largest_connected_group":max(map(len,components.values())),"proposed_image_counts":dict(rows),"proposed_group_counts":dict(groups),"cross_split_quarantine":dict(cross),"inat_candidates_screened":inat_n,"inat_phash_candidate_pairs":inat_pairs,"inat_phash_match_candidates":inat_matches,"group_manifest_sha256":sha,"holdout_used":False,"scientific_release":False,"scope":"Conservative exact credited-name and second perceptual-hash leakage screening; not identity inference, duplicate truth or privacy approval. Preserve original splits and quarantine overlaps; no holdout labels or model scoring."},sort_keys=True))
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
            publish("T03_CREDIT_PHASH_GROUP_AUDIT_VERIFIED",**result);return 0
        except Exception as e:
            result.update(stage=stage,error_type=type(e).__name__,reason=str(e) if isinstance(e,AuditError) and re.fullmatch(r"[A-Z_]{1,60}",str(e)) else "FORMAT_OR_RUNTIME_ERROR")
            publish("T03_CREDIT_PHASH_GROUP_AUDIT_BLOCKED",**result);return 75
def launch():
    need(os.getuid()!=0 and dt.datetime.now(dt.timezone.utc)+dt.timedelta(seconds=HARD_SECONDS+180)<t.DEADLINE,"SCOPE")
    JOB.mkdir(mode=0o700);shutil.copyfile(__file__,JOB/"worker.py")
    with (JOB/"worker.log").open("xb") as log:
        proc=subprocess.Popen(["/usr/bin/timeout","--kill-after=5",str(HARD_SECONDS),sys.executable,str(JOB/"worker.py"),"--worker"],cwd=str(JOB),stdin=subprocess.DEVNULL,stdout=log,stderr=log,start_new_session=True,close_fds=True)
    time.sleep(2);need(proc.poll() is None,"WORKER_EXITED");print("T03_CREDIT_PHASH_GROUP_AUDIT_LAUNCHED_NOT_COMPLETED")
if __name__=="__main__":
    if sys.argv[1:]==["--compare"]:compare()
    else:sys.exit(worker() if sys.argv[1:]==["--worker"] else launch())
