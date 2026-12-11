"""New disjoint development format, duplicate proxy, controlled blur comparisons; no model or holdout."""
import datetime as dt, fcntl, gzip, hashlib, io, json, os, re, shutil, subprocess, sys, tarfile, tempfile, time
from pathlib import Path, PurePosixPath
R=Path.home()/".albumist-oci"
OUT=R/"public-corpus"/"master30k_crowdsource_bulk"
JOB=R/"t01-t03-t04-development-v1"
NAME="extended-crowdsourced-images-0.tar.gz"
SIZE=6445457585
SHA="007fee21b120030672586b4165ad0d3b85f3fec14c3a8042446cc54bc557b501"
MAX_EXPANDED=40*1024**3
MAX_MEMBERS=250000
MAX_MEMBER=128*1024**2
MAX_META=65536
HARD_SECONDS=900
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
    out=dict(schema="albumist-t01-t03-t04-development-v1",status=status,utc=dt.datetime.now(dt.timezone.utc).isoformat(),archive_size_bytes=SIZE,admitted_images=0,model_tests_authorized=False,**details)
    p=JOB/"status.tmp";p.write_text(json.dumps(out,sort_keys=True)+"\n");os.replace(p,JOB/"status.json")
    with tempfile.TemporaryDirectory(prefix="archive-structure-report-",dir=str(R)) as tmp:
        repo=Path(tmp)/"repo";r=porcelain.clone(t.REMOTE,str(repo),branch="main",ssh_command=t.SSH);r.close()
        dest=repo/"oracle-t01-t03-t04-development-v1.json";need(not dest.is_symlink(),"REPORT_PATH")
        dest.write_text(json.dumps(out,sort_keys=True,indent=2)+"\n")
        porcelain.add(str(repo),paths=[str(dest)])
        ident=b"Albumist Oracle Master <oracle-master@users.noreply.github.com>"
        commit=porcelain.commit(str(repo),message=b"Private T01/T03/T04 development aggregate evidence",author=ident,committer=ident)
        ref=("refs/heads/oracle-t01-t03-t04-development-v1-"+("started" if status=="RUNNING" else "terminal")).encode()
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
    from PIL import Image,ImageFile,ImageOps,ImageFilter,ImageStat,features
    import PIL,warnings,collections,math
    need(PIL.__version__=="13.0.0","PILLOW_PIN")
    Image.MAX_IMAGE_PIXELS=60_000_000;ImageFile.LOAD_TRUNCATED_IMAGES=False
    warnings.simplefilter("error",Image.DecompressionBombWarning)
    groups=read_json(GROUP/"status.json")
    gp=GROUP/"grouped-provisional.jsonl";dc=DEC/"decoded.jsonl"
    need(groups.get("status")=="PROVISIONAL_GROUPS_VERIFIED" and digest(gp)==groups.get("provisional_group_sha256")=="9ddb9b5f25c8c4cde209d32b5fb14c702844838ce0c86f040906d00654f12cda" and digest(dc)==DEC_SHA,"INPUT_PINS")
    candidates={};seen=set()
    with gp.open("rb") as f:
        for line in f:
            need(len(line)<=8192 and len(seen)<31902,"GROUP_BOUND")
            z=json.loads(line);h=z["sha256"];g=z["group"]
            need(re.fullmatch(r"[a-f0-9]{64}",h) and re.fullmatch(r"[a-f0-9]{64}",g) and h not in seen and z["admitted"] is False,"GROUP_ROW")
            seen.add(h)
            if z["split"]=="dev":candidates[g]=min(h,candidates.get(g,h))
    need(len(seen)==31902 and len(candidates)==15525,"DEV_COUNT")
    # Disjoint from 512 first integrity and 64 later orientation development groups.
    chosen={candidates[k] for k in sorted(candidates,key=lambda k:hashlib.sha256(("t01-v1:"+k).encode()).hexdigest())[576:704]}
    need(len(chosen)==128,"DEV_SAMPLE")
    decoded=set()
    with dc.open("rb") as f:
        for line in f:
            z=json.loads(line)
            if z["sha256"] in chosen:
                need(z["technical_state"]=="DECODE_OK" and z["admitted"] is False,"DECODE_ROW");decoded.add(z["sha256"])
    need(decoded==chosen,"DECODE_JOIN")
    def openimage(raw,fmt):
        with Image.open(io.BytesIO(raw),formats=[fmt]) as im:
            need(im.format==fmt,"FORMAT");im.load();return im.convert("RGB")
    def encode(im,fmt,**kw):
        b=io.BytesIO();im.save(b,format=fmt,**kw);return b.getvalue()
    def fhash(im,kind):
        if kind=="ahash":
            x=list(im.convert("L").resize((8,8),Image.Resampling.LANCZOS).getdata());m=sum(x)/64
            return sum(int(p>m)<<i for i,p in enumerate(x))
        if kind=="dhash":
            x=list(im.convert("L").resize((9,8),Image.Resampling.LANCZOS).getdata())
            return sum(int(x[y*9+j]>x[y*9+j+1])<<(y*8+j) for y in range(8) for j in range(8))
        if kind=="rgb_histogram":
            hist=im.convert("RGB").resize((64,64)).histogram()
            return tuple(sum(hist[k:k+16])/4096 for k in range(0,768,16))
        raise ValueError("hash")
    def distance(a,b,kind):
        return (a^b).bit_count()/64 if kind!="rgb_histogram" else sum(abs(x-y) for x,y in zip(a,b))/6
    def focus(im):
        # Independent mathematical scores; boundaries explicitly excluded for Laplacian.
        w,h=im.size;x=list(im.convert("L").getdata())
        grad=lap=0;n=(w-2)*(h-2)
        for y in range(1,h-1):
            for j in range(1,w-1):
                k=y*w+j;v=x[k];grad+=(x[k+1]-x[k-1])**2+(x[k+w]-x[k-w])**2
                lap+=(4*v-x[k-1]-x[k+1]-x[k-w]-x[k+w])**2
        diff=ImageChops.difference(im,im.filter(ImageFilter.GaussianBlur(2)))
        high=sum(v*v*n for v,n in enumerate(diff.histogram()))/(w*h)
        return {"gradient_energy":grad/n,"laplacian_energy":lap/n,"highpass_energy":high}
    from PIL import ImageChops
    kinds=("ahash","dhash","rgb_histogram")
    fmtstats=collections.defaultdict(collections.Counter)
    pos={k:[] for k in kinds};neg={k:[] for k in kinds};by_edit={k:collections.defaultdict(list) for k in kinds}
    blur=collections.defaultdict(collections.Counter);blur_times=collections.Counter()
    refs=[];rawfile=JOB/"technical-results.jsonl.partial"
    formats=[("BMP",{}),("TIFF",{"compression":"tiff_deflate"})]
    if features.check("webp"):formats.append(("WEBP",{"lossless":True}))
    with rawfile.open("xb") as log:
        for index,h in enumerate(sorted(chosen)):
            p=EX/"objects"/h[:2]/h
            need(p.is_file() and not p.is_symlink() and not p.parent.is_symlink() and digest(p)==h,"OBJECT_HASH")
            with Image.open(p,formats=["JPEG"]) as original:
                src=ImageOps.exif_transpose(original).convert("RGB")
                src.thumbnail((256,256));src=ImageOps.pad(src,(128,128),method=Image.Resampling.LANCZOS)
            row={"sha256":h,"formats":{},"edits":{},"blur":{}}
            # New format stress: non-PNG lossless roundtrip, decoder rejection of missing signature/truncation.
            if index<64:
                for fmt,kw in formats:
                    s=fmtstats[fmt];s["cases"]+=1
                    try:
                        b=encode(src,fmt,**kw);out=openimage(b,fmt)
                        ok=out.size==src.size and out.tobytes()==src.tobytes()
                        s["lossless"]+=int(ok);row["formats"][fmt]={"lossless":ok}
                        for name,raw in (("bad_signature",b"\x00"*16+b[16:]),("half_truncation",b[:len(b)//2])):
                            s["corruption_cases"]+=1
                            try:openimage(raw,fmt);reject=False
                            except Exception:reject=True
                            s["corruption_rejected"]+=int(reject);row["formats"][fmt][name+"_rejected"]=reject
                    except Exception:s["runtime_failures"]+=1;row["formats"][fmt]={"runtime_failure":True}
            # T03 same-source edited variants: JPEG re-encode, reduced scale, central crop.
            edits={"jpeg_q35":openimage(encode(src,"JPEG",quality=35),"JPEG"),"resized":src.resize((64,64),Image.Resampling.LANCZOS),"crop_15pct":src.crop((10,10,118,118))}
            base={k:fhash(src,k) for k in kinds};refs.append(base)
            for name,im in edits.items():
                row["edits"][name]={}
                for k in kinds:
                    d=distance(base[k],fhash(im,k),k);pos[k].append(d);by_edit[k][name].append(d);row["edits"][name][k]=d
            # T04 strictly controlled increasing blur. This is severity monotonicity,
            # not a human preference or real-world quality truth.
            gray=src.convert("L");ims=[gray,gray.filter(ImageFilter.GaussianBlur(2)),gray.filter(ImageFilter.GaussianBlur(5))]
            t0=time.perf_counter_ns();values=[focus(im) for im in ims];duration=time.perf_counter_ns()-t0
            for k in values[0]:
                a,b,c=(v[k] for v in values);s=blur[k]
                s["triplets"]+=1;s["strictly_monotonic"]+=int(a>b>c);s["weakly_monotonic"]+=int(a>=b>=c);s["ordered_pairs"]+=int(a>b)+int(a>c)+int(b>c);s["tied_pairs"]+=int(a==b)+int(a==c)+int(b==c)
                row["blur"][k]=[a,b,c]
            blur_times["all_metrics_elapsed_ns"]+=duration
            log.write((json.dumps(row,sort_keys=True,allow_nan=False)+"\n").encode())
            need(shutil.disk_usage(JOB).free>=10*1024**3,"DISK_RESERVE")
        # Distinct provisional groups are only proxy negatives, never adjudicated.
        for i in range(len(refs)):
            other=(i+37)%len(refs)
            row={"proxy_pair_indices":[i,other],"distances":{}}
            for k in kinds:
                d=distance(refs[i][k],refs[other][k],k);neg[k].append(d);row["distances"][k]=d
            log.write((json.dumps(row,sort_keys=True)+"\n").encode())
        log.flush();os.fsync(log.fileno())
    rawsha=digest(rawfile);rawfile.chmod(0o400);os.rename(rawfile,JOB/"technical-results.jsonl")
    retrieval={}
    for k in kinds:
        a,b=pos[k],neg[k];need(len(a)==384 and len(b)==128,"PAIR_COUNT")
        wins=sum(int(p<n)+0.5*int(p==n) for p in a for n in b)
        retrieval[k]={"proxy_auc":wins/(len(a)*len(b)),"positive_pairs":len(a),"proxy_negative_pairs":len(b),"mean_positive_distance":sum(a)/len(a),"mean_proxy_negative_distance":sum(b)/len(b),**{name+"_mean_distance":sum(v)/len(v) for name,v in by_edit[k].items()}}
    result={"tested_real_dev_images":128,"format_fixture_images":64,"formats":{k:dict(v) for k,v in fmtstats.items()},"webp_runtime_available":features.check("webp"),"near_duplicate_proxy":retrieval,"blur_controlled":{k:dict(v) for k,v in blur.items()},"blur_all_metrics_elapsed_seconds":blur_times["all_metrics_elapsed_ns"]/1e9,"raw_results_sha256":rawsha,"group_manifest_sha256":groups["provisional_group_sha256"],"holdout_used":False,"scientific_release":False,"scope":"T01 new format stress; T03 edited same-source/proxy negative discrimination; T04 injected blur monotonicity. Development only, no real duplicate or human quality adjudication."}
    print(json.dumps(result,sort_keys=True,allow_nan=False))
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
            need(result.get("tested_real_dev_images",0)==128 and result.get("holdout_used") is False,"RECEIPT")
            publish("T01_T03_T04_DEVELOPMENT_VERIFIED",**result);return 0
        except Exception as e:
            result.update(stage=stage,error_type=type(e).__name__,reason=str(e) if isinstance(e,AuditError) and re.fullmatch(r"[A-Z_]{1,60}",str(e)) else "FORMAT_OR_RUNTIME_ERROR")
            publish("T01_T03_T04_DEVELOPMENT_BLOCKED",**result);return 75
def launch():
    need(os.getuid()!=0 and dt.datetime.now(dt.timezone.utc)+dt.timedelta(seconds=HARD_SECONDS+180)<t.DEADLINE,"SCOPE")
    JOB.mkdir(mode=0o700);shutil.copyfile(__file__,JOB/"worker.py")
    with (JOB/"worker.log").open("xb") as log:
        proc=subprocess.Popen(["/usr/bin/timeout","--kill-after=5",str(HARD_SECONDS),sys.executable,str(JOB/"worker.py"),"--worker"],cwd=str(JOB),stdin=subprocess.DEVNULL,stdout=log,stderr=log,start_new_session=True,close_fds=True)
    time.sleep(2);need(proc.poll() is None,"WORKER_EXITED");print("T01_T03_T04_DEVELOPMENT_LAUNCHED_NOT_COMPLETED")
if __name__=="__main__":
    if sys.argv[1:]==["--compare"]:compare()
    else:sys.exit(worker() if sys.argv[1:]==["--worker"] else launch())
