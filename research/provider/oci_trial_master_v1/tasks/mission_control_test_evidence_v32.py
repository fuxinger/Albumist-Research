"""Upgrade existing private dashboard only. Loopback, no root, no instance shutdown, no new resource."""
import datetime as dt, fcntl, hashlib, http.server, json, os, re, shutil, socket, subprocess, sys, tempfile, time, urllib.request
from pathlib import Path
R=Path.home()/".albumist-oci"
D=R/"mission-control-v1"
PORT=8765
BLOB="71f8251e4c7e37294e1e07b92d80f601c4c58e1f"
LEGACY_HTML="9d34751664543fb70618523a30e2e1e9bfa233d2"
LEGACY_BLOB="c10bf18c8825657bccc2d8eeb0ba58ca28156fb3"
import signal, threading, urllib.parse, math
HTML_PATH=D/"index.html"
sys.path.insert(0,str(R))
import telemetry as t
from dulwich import porcelain
from dulwich.client import get_transport_and_path
def need(ok,msg):
    if not ok: raise ValueError(msg)
def read(p,limit=1048576):
    need(p.is_file() and not p.is_symlink() and p.stat().st_size<=limit,"unsafe data")
    return json.loads(p.read_text())
def atomic(p,b):
    fd,n=tempfile.mkstemp(dir=str(p.parent))
    try:
        with os.fdopen(fd,"wb") as f:f.write(b);f.flush();os.fsync(f.fileno())
        os.replace(n,p)
    finally:
        if os.path.exists(n):os.unlink(n)
def dump(p,v):atomic(p,(json.dumps(v,sort_keys=True)+"\n").encode())
def utc():return dt.datetime.now(dt.timezone.utc).isoformat()
def get_queue(repo):
    q=read(repo/"oracle-task-queue.json")
    need(q.get("schema")=="albumist-private-task-v1" and isinstance(q.get("tasks"),list) and len(q["tasks"])<=32,"queue schema")
    ids=[x["id"] for x in q["tasks"]]
    need(len(set(ids))==len(ids) and all(re.fullmatch(r"[a-z0-9][a-z0-9-]{0,63}",x) for x in ids),"queue ids")
    r=read(repo/"oracle-task-receipts.json")
    need(r.get("schema")=="albumist-private-receipts-v1" and isinstance(r.get("tasks"),dict),"receipt schema")
    clean={}
    for k in ids:
        x=r["tasks"].get(k)
        if isinstance(x,dict):
            clean[k]={a:x[a] for a in ("status","exit_code","finished_utc","commit","utc") if a in x}
    return {"schema":q["schema"],"tasks":[{"id":x} for x in ids]},{"schema":r["schema"],"tasks":clean}
def safe_fields(raw,keys):
    out={}
    for k in keys:
        v=raw.get(k)
        if isinstance(v,bool) or (type(v) in (int,float) and math.isfinite(v)) or v is None:
            if k in raw:out[k]=v
        elif isinstance(v,str) and len(v)<=120 and re.fullmatch(r"[a-zA-Z0-9_:. +\-]+",v):
            out[k]=v
    return out
def provider_snapshot(repo):
    p=repo/"mission-control"/"provider-evidence.json"
    if not p.exists():return {}
    raw=read(p,65536);need(raw.get("schema")=="albumist-mission-provider-evidence-v1","provider schema")
    out={}
    allowed={"kaggle":("auth_verified","gpu_remaining_hours","gpu_total_hours","tpu_remaining_hours","tpu_total_hours","quota_utc","reset_utc","status_utc","gpu_execution_verified"),"deepnote":("notebooks","utc"),"coordinator":("enabled","utc","next_utc"),"audit":("enabled","utc","next_utc")}
    for k,keys in allowed.items():
        v=raw.get(k)
        if not isinstance(v,dict):continue
        row=safe_fields(v,keys)
        status=v.get("status")
        if k=="kaggle" and status in ("GPU eingereiht","GPU läuft","GPU verifiziert","GPU fehlgeschlagen","GPU Status unbekannt"):row["status"]=status
        if k=="deepnote" and status in ("Basic läuft","Basic gestoppt","Basic starting","Basic stopping","Basic error"):row["status"]=status
        out[k]=row
    return out
def test_evidence(repo):
    # Private controlled aggregate register, never raw image/label rows.
    p=repo/"mission-control"/"test-evidence.json"
    if not p.exists():return []
    raw=read(p,2*1024**2)
    need(isinstance(raw,dict) and set(raw)=={"schema","entries"} and raw["schema"]=="albumist-test-evidence-v1" and isinstance(raw["entries"],list) and len(raw["entries"])<=2000,"evidence schema")
    def metrics(v):
        need(isinstance(v,dict) and len(v)<=40,"metric count")
        need(all(isinstance(k,str) and re.fullmatch(r"[a-z][a-z0-9_]{0,63}",k) and type(n) in (int,float) and math.isfinite(n) and abs(n)<=10**15 for k,n in v.items()),"numeric aggregates only")
        return v
    out=[];seen=set()
    for x in raw["entries"]:
        need(isinstance(x,dict) and set(x)=={"id","suite","kind","tier","round","status","utc","evidence_blob","holdout_used","metrics","methods"},"evidence fields")
        need(isinstance(x["id"],str) and re.fullmatch(r"[a-z0-9][a-z0-9-]{0,63}",x["id"]) and x["id"] not in seen,"evidence id");seen.add(x["id"])
        need(x["suite"] in tuple("T%02d"%i for i in range(1,15)) and x["id"].startswith(x["suite"].lower()+"-"),"suite")
        need(x["kind"] in ("technical","reference","kernel","model","native","integration","review") and x["status"] in ("verified","blocked","failed","queued","running"),"evidence scope")
        need(type(x["tier"]) is int and 0<=x["tier"]<=5 and type(x["round"]) is int and 0<=x["round"]<=3 and type(x["holdout_used"]) is bool,"evidence tier")
        need(isinstance(x["utc"],str) and len(x["utc"])<=40 and dt.datetime.fromisoformat(x["utc"]).tzinfo is not None,"evidence timestamp")
        need(isinstance(x["evidence_blob"],str) and re.fullmatch(r"[a-f0-9]{40}",x["evidence_blob"]),"evidence pin")
        metrics(x["metrics"]);need(isinstance(x["methods"],list) and len(x["methods"])<=40,"methods")
        methods=set()
        for m in x["methods"]:
            need(isinstance(m,dict) and set(m)=={"name","metrics"} and isinstance(m["name"],str) and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.+ -]{0,79}",m["name"]) and m["name"] not in methods,"method")
            methods.add(m["name"]);metrics(m["metrics"])
        out.append(x)
    return out
def pull():
    with tempfile.TemporaryDirectory(prefix="mission-read-v2-",dir=str(D)) as tmp:
        repo=Path(tmp)/"repo";r=porcelain.clone(t.REMOTE,str(repo),branch="main",ssh_command=t.SSH);r.close()
        q,rec=get_queue(repo)
        # One atomic cache includes matching queue/receipts and provider evidence.
        for k,v in rec["tasks"].items():
            rec["tasks"][k]=safe_fields(v,("status","exit_code","finished_utc","commit","utc"))
        dump(D/"overview-cache.json",{"utc":utc(),"queue":q,"receipts":rec,"providers":provider_snapshot(repo),"test_evidence":test_evidence(repo)})
        dump(D/"queue.json",q);dump(D/"receipts.json",rec);dump(D/"cache.json",{"utc":utc()})
def live_master():
    d=t.read_status();status=d.get("status")
    if status not in ("READY","BLOCKED","EXPIRED"):status="UNKNOWN"
    disk=shutil.disk_usage("/")
    def counters():
        with open("/proc/stat") as f:raw=f.readline().split()
        need(raw[0]=="cpu" and len(raw)>=9,"cpu counters")
        a=[int(x) for x in raw[1:9]]
        return sum(a),a[3]+a[4]
    first=counters();time.sleep(.20);second=counters()
    delta=second[0]-first[0];cpu=round(100*(delta-(second[1]-first[1]))/delta,1) if delta>0 else None
    if cpu is not None:cpu=max(0,min(100,cpu))
    mem={}
    with open("/proc/meminfo") as f:
        for line in f:
            k,v=line.split(":",1)
            if k in ("MemTotal","MemAvailable"):mem[k]=int(v.strip().split()[0])
    load=os.getloadavg()
    with open("/proc/uptime") as f:uptime=float(f.read(128).split()[0])
    return dict(schema="albumist-oci-telemetry-v1",utc=utc(),bridge_status=status,logical_cpus=os.cpu_count(),root_free_gib=round(disk.free/2**30,2),root_total_gib=round(disk.total/2**30,2),architecture=os.uname().machine,cpu_percent=cpu,memory_total_gib=round(mem["MemTotal"]/2**20,2),memory_available_gib=round(mem["MemAvailable"]/2**20,2),load1=round(load[0],2),load5=round(load[1],2),load15=round(load[2],2),uptime_seconds=round(uptime),scope="direct local measurement; CPU 200ms sample")
REPORTS={
 "download":("archive-reconcile-resume-v2","albumist-archive-reconcile-resume-v2"),
 "structure":("archive-structure-v2","albumist-archive-structure-v2"),
 "extract":("archive-extract-v1","albumist-archive-extract-v1"),
 "catalog":("archive-catalog-v1","albumist-archive-catalog-v1"),
 "decode":("archive-decode-v1","albumist-archive-decode-v1")
}
REPORT_FIELDS=("schema","status","utc","archive_size_bytes","committed_bytes","publisher_checksum_verified","publisher_md5_verified","publisher_crc32c_verified","structure_verified","gzip_stream_verified","admitted_images","model_tests_authorized","regular_files","image_extension_candidates","extracted_images","unique_exact_hashes","exact_duplicate_members","verified_manifest_rows","verified_unique_objects","decoded_ok","decode_failed_or_limited","pillow_available","owner_research_use_authorized","reference_and_split_pending","unknown_magic","fixture_checks","expanded_bytes","free_after_bytes")
def corpus():
    out={}
    for name,(folder,schema) in REPORTS.items():
        try:
            raw=read(R/folder/"status.json",2*1024**2)
            need(raw.get("schema")==schema,"report schema")
            row=safe_fields(raw,REPORT_FIELDS)
            counts=raw.get("magic_counts")
            if isinstance(counts,dict):row["magic_counts"]={k:v for k,v in counts.items() if k in ("JPEG","PNG","WEBP","GIF","BMP","TIFF","HEIF","UNKNOWN") and type(v) is int and 0<=v<=250000}
            out[name]=row
        except (OSError,ValueError,TypeError):continue
    return out
def archive():
    a=corpus().get("download");need(a is not None,"download unavailable");return a
def cache():
    c=read(D/"overview-cache.json",5*1024**2)
    age=(dt.datetime.now(dt.timezone.utc)-dt.datetime.fromisoformat(c["utc"])).total_seconds()
    need(0<=age<=360,"private cache stale")
    return c
def test_track():
    # Fixed local aggregate reports. No file names, raw test rows, image IDs,
    # hashes of private images or contributor metadata exposed to browser.
    reports={
        "t01":("t01-jpeg-integrity-v1","albumist-t01-jpeg-integrity-v1",("tested_real_dev_images","synthetic_corruption_cases","holdout_used","scientific_release")),
        "groups":("archive-groups-v1","albumist-archive-groups-v1",("provisional_groups","verified_unique_objects","independent_source_holdout_verified","holdout_scored","reference_and_split_pending","largest_group","objects_with_contributor_key")),
        "references":("archive-reference-v1","albumist-archive-reference-v1",("candidate_label_rows","label_classes","unique_matched_objects","malformed_label_rows","contradictory_hash_class_pairs","reference_and_split_pending"))
    }
    result={}
    for key,(folder,schema,fields) in reports.items():
        try:
            raw=read(R/folder/"status.json",2*1024**2)
            need(raw.get("schema")==schema,"test schema")
            row=safe_fields(raw,("schema","status","utc","admitted_images","model_tests_authorized")+fields)
            if key=="t01" and isinstance(raw.get("arms"),dict):
                arms={}
                for name in ("jpeg_magic","pillow_verify","pillow_full_decode"):
                    v=raw["arms"].get(name)
                    if not isinstance(v,dict):continue
                    a=safe_fields(v,("tp","tn","fp","fn","false_accept_rate","false_reject_rate","elapsed_seconds"))
                    # Counter omitted zero counts in successful producer.
                    if raw.get("status")=="T01_DEV_COMPARISON_VERIFIED" and all(type(a.get(k,0)) is int and a.get(k,0)>=0 for k in ("tp","tn","fp","fn")):
                        for k in ("tp","tn","fp","fn"):a.setdefault(k,0)
                        need(a["tp"]+a["fn"]==raw["tested_real_dev_images"] and a["tn"]+a["fp"]==raw["synthetic_corruption_cases"],"test counts")
                        need(0<=a["false_accept_rate"]<=1 and 0<=a["false_reject_rate"]<=1,"rate")
                        arms[name]=a
                row["arms"]=arms
            if key=="groups":
                for field in ("split_image_counts","split_group_counts"):
                    v=raw.get(field)
                    if isinstance(v,dict):
                        row[field]={k:v[k] for k in ("dev","validation","holdout_provisional") if type(v.get(k)) is int and 0<=v[k]<=250000}
            result[key]=row
        except (OSError,ValueError,TypeError,KeyError):continue
    return result

def overview():
    out={"schema":"albumist-mission-control-v2","master":live_master(),"corpus":corpus(),"test_track":test_track(),"test_evidence":[],"queue":None,"receipts":None,"providers":{},"cache_utc":None}
    try:
        c=cache()
        for k in ("queue","receipts","providers","test_evidence"):out[k]=c[k]
        out["cache_utc"]=c["utc"]
    except Exception:pass
    return out
class Handler(http.server.BaseHTTPRequestHandler):
    server_version="MissionControl"
    sys_version=""
    def log_message(self,*a):pass
    def send(self,status,data,mime):
        self.send_response(status);self.send_header("Content-Type",mime);self.send_header("Content-Length",str(len(data)));self.send_header("Cache-Control","no-store");self.send_header("X-Content-Type-Options","nosniff");self.send_header("X-Frame-Options","DENY");self.send_header("Referrer-Policy","no-referrer");self.send_header("Content-Security-Policy","default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; img-src data:; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'");self.end_headers();self.wfile.write(data)
    def do_GET(self):
        host=self.headers.get("Host","").lower()
        if not (host in (f"127.0.0.1:{PORT}",f"localhost:{PORT}","127.0.0.1","localhost") or re.fullmatch(r"[a-z0-9-]+(?:\.[a-z0-9-]+)+\.ts\.net(?::443)?",host)):
            self.send(403,b"Forbidden","text/plain");return
        parsed=urllib.parse.urlsplit(self.path)
        if parsed.scheme or parsed.netloc:
            self.send(400,b"Bad request","text/plain");return
        path=parsed.path
        # Permit top-level navigation to HTML, not cross-site API access or embedding.
        if self.headers.get("Sec-Fetch-Site")=="cross-site" and not (path in ("/","/index.html") and self.headers.get("Sec-Fetch-Mode")=="navigate" and self.headers.get("Sec-Fetch-Dest")=="document"):
            self.send(403,b"Forbidden","text/plain");return
        try:
            if path in ("/","/index.html"):
                self.send(200,HTML_PATH.read_bytes(),"text/html; charset=utf-8");return
            if path=="/health":x={"service":"albumist-mission-control-v2","bind":"loopback","utc":utc()}
            elif path=="/api/overview":x=overview()
            elif path=="/api/master":x=live_master()
            elif path=="/api/archive":x=archive()
            elif path in ("/api/queue","/api/receipts"):x=cache()[path.rsplit("/",1)[1]]
            else:self.send(404,b"Not found","text/plain");return
            self.send(200,json.dumps(x,sort_keys=True,allow_nan=False).encode(),"application/json")
        except Exception:self.send(503,b'{"error":"source_unavailable"}',"application/json")
    def do_POST(self):self.send(405,b"Read only","text/plain")
class HTTP(http.server.HTTPServer):
    allow_reuse_address=True
    def get_request(self):
        s,a=super().get_request();s.settimeout(4);return s,a
def serve():
    with (D/"service.lock").open("a") as lock:
        try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        except BlockingIOError:return 0
        http=HTTP(("127.0.0.1",PORT),Handler);http.timeout=1
        next_pull=0
        child=None
        while True:
            if time.monotonic()>=next_pull and (child is None or child.poll() is not None):
                child=subprocess.Popen(["/usr/bin/timeout","--kill-after=3","45",sys.executable,str(D/"server.py"),"--pull"],stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,close_fds=True)
                next_pull=time.monotonic()+120
            try:http.handle_request()
            except (OSError,ConnectionError):pass
def publish(out):
    with tempfile.TemporaryDirectory(prefix="mission-control-receipt-",dir=str(R)) as tmp:
        repo=Path(tmp)/"repo";r=porcelain.clone(t.REMOTE,str(repo),branch="main",ssh_command=t.SSH);r.close()
        dest=repo/"oracle-mission-control-v32.json";need(not dest.is_symlink(),"unsafe target")
        dest.write_text(json.dumps(out,sort_keys=True,indent=2)+"\n")
        porcelain.add(str(repo),paths=[str(dest)])
        ident=b"Albumist Oracle Master <oracle-master@users.noreply.github.com>"
        commit=porcelain.commit(str(repo),message=b"Private dashboard extensible test evidence receipt",author=ident,committer=ident)
        ref=b"refs/heads/oracle-mission-control-v32"
        porcelain.push(str(repo),t.REMOTE,refspecs=[t.BRANCH+b":"+ref],ssh_command=t.SSH)
        client,path=get_transport_and_path(t.REMOTE,ssh_command=t.SSH)
        need(client.get_refs(path).get(ref)==commit,"report readback")
def gitblob(raw):
    return hashlib.sha1(("blob %d"%len(raw)).encode()+b"\0"+raw).hexdigest()
def httpcheck(port,stage=False):
    base=f"http://127.0.0.1:{port}"
    def req(p,code=200,headers=None,method="GET"):
        h={"Host":"localhost"};h.update(headers or {})
        try:
            with urllib.request.urlopen(urllib.request.Request(base+p,headers=h,method=method),timeout=5) as f:
                need(f.status==code,"HTTP status");return f.read()
        except urllib.error.HTTPError as e:
            need(e.code==code,"HTTP error status");return b""
    need(gitblob(req("/"))==BLOB,"HTML source")
    need(gitblob(req("/?utm_source=chatgpt.com",headers={"Sec-Fetch-Site":"cross-site","Sec-Fetch-Mode":"navigate","Sec-Fetch-Dest":"document"}))==BLOB,"query navigation")
    need(json.loads(req("/health"))["service"]=="albumist-mission-control-v2","health")
    x=json.loads(req("/api/overview"))
    need(x["schema"]=="albumist-mission-control-v2" and x["master"]["logical_cpus"]>0 and x["master"]["memory_total_gib"]>0 and x["master"]["root_total_gib"]>0,"measurements")
    need(x["corpus"].get("catalog",{}).get("verified_unique_objects")==31902,"catalog evidence")
    need(x["providers"].get("kaggle",{}).get("auth_verified") is True,"provider evidence")
    tr=x["test_track"];j=tr["t01"];g=tr["groups"];ref=tr["references"]
    need(j["status"]=="T01_DEV_COMPARISON_VERIFIED" and j["tested_real_dev_images"]==512 and j["synthetic_corruption_cases"]==1024 and len(j["arms"])==3 and j["arms"]["pillow_full_decode"]["fp"]==0 and j["arms"]["jpeg_magic"]["fp"]==512,"T01 actual evidence")
    need(g["status"]=="PROVISIONAL_GROUPS_VERIFIED" and sum(g["split_image_counts"].values())==31902 and ref["candidate_label_rows"]==92434,"group/reference evidence")
    need("raw_results_sha256" not in j and "source_pins" not in ref,"aggregate only")
    need(x["queue"]["schema"]=="albumist-private-task-v1","queue")
    feed={e["id"]:e for e in x["test_evidence"]}
    a=feed["t01-exif-png-development-v1"];b=feed["t02-ontology-group-support-v1"];k=feed["t02-kaggle-score-benchmark-v1"]
    need(a["status"]=="verified" and a["metrics"]["orientation_cases"]==512 and a["metrics"]["png_lossless_correct"]==64 and len(a["methods"])==3,"T01 new evidence")
    need(b["status"]=="verified" and b["kind"]=="reference" and b["metrics"]["eligible_provisional_classes"]==211,"T02 reference evidence")
    need(k["status"] in ("blocked","queued","running","verified","failed") and k["kind"]=="kernel","T02 kernel evidence")
    req("/api/overview",403,{"Sec-Fetch-Site":"cross-site"})
    req("/",403,{"Host":"example.invalid"})
    req("/api/no-such",404);req("/../logs_deploy",404);req("/api/overview",405,method="POST")
    req("/api/queue");req("/api/receipts");req("/api/master");req("/api/archive")
    return 19
def service_pids():
    out=[]
    for p in Path("/proc").iterdir():
        if not p.name.isdigit():continue
        try:
            if p.stat().st_uid!=os.getuid():continue
            cmd=(p/"cmdline").read_bytes().split(b"\0")
            if len(cmd)==4 and cmd[1]==os.fsencode(str(D/"server.py")) and cmd[2]==b"--serve":out.append(int(p.name))
        except (OSError,PermissionError):continue
    return out
def stop_web():
    ids=service_pids();need(len(ids)<=1,"multiple web processes")
    for pid in ids:
        need(pid in service_pids(),"process changed")
        os.kill(pid,signal.SIGTERM)
    end=time.monotonic()+6
    while service_pids() and time.monotonic()<end:time.sleep(.1)
    need(not service_pids(),"web process did not exit")
def start_web():
    with (D/"service.log").open("ab") as log:
        subprocess.Popen([sys.executable,str(D/"server.py"),"--serve"],stdin=subprocess.DEVNULL,stdout=log,stderr=log,start_new_session=True,close_fds=True)
    time.sleep(2)
def upgrade():
    global HTML_PATH
    need(os.getuid()!=0 and D.is_dir() and not D.is_symlink(),"scope")
    need(dt.datetime.now(dt.timezone.utc)<t.DEADLINE,"deadline")
    os.umask(0o077)
    backup=D/"upgrade-v32-evidence-v1"
    backup.mkdir(mode=0o700)
    legacy=(D/"server.py").read_bytes();prior_html=(D/"index.html").read_bytes()
    need(gitblob(legacy)==LEGACY_BLOB and gitblob(prior_html)==LEGACY_HTML,"unexpected installed source; no change")
    need(len(service_pids())==1,"legacy web process not identified")
    atomic(backup/"server-v31.py",legacy);atomic(backup/"index-v31.html",prior_html)
    source=Path(__file__).read_bytes();compile(source,"server-v2.py","exec")
    with tempfile.TemporaryDirectory(prefix="mission-upgrade-read-",dir=str(D)) as tmp:
        repo=Path(tmp)/"repo";r=porcelain.clone(t.REMOTE,str(repo),branch="main",ssh_command=t.SSH);r.close()
        p=repo/"mission-control"/"index-v32.html";need(p.is_file() and not p.is_symlink() and p.stat().st_size<100000,"HTML source")
        html=p.read_bytes();need(gitblob(html)==BLOB,"HTML integrity")
        need(b"/api/overview" in html and b"github_pat_" not in html and b"api.github.com" not in html,"HTML contract")
        atomic(backup/"index-v32.html",html)
        q,rec=get_queue(repo)
        for k,v in rec["tasks"].items():rec["tasks"][k]=safe_fields(v,("status","exit_code","finished_utc","commit","utc"))
        dump(D/"overview-cache.json",{"utc":utc(),"queue":q,"receipts":rec,"providers":provider_snapshot(repo),"test_evidence":test_evidence(repo)})
    # Exercise staged handler on a temporary loopback-only test port before replacing anything.
    HTML_PATH=backup/"index-v32.html"
    test=HTTP(("127.0.0.1",0),Handler)
    thread=threading.Thread(target=test.serve_forever,daemon=True);thread.start()
    try:checks=httpcheck(test.server_port,True)
    finally:test.shutdown();test.server_close();thread.join(timeout=3);HTML_PATH=D/"index.html"
    changed=False
    try:
        changed=True;stop_web()
        atomic(D/"server.py",source);atomic(D/"index.html",html)
        start_web()
        checks+=httpcheck(PORT)
        cron=subprocess.check_output(["crontab","-l"],text=True,timeout=5)
        need("# albumist-mission-control-v1" in cron and str(D/"server.py") in cron,"existing watchdog")
    except Exception:
        if changed:
            stop_web();atomic(D/"server.py",legacy);atomic(D/"index.html",prior_html);start_web()
        raise
    publish(dict(schema="albumist-mission-control-deployment-v32",status="TEST_EVIDENCE_HTTP_VERIFIED",utc=utc(),port=PORT,bind="127.0.0.1",checks=checks,source_blob=BLOB,watchdog_verified=True,old_version_backup=True,public_exposure=False,browser_credentials_required=False,read_only=True,query_navigation_verified=True,test_track_verified=True,test_evidence_verified=True,local_reports=3,web_service_restarted=True,server_restarted=False))
    print("MISSION_CONTROL_TEST_EVIDENCE_HTTP_VERIFIED")
if __name__=="__main__":
    if sys.argv[1:]==["--serve"]:sys.exit(serve())
    elif sys.argv[1:]==["--pull"]:pull()
    else:
        try:upgrade()
        except Exception as e:
            # Keep diagnostics local; never export credentials or raw logs.
            print("V32_EVIDENCE_FAILED",type(e).__name__,str(e) if isinstance(e,ValueError) else "",file=sys.stderr)
            raise
