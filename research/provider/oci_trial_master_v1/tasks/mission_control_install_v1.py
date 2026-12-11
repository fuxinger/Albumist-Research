"""Install the owner's private read-only dashboard on existing OCI master.
No root, no public listener, no new cloud resources, no credentials sent to browser.
The dedicated web service and its watchdog are not research dispatchers.
"""
import datetime as dt, fcntl, hashlib, http.server, json, os, re, shutil, socket, subprocess, sys, tempfile, time, urllib.request
from pathlib import Path
R=Path.home()/".albumist-oci"
D=R/"mission-control-v1"
PORT=8765
BLOB="08fed5f71daa94f07e47c6f1ec567449135b60c0"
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
def web_source(raw):
    need(hashlib.sha1(("blob %d"%len(raw)).encode()+b"\0"+raw).hexdigest()==BLOB,"dashboard integrity")
    s=raw.decode()
    def replace(old,new):
        nonlocal s
        need(s.count(old)==1,"unexpected frontend source")
        s=s.replace(old,new,1)
    replace("connect-src https://api.github.com","connect-src 'self'")
    start=s.index('async function api(');end=s.index('async function refresh()',start)
    s=s[:start]+"""async function api(path,ref,optional=false){const key=({'oracle-master-status.json':'master','oracle-task-queue.json':'queue','oracle-task-receipts.json':'receipts','oracle-corpus-reconcile-resume-v2.json':'archive'})[path];if(!key)throw Error('Unbekannte Quelle');const r=await fetch('/api/'+key,{cache:'no-store',credentials:'same-origin',signal:controller?.signal});if(optional&&r.status===404)return null;if(!r.ok)throw Error('Server HTTP '+r.status);return await r.json()}
"""+s[end:]
    start=s.index('<dialog class="dialog" id="connectDialog">');end=s.index('</dialog>',start)+len('</dialog>')
    s=s[:start]+"""<dialog class="dialog" id="connectDialog"><h2>Privater Oracle-Zugriff</h2><p>Die Verbindung wird serverseitig hergestellt. Keine Zugangsdaten im Browser.</p><input id="token" type="hidden"><p id="connectMsg"></p><button id="cancelConnect">Schließen</button><button id="doConnect">Verbinden</button></dialog>"""+s[end:]
    start=s.index("$('connectBtn').onclick=");end=s.index("$('refreshBtn').onclick=",start)
    s=s[:start]+"""$('connectBtn').onclick=()=>{if(connected){disconnect();return}token='server';paused=false;refresh()};$('cancelConnect').onclick=()=>$('connectDialog').close();$('doConnect').onclick=()=>{token='server';refresh()};
"""+s[end:]
    replace("Nur Arbeitsspeicher der Seite","Keine Zugangsdaten im Browser")
    replace("Privater Browser · keine Tracker · keine Alarme","Privater Oracle-Server · keine Tracker · keine Alarme")
    replace("Der Browser liest nur JSON-Messwerte.","Der Oracle-Server liefert ausschließlich ausgewählte JSON-Messwerte.")
    need(s.endswith("</script></body></html>\n"),"unexpected document ending")
    s=s.replace("</script></body></html>","token='server';refresh();\n</script></body></html>")
    need("Authorization:'Bearer '+token" not in s and "github_pat_" not in s,"browser credential path remained")
    return s.encode()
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
def pull():
    # A separate bounded read-only clone; no credentials served, no write to Git.
    with tempfile.TemporaryDirectory(prefix="mission-read-",dir=str(D)) as tmp:
        repo=Path(tmp)/"repo"
        r=porcelain.clone(t.REMOTE,str(repo),branch="main",ssh_command=t.SSH);r.close()
        q,rec=get_queue(repo)
        dump(D/"queue.json",q);dump(D/"receipts.json",rec)
        dump(D/"cache.json",{"utc":utc()})
def live_master():
    d=t.read_status();status=d.get("status")
    if status not in ("READY","BLOCKED","EXPIRED"):status="UNKNOWN"
    return dict(schema="albumist-oci-telemetry-v1",utc=utc(),bridge_status=status,logical_cpus=os.cpu_count(),root_free_gib=round(shutil.disk_usage("/").free/2**30,2),architecture=os.uname().machine,scope="direct local measurement; no raw logs")
def archive():
    # The latest verified local terminal report is fixed to the current archive.
    p=R/"archive-reconcile-resume-v2"/"status.json"
    s=read(p)
    need(s.get("schema")=="albumist-archive-reconcile-resume-v2" and type(s.get("committed_bytes")) is int and s["archive_size_bytes"]==6445457585 and 0<=s["committed_bytes"]<=s["archive_size_bytes"],"archive schema")
    return {k:s[k] for k in ("schema","status","utc","archive_size_bytes","committed_bytes","publisher_md5_verified","structure_verified","admitted_images","model_tests_authorized") if k in s}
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
        if self.headers.get("Sec-Fetch-Site")=="cross-site":
            self.send(403,b"Forbidden","text/plain");return
        try:
            if self.path in ("/","/index.html"):
                self.send(200,(D/"index.html").read_bytes(),"text/html; charset=utf-8");return
            if self.path=="/health":
                x={"service":"albumist-mission-control-v1","bind":"loopback","utc":utc(),"cache":read(D/"cache.json")}
            elif self.path=="/api/master":x=live_master()
            elif self.path=="/api/archive":x=archive()
            elif self.path in ("/api/queue","/api/receipts"):
                cache=read(D/"cache.json");age=(dt.datetime.now(dt.timezone.utc)-dt.datetime.fromisoformat(cache["utc"])).total_seconds()
                need(0<=age<=360,"private cache stale")
                x=read(D/(self.path.split("/")[-1]+".json"))
            else:self.send(404,b"Not found","text/plain");return
            self.send(200,json.dumps(x,sort_keys=True).encode(),"application/json")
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
def probe():
    def req(p):
        with urllib.request.urlopen(f"http://127.0.0.1:{PORT}"+p,timeout=4) as f:return f.read()
    need(b"token='server';refresh();" in req("/"),"web source")
    for p,schema in (("/api/master","albumist-oci-telemetry-v1"),("/api/queue","albumist-private-task-v1"),("/api/receipts","albumist-private-receipts-v1"),("/api/archive","albumist-archive-reconcile-resume-v2")):
        need(json.loads(req(p))["schema"]==schema,"api probe")
    need(json.loads(req("/health"))["bind"]=="loopback","health")
    for p in ("/../../logs_deploy","/logs_deploy","/api/unknown"):
        try:req(p)
        except urllib.error.HTTPError as e:need(e.code==404,"unexpected path status")
        else:raise ValueError("unexpected path access")
    return 8
def publish(out):
    with tempfile.TemporaryDirectory(prefix="mission-control-receipt-",dir=str(R)) as tmp:
        repo=Path(tmp)/"repo";r=porcelain.clone(t.REMOTE,str(repo),branch="main",ssh_command=t.SSH);r.close()
        dest=repo/"oracle-mission-control-v1.json";need(not dest.is_symlink(),"unsafe target")
        dest.write_text(json.dumps(out,sort_keys=True,indent=2)+"\n")
        porcelain.add(str(repo),paths=[str(dest)])
        ident=b"Albumist Oracle Master <oracle-master@users.noreply.github.com>"
        commit=porcelain.commit(str(repo),message=b"Private dashboard server receipt",author=ident,committer=ident)
        ref=b"refs/heads/oracle-mission-control-v1"
        porcelain.push(str(repo),t.REMOTE,refspecs=[t.BRANCH+b":"+ref],ssh_command=t.SSH)
        client,path=get_transport_and_path(t.REMOTE,ssh_command=t.SSH)
        need(client.get_refs(path).get(ref)==commit,"report readback")
def install():
    need(os.getuid()!=0,"no root")
    need(dt.datetime.now(dt.timezone.utc)<t.DEADLINE,"trial deadline")
    os.umask(0o077)
    D.mkdir(mode=0o700) # no overwrite or repeat on ambiguous failure
    shutil.copyfile(__file__,D/"server.py")
    with tempfile.TemporaryDirectory(prefix="mission-install-",dir=str(D)) as tmp:
        repo=Path(tmp)/"repo";r=porcelain.clone(t.REMOTE,str(repo),branch="main",ssh_command=t.SSH);r.close()
        p=repo/"mission-control"/"index.html";need(p.is_file() and not p.is_symlink() and p.stat().st_size<100000,"source")
        atomic(D/"index.html",web_source(p.read_bytes()))
        q,rec=get_queue(repo);dump(D/"queue.json",q);dump(D/"receipts.json",rec);dump(D/"cache.json",{"utc":utc()})
    archive()
    with (D/"service.log").open("ab") as log:
        proc=subprocess.Popen([sys.executable,str(D/"server.py"),"--serve"],stdin=subprocess.DEVNULL,stdout=log,stderr=log,start_new_session=True,close_fds=True)
    time.sleep(2);need(proc.poll() is None,"server start")
    checks=probe()
    c=subprocess.run(["crontab","-l"],capture_output=True,text=True,timeout=5,env=dict(os.environ,LC_ALL="C"))
    need(c.returncode==0,"crontab unavailable")
    marker="# albumist-mission-control-v1"
    need(marker not in c.stdout,"duplicate service")
    import shlex
    cmd=" ".join(shlex.quote(x) for x in [sys.executable,str(D/"server.py"),"--serve"])
    # Watchdog starts only this loopback service; flock prevents concurrent instances.
    line=f"*/5 * * * * {cmd} >/dev/null 2>&1 {marker}"
    new=c.stdout.rstrip("\n")+"\n"+line+"\n"
    subprocess.run(["crontab","-"],input=new,text=True,timeout=5,check=True)
    need(line in subprocess.check_output(["crontab","-l"],text=True,timeout=5).splitlines(),"watchdog readback")
    publish(dict(schema="albumist-mission-control-deployment-v1",status="LOOPBACK_HTTP_VERIFIED",utc=utc(),port=PORT,bind="127.0.0.1",checks=checks,watchdog_verified=True,public_exposure=False,remote_access_verified=False,browser_credentials_required=False,source_blob=BLOB))
    print("MISSION_CONTROL_LOOPBACK_VERIFIED")
if __name__=="__main__":
    if sys.argv[1:]==["--serve"]:sys.exit(serve())
    elif sys.argv[1:]==["--pull"]:pull()
    else:install()
