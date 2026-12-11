"""Atomic HTML-only visual upgrade on existing private Mission Control v2.
No restart, no root, no changes to service, Tailscale, cron, or research files.
"""
import datetime as dt, hashlib, json, os, sys, tempfile, urllib.request, urllib.error
from pathlib import Path
R=Path.home()/".albumist-oci"
D=R/"mission-control-v1"
OLD="ee939ea4e08d23fb376092c2bf0f7f2ed1b0ade1"
NEW="dda0d030b5ea853997443dcb82c25452015ee7c8"
SERVER="9f764cdf3db090621dcc21602d90ca6157412178"
sys.path.insert(0,str(R))
import telemetry as t
from dulwich import porcelain
from dulwich.client import get_transport_and_path
def need(ok,msg):
    if not ok:raise ValueError(msg)
def blob(b):return hashlib.sha1(("blob %d"%len(b)).encode()+b"\0"+b).hexdigest()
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
        dest=repo/"oracle-mission-control-v3.json";need(not dest.is_symlink(),"receipt path")
        dest.write_text(json.dumps(out,sort_keys=True,indent=2)+"\n")
        porcelain.add(str(repo),paths=[str(dest)])
        ident=b"Albumist Oracle Master <oracle-master@users.noreply.github.com>"
        commit=porcelain.commit(str(repo),message=b"Visual dashboard upgrade receipt",author=ident,committer=ident)
        ref=b"refs/heads/oracle-mission-control-v3"
        porcelain.push(str(repo),t.REMOTE,refspecs=[t.BRANCH+b":"+ref],ssh_command=t.SSH)
        client,path=get_transport_and_path(t.REMOTE,ssh_command=t.SSH)
        need(client.get_refs(path).get(ref)==commit,"report readback")
def main():
    need(os.getuid()!=0 and D.is_dir() and not D.is_symlink(),"scope")
    need(dt.datetime.now(dt.timezone.utc)<t.DEADLINE,"deadline")
    os.umask(0o077)
    p=D/"index.html";server=D/"server.py"
    need(p.is_file() and not p.is_symlink() and server.is_file() and not server.is_symlink(),"installed paths")
    old=p.read_bytes()
    need(blob(old)==OLD and blob(server.read_bytes())==SERVER,"installed source mismatch")
    checks=check(OLD)
    with tempfile.TemporaryDirectory(prefix="mission-visual-read-",dir=str(D)) as tmp:
        repo=Path(tmp)/"repo";r=porcelain.clone(t.REMOTE,str(repo),branch="main",ssh_command=t.SSH);r.close()
        src=repo/"mission-control"/"index-v3.html"
        need(src.is_file() and not src.is_symlink() and src.stat().st_size<100000,"source bounds")
        new=src.read_bytes()
        need(blob(new)==NEW and b"/api/overview" in new and b"desktop-map" in new and b"mobile-map" in new and b"github_pat_" not in new and b"api.github.com" not in new,"source integrity")
    backup=D/"visual-v3-backup";backup.mkdir(mode=0o700)
    atomic(backup/"index-v2.html",old)
    try:
        atomic(p,new);checks+=check(NEW)
        need(blob(server.read_bytes())==SERVER,"backend changed")
    except Exception:
        atomic(p,old);check(OLD);raise
    publish(dict(schema="albumist-mission-control-visual-v3",status="VISUAL_V3_HTTP_VERIFIED",utc=dt.datetime.now(dt.timezone.utc).isoformat(),source_blob=NEW,checks=checks,previous_html_backup=True,web_service_restarted=False,server_restarted=False,backend_unchanged=True,public_exposure=False,read_only=True))
    print("MISSION_CONTROL_VISUAL_V3_HTTP_VERIFIED")
if __name__=="__main__":main()
