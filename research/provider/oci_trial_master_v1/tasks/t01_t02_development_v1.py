"""T01 new EXIF/PNG dev cases and T02 ontology/group readiness; no model scoring or holdout."""
import datetime as dt, fcntl, gzip, hashlib, io, json, os, re, shutil, subprocess, sys, tarfile, tempfile, time
from pathlib import Path, PurePosixPath
R=Path.home()/".albumist-oci"
OUT=R/"public-corpus"/"master30k_crowdsource_bulk"
JOB=R/"t01-t02-development-v1"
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
    out=dict(schema="albumist-t01-t02-development-v1",status=status,utc=dt.datetime.now(dt.timezone.utc).isoformat(),archive_size_bytes=SIZE,admitted_images=0,model_tests_authorized=False,**details)
    p=JOB/"status.tmp";p.write_text(json.dumps(out,sort_keys=True)+"\n");os.replace(p,JOB/"status.json")
    with tempfile.TemporaryDirectory(prefix="archive-structure-report-",dir=str(R)) as tmp:
        repo=Path(tmp)/"repo";r=porcelain.clone(t.REMOTE,str(repo),branch="main",ssh_command=t.SSH);r.close()
        dest=repo/"oracle-t01-t02-development-v1.json";need(not dest.is_symlink(),"REPORT_PATH")
        dest.write_text(json.dumps(out,sort_keys=True,indent=2)+"\n")
        porcelain.add(str(repo),paths=[str(dest)])
        ident=b"Albumist Oracle Master <oracle-master@users.noreply.github.com>"
        commit=porcelain.commit(str(repo),message=b"Private T01 orientation and T02 readiness aggregate evidence",author=ident,committer=ident)
        ref=("refs/heads/oracle-t01-t02-development-v1-"+("started" if status=="RUNNING" else "terminal")).encode()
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
    import PIL,warnings,collections,csv
    need(PIL.__version__=="13.0.0","PILLOW_PIN")
    Image.MAX_IMAGE_PIXELS=60_000_000;ImageFile.LOAD_TRUNCATED_IMAGES=False
    warnings.simplefilter("error",Image.DecompressionBombWarning)
    groups=read_json(GROUP/"status.json")
    need(groups.get("status")=="PROVISIONAL_GROUPS_VERIFIED","GROUP_STATE")
    gp=GROUP/"grouped-provisional.jsonl"
    need(gp.is_file() and not gp.is_symlink() and digest(gp)==groups.get("provisional_group_sha256")=="9ddb9b5f25c8c4cde209d32b5fb14c702844838ce0c86f040906d00654f12cda","GROUP_HASH")
    dc=DEC/"decoded.jsonl";need(dc.is_file() and not dc.is_symlink() and digest(dc)==DEC_SHA,"DECODE_HASH")
    by_hash={};candidates={}
    with gp.open("rb") as f:
        for line in f:
            need(len(line)<=8192 and len(by_hash)<31902,"GROUP_BOUND")
            z=json.loads(line);h=z["sha256"];g=z["group"]
            need(re.fullmatch(r"[a-f0-9]{64}",h) and re.fullmatch(r"[a-f0-9]{64}",g) and h not in by_hash and z["admitted"] is False,"GROUP_ROW")
            by_hash[h]=(g,z["split"])
            if z["split"]=="dev":candidates[g]=min(h,candidates.get(g,h))
    need(len(by_hash)==31902 and len(candidates)==15525,"DEV_GROUPS")
    # Disjoint from 512 previous groups, no new holdout usage.
    chosen={candidates[k] for k in sorted(candidates,key=lambda k:hashlib.sha256(("t01-v1:"+k).encode()).hexdigest())[512:576]}
    need(len(chosen)==64,"DEV_SAMPLE")
    catalog=set()
    with dc.open("rb") as f:
        for line in f:
            z=json.loads(line)
            if z["sha256"] in chosen:
                need(z["technical_state"]=="DECODE_OK" and z["admitted"] is False,"DECODE_STATE");catalog.add(z["sha256"])
    need(catalog==chosen,"CATALOG_JOIN")
    ops={2:Image.Transpose.FLIP_LEFT_RIGHT,3:Image.Transpose.ROTATE_180,4:Image.Transpose.FLIP_TOP_BOTTOM,5:Image.Transpose.TRANSPOSE,6:Image.Transpose.ROTATE_270,7:Image.Transpose.TRANSVERSE,8:Image.Transpose.ROTATE_90}
    def expected(src,o,u,v):
        w,h=src.size
        a,b=((u,v),(w-1-u,v),(w-1-u,h-1-v),(u,h-1-v),(v,u),(v,h-1-u),(w-1-v,h-1-u),(w-1-v,u))[o-1]
        return src.getpixel((a,b))
    def correct(src,out,o):
        w,h=src.size;dims=(h,w) if o>=5 else (w,h)
        if out.size!=dims:return False
        ow,oh=dims
        pts={(int((ow-1)*x/4),int((oh-1)*y/4)) for x in range(5) for y in range(5)}
        return all(out.getpixel((u,v))==expected(src,o,u,v) for u,v in pts)
    # Exhaustive coordinate oracle on a tiny asymmetrical deterministic fixture.
    fixture=Image.new("RGB",(5,3));fixture.putdata([(x*17,y*63,(x+y)*21) for y in range(3) for x in range(5)])
    for o in range(1,9):
        out=fixture.transpose(ops[o]) if o in ops else fixture.copy()
        need(correct(fixture,out,o),"ORIENTATION_FIXTURE")
        for v in range(out.height):
            for u in range(out.width):need(out.getpixel((u,v))==expected(fixture,o,u,v),"COORDINATE_FIXTURE")
    names=("ignore_exif","pillow_exif_transpose","explicit_transform")
    scores={a:collections.Counter() for a in names};timings=collections.Counter();png_ok=0
    rawfile=JOB/"orientation-results.jsonl.partial"
    with rawfile.open("xb") as log:
        for h in sorted(chosen):
            p=EX/"objects"/h[:2]/h
            need(p.is_file() and not p.is_symlink() and not p.parent.is_symlink() and digest(p)==h,"OBJECT_HASH")
            with Image.open(p,formats=["JPEG"]) as original:
                base=original.convert("RGB");base.thumbnail((512,512))
            # Controlled format conversion, not native original metadata ground truth.
            buf=io.BytesIO();base.save(buf,format="PNG")
            with Image.open(io.BytesIO(buf.getvalue()),formats=["PNG"]) as im:
                im.load();png_valid=im.size==base.size and im.mode==base.mode and im.tobytes()==base.tobytes()
            png_ok+=int(png_valid)
            for o in range(1,9):
                exif=Image.Exif();exif[274]=o;buf=io.BytesIO();base.save(buf,format="JPEG",quality=90,exif=exif)
                with Image.open(io.BytesIO(buf.getvalue()),formats=["JPEG"]) as im:
                    im.load();need(im.getexif().get(274)==o,"EXIF_FIXTURE")
                    results={}
                    for a in names:
                        start=time.perf_counter_ns()
                        if a=="ignore_exif":out=im.copy()
                        elif a=="pillow_exif_transpose":out=ImageOps.exif_transpose(im)
                        else:
                            out=im.transpose(ops[o]) if o in ops else im.copy()
                            if 274 in out.getexif():del out.getexif()[274]
                        duration=time.perf_counter_ns()-start
                        valid=correct(im,out,o);normalized=out.getexif().get(274,1)==1
                        scores[a]["display_correct"]+=int(valid);scores[a]["metadata_normalized"]+=int(normalized);scores[a]["both_correct"]+=int(valid and normalized);scores[a]["cases"]+=1
                        timings[a]+=duration
                        results[a]={"display_correct":valid,"metadata_normalized":normalized,"elapsed_ns":duration}
                    log.write((json.dumps({"sha256":h,"orientation":o,"png_lossless":png_valid,"arms":results},sort_keys=True)+"\n").encode())
            need(shutil.disk_usage(JOB).free>=10*1024**3,"DISK_RESERVE")
        log.flush();os.fsync(log.fileno())
    rawsha=digest(rawfile);rawfile.chmod(0o400);os.rename(rawfile,JOB/"orientation-results.jsonl")
    # T02 exact ontology and independent provisional group support, development only.
    refdir=R/"archive-reference-v1";rp=refdir/"reference-candidates.jsonl";cp=refdir/"classes.csv"
    need(digest(rp)=="6d7a1318029650236936a23aa2bcb154f227d95af4d1bf231d0def0af4b509a6" and digest(cp)=="6301d51a91632a2199060d3a0c8cd70904c95863f6867a5a7c4d24a031ee4062","REFERENCE_PINS")
    labels={};names_by_id={}
    with cp.open(encoding="utf-8-sig",newline="") as f:
        for row in csv.reader(f):
            need(len(row)==2 and re.fullmatch(r"/[mg]/[A-Za-z0-9_]+",row[0]) and row[0] not in names_by_id and bool(row[1].strip()),"ONTOLOGY_ROW")
            names_by_id[row[0]]=row[1].strip()
    reverse=collections.Counter(v.casefold() for v in names_by_id.values())
    counts=collections.Counter();pairs=set();n=0
    with rp.open("rb") as f:
        for line in f:
            n+=1;need(n<=100000 and len(line)<8192,"REFERENCE_BOUND")
            z=json.loads(line);h=z["sha256"]
            need(h in by_hash,"REFERENCE_HASH")
            g,split=by_hash[h]
            if split!="dev":continue
            mid=z["label"];votes=z["votes"]
            need((h,mid) not in pairs and votes in ([0],[1],[0,1]),"REFERENCE_ROW");pairs.add((h,mid))
            if votes==[0,1]:counts["conflict"]+=1;continue
            counts["positive" if votes==[1] else "negative"]+=1
            if mid not in names_by_id:counts["unmapped"]+=1;continue
            labels.setdefault(mid,{0:set(),1:set()})[votes[0]].add(g)
    need(0<n<=92434 and counts["positive"]==31737 and counts["negative"]==5719,"REFERENCE_COUNTS")
    supported={mid for mid,v in labels.items() if len(v[0])>=5 and len(v[1])>=5 and reverse[names_by_id[mid].casefold()]==1}
    selected=JOB/"t02-dev-ontology.json"
    selected.write_text(json.dumps({mid:{"name":names_by_id[mid],"positive_groups":len(labels[mid][1]),"negative_groups":len(labels[mid][0])} for mid in sorted(supported)},sort_keys=True)+"\n");selected.chmod(0o400)
    result={"tested_real_dev_images":64,"orientation_cases":512,"png_roundtrips":64,"png_lossless_correct":png_ok,"coordinate_fixture_checks":8,"arms":{a:{**dict(scores[a]),"elapsed_seconds":round(timings[a]/1e9,6)} for a in scores},"raw_results_sha256":rawsha,"group_manifest_sha256":groups["provisional_group_sha256"],"t02_dev_positive_labels":counts["positive"],"t02_dev_negative_labels":counts["negative"],"t02_dev_unmapped_labels":counts["unmapped"],"t02_dev_classes_with_mapped_names":len(labels),"t02_dev_classes_ge5_groups_both_unique_name":len(supported),"t02_ontology_sha256":digest(selected),"holdout_used":False,"scientific_release":False,"scope":"T01 controlled EXIF and PNG development tests; T02 candidate reference support only; no model ranking"}
    need(all(s["cases"]==512 for s in scores.values()),"COUNT")
    print(json.dumps(result,sort_keys=True))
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
            need(result.get("tested_real_dev_images",0)==64 and result.get("holdout_used") is False,"RECEIPT")
            publish("T01_T02_DEVELOPMENT_VERIFIED",**result);return 0
        except Exception as e:
            result.update(stage=stage,error_type=type(e).__name__,reason=str(e) if isinstance(e,AuditError) and re.fullmatch(r"[A-Z_]{1,60}",str(e)) else "FORMAT_OR_RUNTIME_ERROR")
            publish("T01_T02_DEVELOPMENT_BLOCKED",**result);return 75
def launch():
    need(os.getuid()!=0 and dt.datetime.now(dt.timezone.utc)+dt.timedelta(seconds=HARD_SECONDS+180)<t.DEADLINE,"SCOPE")
    JOB.mkdir(mode=0o700);shutil.copyfile(__file__,JOB/"worker.py")
    with (JOB/"worker.log").open("xb") as log:
        proc=subprocess.Popen(["/usr/bin/timeout","--kill-after=5",str(HARD_SECONDS),sys.executable,str(JOB/"worker.py"),"--worker"],cwd=str(JOB),stdin=subprocess.DEVNULL,stdout=log,stderr=log,start_new_session=True,close_fds=True)
    time.sleep(2);need(proc.poll() is None,"WORKER_EXITED");print("T01_T02_DEVELOPMENT_LAUNCHED_NOT_COMPLETED")
if __name__=="__main__":
    if sys.argv[1:]==["--compare"]:compare()
    else:sys.exit(worker() if sys.argv[1:]==["--worker"] else launch())
