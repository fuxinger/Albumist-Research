"""Read-only guest SSH diagnostics. No firewall, service, key or privilege changes."""
import datetime as dt
import json
from pathlib import Path
import shutil
import socket
import subprocess
import sys
import tempfile
sys.path.insert(0,str(Path.home()/".albumist-oci"))
import telemetry as t
from dulwich import porcelain
from dulwich.client import get_transport_and_path

def command(args):
    try:
        p=subprocess.run(args,capture_output=True,text=True,timeout=8)
        return p.returncode,p.stdout
    except (OSError,subprocess.TimeoutExpired):
        return None,""

def active(service):
    rc,out=command(["systemctl","is-active",service])
    return out.strip() if out.strip() in {"active","inactive","failed","activating","deactivating","unknown"} else "unavailable"

rc,out=command(["ss","-H","-lnt","sport = :22"])
listeners=[line.split()[3] for line in out.splitlines() if len(line.split())>=5]
s={"schema":"albumist-ssh-diagnostic-v1","utc":dt.datetime.now(dt.timezone.utc).isoformat(),
   "sshd":active("sshd"),"firewalld":active("firewalld"),
   "port22_listening":bool(listeners) if rc==0 else None,
   "port22_wildcard":any(x in {"0.0.0.0:22","*:22","[::]:22"} for x in listeners) if rc==0 else None,
   "sudo_noninteractive":command(["sudo","-n","true"])[0]==0,
   "growfs_present":bool(shutil.which("oci-growfs") or Path("/usr/libexec/oci-growfs").is_file()),
   "scope":"read-only; no firewall rules or raw logs exported"}
try:
    with socket.create_connection(("127.0.0.1",22),timeout=3) as sock:
        sock.settimeout(3)
        s["local_ssh_banner"]=sock.recv(256).startswith(b"SSH-")
except OSError:
    s["local_ssh_banner"]=False
with tempfile.TemporaryDirectory(prefix="ssh-diagnostic-",dir=str(t.R)) as tmp:
    repo=Path(tmp)/"repo"
    r=porcelain.clone(t.REMOTE,str(repo),branch="main",ssh_command=t.SSH);r.close()
    p=repo/"oracle-ssh-diagnostic.json"
    if p.is_symlink(): raise ValueError("unsafe report target")
    p.write_text(json.dumps(s,sort_keys=True,indent=2)+"\n")
    porcelain.add(str(repo),paths=[str(p)])
    ident=b"Albumist Oracle Master <oracle-master@users.noreply.github.com>"
    commit=porcelain.commit(str(repo),message=b"Read-only SSH guest diagnostic",author=ident,committer=ident)
    ref=b"refs/heads/oracle-ssh-diagnostic-v1"
    porcelain.push(str(repo),t.REMOTE,refspecs=[t.BRANCH+b":"+ref],ssh_command=t.SSH)
    client,path=get_transport_and_path(t.REMOTE,ssh_command=t.SSH)
    if client.get_refs(path).get(ref)!=commit: raise RuntimeError("receipt mismatch")
print("SSH_DIAGNOSTIC_PUSHED")
