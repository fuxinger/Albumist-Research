"""Prepare rootless Tailscale binaries for owner-only private dashboard access.
No account enrollment, daemon start, public exposure, network rules or new resources.
Owner must confirm eligible noncommercial use and a private owner-only tailnet
before running activate.sh through the existing authenticated SSH session.
"""
import datetime as dt, hashlib, json, os, re, shutil, subprocess, sys, tarfile, tempfile, time, urllib.request
from pathlib import Path
R=Path.home()/".albumist-oci"
D=R/"mission-control-v1"/"tailscale"
VERSION="1.102.2"
NAME="tailscale_"+VERSION+"_arm64"
URL="https://dl.tailscale.com/stable/"+NAME+".tgz"
sys.path.insert(0,str(R))
import telemetry as t
from dulwich import porcelain
from dulwich.client import get_transport_and_path
def need(ok,msg):
    if not ok: raise ValueError(msg)
def get(url,p,maxsize):
    with urllib.request.urlopen(url,timeout=12) as r:
        need(r.geturl()==url,"unexpected download redirect")
        n=0
        with p.open("xb") as f:
            while True:
                b=r.read(1024*1024)
                if not b:break
                n+=len(b);need(n<=maxsize,"download size limit");f.write(b)
    need(n>0,"empty download")
def verify_local():
    with urllib.request.urlopen("http://127.0.0.1:8765/health",timeout=4) as f:
        need(json.load(f)["service"]=="albumist-mission-control-v1","dashboard unavailable")
def publish(x):
    with tempfile.TemporaryDirectory(prefix="mission-tailscale-report-",dir=str(R)) as tmp:
        repo=Path(tmp)/"repo";r=porcelain.clone(t.REMOTE,str(repo),branch="main",ssh_command=t.SSH);r.close()
        dest=repo/"oracle-mission-tailscale-prepare-v1.json";need(not dest.is_symlink(),"unsafe target")
        dest.write_text(json.dumps(x,sort_keys=True,indent=2)+"\n")
        porcelain.add(str(repo),paths=[str(dest)])
        ident=b"Albumist Oracle Master <oracle-master@users.noreply.github.com>"
        commit=porcelain.commit(str(repo),message=b"Private access preparation evidence",author=ident,committer=ident)
        ref=b"refs/heads/oracle-mission-tailscale-prepare-v1"
        porcelain.push(str(repo),t.REMOTE,refspecs=[t.BRANCH+b":"+ref],ssh_command=t.SSH)
        client,path=get_transport_and_path(t.REMOTE,ssh_command=t.SSH)
        need(client.get_refs(path).get(ref)==commit,"report readback")
DAEMON=r'''#!/bin/bash
set -euo pipefail
umask 077
D="$(cd -- "$(dirname -- "$0")" && pwd -P)"
exec 9>"$D/daemon.lock"
flock -n 9 || exit 0
exec "$D/tailscaled" --tun=userspace-networking --socket="$D/ts.sock" --state="$D/tailscaled.state" --statedir="$D/state" --port=0
'''
ACTIVATE=r'''#!/bin/bash
set -euo pipefail
umask 077
D="$(cd -- "$(dirname -- "$0")" && pwd -P)"
if [ "$#" -ne 1 ] || [ "$1" != "--owner-only-free-noncommercial" ]; then
  echo "Use only an eligible free noncommercial plan in a private owner-only tailnet. No Funnel, public sharing, subnet routes or Tailscale SSH." >&2
  exit 2
fi
test "$(id -u)" != 0
curl -fsS --max-time 5 http://127.0.0.1:8765/health >/dev/null
mkdir -p -m 700 "$D/state"
if ! "$D/tailscale" --socket="$D/ts.sock" status --json >/dev/null 2>&1; then
  nohup "$D/daemon.sh" </dev/null >/dev/null 2>&1 &
  for i in $(seq 1 15); do
    if "$D/tailscale" --socket="$D/ts.sock" status --json >/dev/null 2>&1; then break; fi
    sleep 1
  done
fi
"$D/tailscale" --socket="$D/ts.sock" up --hostname=research-control --accept-dns=false --accept-routes=false --ssh=false --timeout=5m
# HTTPS consent may require the owner to follow another link and rerun this script.
"$D/tailscale" --socket="$D/ts.sock" serve --bg --https=443 http://127.0.0.1:8765
"$D/tailscale" --socket="$D/ts.sock" serve status
# Do not install the restart entry until the authenticated private Serve command succeeds.
C="$(mktemp "$D/cron.XXXXXX")"
trap 'rm -f -- "$C" "$C.new"' EXIT
crontab -l >"$C"
MARKER='# albumist-mission-control-tailscale-v1'
if ! grep -Fq "$MARKER" "$C"; then
  cat "$C" >"$C.new"
  printf '\n*/5 * * * * %s/daemon.sh >/dev/null 2>&1 %s\n' "$D" "$MARKER" >>"$C.new"
  crontab "$C.new"
fi
echo "Private access configured; verify the printed HTTPS address from your own device."
'''
def main():
    stage="preflight"
    try:
        need(os.getuid()!=0 and os.uname().machine=="aarch64","host scope")
        need(dt.datetime.now(dt.timezone.utc)<t.DEADLINE,"deadline")
        verify_local()
        os.umask(0o077);D.mkdir(mode=0o700)
        with tempfile.TemporaryDirectory(prefix="download-",dir=str(D)) as tmp:
            p=Path(tmp);stage="publisher_digest"
            get(URL+".sha256",p/"digest",1024)
            digest=(p/"digest").read_text().strip().split()[0].lower()
            need(re.fullmatch(r"[a-f0-9]{64}",digest),"publisher digest format")
            stage="package"
            get(URL,p/"package.tgz",100*1024**2)
            h=hashlib.sha256()
            with (p/"package.tgz").open("rb") as f:
                for b in iter(lambda:f.read(1024**2),b""):h.update(b)
            need(h.hexdigest()==digest,"publisher digest mismatch")
            stage="extraction"
            with tarfile.open(p/"package.tgz","r:gz") as a:
                for name in ("tailscale","tailscaled"):
                    m=a.getmember(NAME+"/"+name)
                    need(m.isfile() and 0<m.size<100*1024**2,"unexpected binary")
                    with a.extractfile(m) as src,(D/name).open("xb") as dest:shutil.copyfileobj(src,dest)
                    (D/name).chmod(0o700)
            stage="version"
            for name,args in (("tailscale",["version"]),("tailscaled",["--version"])):
                r=subprocess.run([str(D/name),*args],capture_output=True,text=True,timeout=8)
                need(r.returncode==0 and VERSION in r.stdout+r.stderr,"binary version")
            # Verify relevant flags without starting the daemon or enrolling a node.
            stage="cli_contract"
            for name,args,flags in (("tailscaled",["--help"],("--tun","--socket","--state","--statedir","--port")),("tailscale",["up","--help"],("--accept-dns","--accept-routes","--ssh","--timeout")),("tailscale",["serve","--help"],("--bg","--https"))):
                r=subprocess.run([str(D/name),*args],capture_output=True,text=True,timeout=8)
                need(all(flag in r.stdout+r.stderr for flag in flags),"unsupported CLI flag")
            for name,body in (("daemon.sh",DAEMON),("activate.sh",ACTIVATE)):
                (D/name).write_text(body);(D/name).chmod(0o700)
                subprocess.run(["bash","-n",str(D/name)],check=True,timeout=5)
        publish(dict(schema="albumist-mission-tailscale-preparation-v1",status="BINARIES_VERIFIED_AWAITING_OWNER_ENROLLMENT",utc=dt.datetime.now(dt.timezone.utc).isoformat(),version=VERSION,publisher_sha256_verified=True,daemon_started=False,account_enrolled=False,public_exposure=False,owner_eligibility_required=True,owner_only_tailnet_required=True))
        print("TAILSCALE_PREPARATION_VERIFIED")
    except Exception as e:
        if D.is_dir():publish(dict(schema="albumist-mission-tailscale-preparation-v1",status="PREPARATION_BLOCKED",utc=dt.datetime.now(dt.timezone.utc).isoformat(),stage=stage,error_type=type(e).__name__,daemon_started=False,account_enrolled=False))
        return 75
    return 0
if __name__=="__main__":sys.exit(main())
