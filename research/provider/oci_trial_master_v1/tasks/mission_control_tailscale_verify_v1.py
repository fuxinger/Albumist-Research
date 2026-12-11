"""Verify owner-activated private HTTPS and persist only the existing daemon watchdog."""
import os,sys,subprocess,json,time,re,tempfile,datetime as dt
from pathlib import Path
from urllib.parse import urlsplit
R=Path.home()/".albumist-oci"
D=R/"mission-control-v1"/"tailscale"
sys.path.insert(0,str(R))
import telemetry as t
from dulwich import porcelain
from dulwich.client import get_transport_and_path
def need(ok,msg):
    if not ok:raise ValueError(msg)
def cmd(*args,timeout=10):
    return subprocess.run([str(D/"tailscale"),"--socket="+str(D/"ts.sock"),*args],capture_output=True,text=True,timeout=timeout)
def status():
    p=cmd("status","--json")
    if p.returncode!=0:return None
    return json.loads(p.stdout)
def publish(x):
    with tempfile.TemporaryDirectory(prefix="mission-ts-recover-",dir=str(R)) as tmp:
        repo=Path(tmp)/"repo";r=porcelain.clone(t.REMOTE,str(repo),branch="main",ssh_command=t.SSH);r.close()
        dest=repo/"oracle-mission-tailscale-verify-v1.json";need(not dest.is_symlink(),"unsafe target")
        dest.write_text(json.dumps(x,sort_keys=True,indent=2)+"\n")
        porcelain.add(str(repo),paths=[str(dest)])
        ident=b"Albumist Oracle Master <oracle-master@users.noreply.github.com>"
        commit=porcelain.commit(str(repo),message=b"Private dashboard connectivity recovery",author=ident,committer=ident)
        ref=b"refs/heads/oracle-mission-tailscale-verify-v1"
        porcelain.push(str(repo),t.REMOTE,refspecs=[t.BRANCH+b":"+ref],ssh_command=t.SSH)
        client,path=get_transport_and_path(t.REMOTE,ssh_command=t.SSH)
        need(client.get_refs(path).get(ref)==commit,"report readback")
def main():
    report={"schema":"albumist-private-access-verification-v1","utc":dt.datetime.now(dt.timezone.utc).isoformat(),"remote_device_test":False}
    stage="preflight"
    try:
        need(os.getuid()!=0 and D.is_dir(),"scope")
        need((D/"tailscaled.state").is_file() and (D/"tailscaled.state").stat().st_size>0,"no existing enrollment state")
        stage="daemon"
        if status() is None:
            with (D/"daemon-recovery.log").open("ab") as log:
                subprocess.Popen(["bash",str(D/"daemon.sh")],stdin=subprocess.DEVNULL,stdout=log,stderr=log,start_new_session=True,close_fds=True)
            for i in range(12):
                time.sleep(1)
                if status() is not None:break
        s=status()
        need(s is not None,"daemon unavailable")
        report["daemon_running"]=True
        report["backend_state"]=s.get("BackendState")
        if s.get("BackendState")!="Running":
            report["status"]="OWNER_LOGIN_REQUIRED";publish(report);return 75
        # Reuse only the authenticated existing node. Do not start a new login.
        stage="serve"
        p=cmd("serve","status","--json")
        need(p.returncode==0,"serve config unavailable")
        config=json.loads(p.stdout or "{}")
        need(not any((config.get("AllowFunnel") or {}).values()),"public funnel forbidden")
        def valid(c):
            return any(h.get("Proxy","").rstrip("/")=="http://127.0.0.1:8765" for w in (c.get("Web") or {}).values() for h in (w.get("Handlers") or {}).values())
        if not valid(config):
            report["status"]="HTTPS_PROXY_NOT_CONFIRMED";publish(report);return 75
        p=cmd("serve","status","--json");need(p.returncode==0,"serve verification")
        config=json.loads(p.stdout or "{}")
        need(valid(config) and not any((config.get("AllowFunnel") or {}).values()),"private proxy verification")
        name=(s.get("Self") or {}).get("DNSName","").rstrip(".")
        need(re.fullmatch(r"[a-z0-9-]+(?:\.[a-z0-9-]+)+\.ts\.net",name),"hostname unavailable")
        report.update(status="PRIVATE_SERVE_CONFIGURED",https_url="https://"+name,public_funnel=False)
        stage="local_http"
        import urllib.request
        with urllib.request.urlopen("http://127.0.0.1:8765/health",timeout=4) as response:
            need(json.load(response)["service"]=="albumist-mission-control-v1","local dashboard unavailable")
        report["local_http_verified"]=True
        stage="watchdog"
        c=subprocess.run(["crontab","-l"],capture_output=True,text=True,timeout=5);need(c.returncode==0,"cron read")
        marker="# albumist-mission-control-tailscale-v1"
        line=f"*/5 * * * * {D}/daemon.sh >/dev/null 2>&1 {marker}"
        if marker not in c.stdout:
            subprocess.run(["crontab","-"],input=c.stdout.rstrip("\n")+"\n"+line+"\n",text=True,check=True,timeout=5)
        need(any(marker in x for x in subprocess.check_output(["crontab","-l"],text=True,timeout=5).splitlines()),"watchdog readback")
        report["watchdog_verified"]=True
        report["status"]="PRIVATE_HTTPS_CONFIG_VERIFIED"
        publish(report);return 0
    except Exception as e:
        report.update(status="RECOVERY_BLOCKED",stage=stage,error_type=type(e).__name__)
        publish(report);return 75
if __name__=="__main__":sys.exit(main())
