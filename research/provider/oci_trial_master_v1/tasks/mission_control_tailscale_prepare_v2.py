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
        dest=repo/"oracle-mission-tailscale-prepare-v2.json";need(not dest.is_symlink(),"unsafe target")
        dest.write_text(json.dumps(x,sort_keys=True,indent=2)+"\n")
        porcelain.add(str(repo),paths=[str(dest)])
        ident=b"Albumist Oracle Master <oracle-master@users.noreply.github.com>"
        commit=porcelain.commit(str(repo),message=b"Private access preparation evidence",author=ident,committer=ident)
        ref=b"refs/heads/oracle-mission-tailscale-prepare-v2"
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
"$D/tailscale" --socket="$D/ts.sock" serve status --json | "$D/../../venv/bin/python" -c 'import json,sys; d=json.load(sys.stdin); assert d.get("Web"), "No HTTPS web proxy"; assert not any(d.get("AllowFunnel",{}).values()), "Public Funnel must remain disabled"; assert any(h.get("Proxy","").rstrip("/")=="http://127.0.0.1:8765" for w in d["Web"].values() for h in w.get("Handlers",{}).values()), "Expected dashboard proxy absent"'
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
    stage="preflight";missing=[]
    try:
        need(os.getuid()!=0 and os.uname().machine=="aarch64","host scope")
        need(dt.datetime.now(dt.timezone.utc)<t.DEADLINE,"deadline")
        verify_local()
        os.umask(0o077)
        need(D.is_dir() and not D.is_symlink(),"existing preparation absent")
        # Previous terminal receipt proves the exact package reached CLI validation
        # only after the publisher SHA256 and both version checks passed.
        with tempfile.TemporaryDirectory(prefix="prior-ts-evidence-",dir=str(R)) as tmp:
            repo=Path(tmp)/"repo";r=porcelain.clone(t.REMOTE,str(repo),branch="oracle-mission-tailscale-prepare-v1",ssh_command=t.SSH);r.close()
            evidence=json.loads((repo/"oracle-mission-tailscale-prepare-v1.json").read_text())
            need(evidence.get("status")=="PREPARATION_BLOCKED" and evidence.get("stage")=="cli_contract" and evidence.get("daemon_started") is False,"prior evidence")
        stage="version"
        digests={}
        for name,args in (("tailscale",["version"]),("tailscaled",["--version"])):
            p=D/name;need(p.is_file() and not p.is_symlink() and p.stat().st_uid==os.getuid() and p.stat().st_mode & 0o077==0,"binary scope")
            r=subprocess.run([str(p),*args],capture_output=True,text=True,timeout=8)
            need(r.returncode==0 and VERSION in r.stdout+r.stderr,"binary version")
            digests[name]=hashlib.sha256(p.read_bytes()).hexdigest()
        stage="cli_contract"
        for name,args,flags in (("tailscaled",["--help"],("tun","socket","state","statedir","port")),("tailscale",["up","--help"],("accept-dns","accept-routes","ssh","timeout")),("tailscale",["serve","--help"],("bg","https"))):
            r=subprocess.run([str(D/name),*args],capture_output=True,text=True,timeout=8)
            # Go's flag package often prints a single leading dash; cobra uses two.
            missing.extend(name+":"+flag for flag in flags if not re.search(r"(?<![A-Za-z0-9_-])--?"+re.escape(flag)+r"(?![A-Za-z0-9_-])",r.stdout+r.stderr))
        need(not missing,"unsupported CLI flag")
        stage="activation_scripts"
        for name,body in (("daemon.sh",DAEMON),("activate.sh",ACTIVATE)):
            p=D/name
            with p.open("x") as f:f.write(body)
            p.chmod(0o700)
            subprocess.run(["bash","-n",str(p)],check=True,timeout=5)
        publish(dict(schema="albumist-mission-tailscale-preparation-v2",status="BINARIES_VERIFIED_AWAITING_OWNER_ENROLLMENT",utc=dt.datetime.now(dt.timezone.utc).isoformat(),version=VERSION,publisher_sha256_previously_verified=True,local_binary_sha256=digests,daemon_started=False,account_enrolled=False,public_exposure=False,owner_eligibility_required=True,owner_only_tailnet_required=True))
        print("TAILSCALE_PREPARATION_VERIFIED")
    except Exception as e:
        if D.is_dir():publish(dict(schema="albumist-mission-tailscale-preparation-v2",status="PREPARATION_BLOCKED",utc=dt.datetime.now(dt.timezone.utc).isoformat(),stage=stage,error_type=type(e).__name__,missing_flags=missing,daemon_started=False,account_enrolled=False))
        return 75
    return 0
if __name__=="__main__":sys.exit(main())
