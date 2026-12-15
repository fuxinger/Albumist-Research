"""A138-DASHBOARD/r1: exact private V3.3 HTML-only upgrade.
No service restart, backend, cron, network or rights change. Run once after A136 transport acceptance; control lane only, no compute.
"""
import datetime as dt, hashlib, json, os, signal, shutil, sys, tempfile, urllib.request, urllib.error
from pathlib import Path
R=Path.home()/".albumist-oci"
D=R/"mission-control-v1"
OLD="71f8251e4c7e37294e1e07b92d80f601c4c58e1f"
NEW="028b37553bff2572ca881a70a34093afac1b94db"
SERVER="45b1a6943f6079d33142636f48c3ebddda89c3ff"
CANDIDATE="79d207b1ee0d0f498bc3168f3ef8c3c4fd391beb"
CANDIDATE_BRANCH="chatgpt/mission-control-v33-linux"
DEADLINE=dt.datetime(2026,12,21,15,23,tzinfo=dt.timezone.utc)
sys.path.insert(0,str(R))
import telemetry as t
from dulwich import porcelain
from dulwich.client import get_transport_and_path
def need(ok,msg):
    if not ok:raise ValueError(msg)
def blob(b):return hashlib.sha1(("blob %d"%len(b)).encode()+b"\0"+b).hexdigest()
def reserve():
    mem = dict((line.split(":",1)[0], int(line.split(":",1)[1].split()[0])) for line in Path("/proc/meminfo").read_text().splitlines() if line.startswith("MemAvailable:"))
    need(mem.get("MemAvailable", 0) >= 8 * 1024**2, "RAM reserve")
    need(shutil.disk_usage(D).free >= 15 * 1024**3, "disk reserve")
def gate():
    need(dt.datetime.now(dt.timezone.utc)+dt.timedelta(seconds=180)<min(DEADLINE,t.DEADLINE),"deadline")
    need(not any((R/n).exists() or (R/n).is_symlink() for n in ("a136.stop","a138.stop")),"stop")
def owned_file(p,limit=100000):
    need(p.is_file() and not p.is_symlink() and p.stat().st_uid==os.getuid() and p.stat().st_size<=limit,"unsafe file")
    return p.read_bytes()
def atomic(p,b):
    fd,n=tempfile.mkstemp(dir=str(p.parent))
    try:
        with os.fdopen(fd,"wb") as f:f.write(b);f.flush();os.fsync(f.fileno())
        os.replace(n,p)
    finally:
        if os.path.exists(n):os.unlink(n)
def req(path,code=200,headers=None,method="GET"):
    h={"Host":"localhost"};h.update(headers or {})
    try:
        with urllib.request.urlopen(urllib.request.Request("http://127.0.0.1:8765"+path,headers=h,method=method),timeout=5) as f:
            need(f.status==code,"HTTP status");return f.read()
    except urllib.error.HTTPError as e:
        need(e.code==code,"HTTP error status");return b""
def check(expected):
    need(blob(req("/"))==expected,"HTML readback")
    need(blob(req("/?utm_source=chatgpt.com",headers={"Sec-Fetch-Site":"cross-site","Sec-Fetch-Mode":"navigate","Sec-Fetch-Dest":"document"}))==expected,"query navigation")
    need(json.loads(req("/health"))["service"]=="albumist-mission-control-v2","service identity")
    x=json.loads(req("/api/overview"));need(x["schema"]=="albumist-mission-control-v2" and x["master"]["logical_cpus"]>0,"overview")
    req("/api/overview",403,{"Sec-Fetch-Site":"cross-site"})
    req("/",403,{"Host":"example.invalid"})
    req("/api/unknown",404);req("/api/overview",405,method="POST")
    return 8
def publish(out):
    with tempfile.TemporaryDirectory(prefix="mission-visual-receipt-",dir=str(R)) as tmp:
        repo=Path(tmp)/"repo";r=porcelain.clone(t.REMOTE,str(repo),branch="main",ssh_command=t.SSH);r.close()
        dest=repo/"oracle-mission-control-v33.json";need(not dest.is_symlink(),"receipt path")
        dest.write_text(json.dumps(out,sort_keys=True,indent=2)+"\n")
        porcelain.add(str(repo),paths=[str(dest)])
        ident=b"Albumist Oracle Master <oracle-master@users.noreply.github.com>"
        commit=porcelain.commit(str(repo),message=b"A138 dashboard V3.3 HTML receipt",author=ident,committer=ident)
        ref=b"refs/heads/oracle-mission-control-v33"
        porcelain.push(str(repo),t.REMOTE,refspecs=[t.BRANCH+b":"+ref],ssh_command=t.SSH)
        client,path=get_transport_and_path(t.REMOTE,ssh_command=t.SSH)
        need(client.get_refs(path).get(ref)==commit,"report readback")
def main():
    need(os.getuid()!=0 and D.is_dir() and not D.is_symlink(),"scope")
    gate();reserve()
    os.umask(0o077)
    p=D/"index.html";server=D/"server.py"
    need(p.is_file() and not p.is_symlink() and server.is_file() and not server.is_symlink(),"installed paths")
    old=owned_file(p)
    need(blob(old)==OLD and blob(owned_file(server))==SERVER,"installed source mismatch")
    checks=check(OLD)
    with tempfile.TemporaryDirectory(prefix="mission-v33-read-",dir=str(D)) as tmp:
        repo=Path(tmp)/"repo";r=porcelain.clone(t.REMOTE,str(repo),branch=CANDIDATE_BRANCH,ssh_command=t.SSH)
        try:need(r.head()==CANDIDATE.encode("ascii"),"candidate ref mismatch")
        finally:r.close()
        src=repo/"mission-control"/"index-v32.html"
        need(src.is_file() and not src.is_symlink() and src.stat().st_size<100000,"source bounds")
        new=owned_file(src)
        need(blob(new)==NEW and b"/api/overview" in new and b"desktop-map" in new and b"mobile-map" in new and b'id="collaboration"' in new and b'id="a137-panel"' in new and b"github_pat_" not in new and b"api.github.com" not in new,"source integrity")
    gate();reserve()
    need(blob(owned_file(p))==OLD and blob(owned_file(server))==SERVER,"installed source changed")
    backup=D/"visual-v33-backup";backup.mkdir(mode=0o700)
    atomic(backup/"index-v32.html",old)
    need(blob(owned_file(backup/"index-v32.html"))==OLD,"backup readback")
    def interrupted(*_):raise InterruptedError("task interrupted")
    prior=signal.signal(signal.SIGTERM,interrupted)
    try:
        gate();reserve()
        atomic(p,new);checks+=check(NEW)
        need(blob(owned_file(server))==SERVER,"backend changed")
        gate();reserve()
    except BaseException:
        if blob(owned_file(p))==NEW:
            atomic(p,old);check(OLD)
        else:need(blob(owned_file(p))==OLD,"unexpected HTML during rollback; backup retained")
        raise
    finally:signal.signal(signal.SIGTERM,prior)
    publish(dict(schema="albumist-mission-control-visual-v33",status="VISUAL_V33_HTTP_VERIFIED",utc=dt.datetime.now(dt.timezone.utc).isoformat(),source_blob=NEW,candidate_commit=CANDIDATE,previous_source_blob=OLD,server_blob=SERVER,resource_reserve_checked=True,checks=checks,previous_html_backup=True,web_service_restarted=False,server_restarted=False,backend_unchanged=True,public_exposure=False,read_only=True))
    print("MISSION_CONTROL_VISUAL_V33_HTTP_VERIFIED")
if __name__=="__main__":main()
