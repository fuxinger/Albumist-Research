#!/usr/bin/env bash
# Existing trial master only; no new OCI resources or IAM changes.
set -euo pipefail
umask 077
R="$HOME/.albumist-oci"
P="$R/venv/bin/python"
test -x "$P"
test -f "$R/telemetry.py"
test "$(date -u +%s)" -lt "$(date -u -d '2027-01-06 22:59:00 UTC' +%s)"
exec 9>"$R/system-stage.lock"
flock -n 9
export INSTALL_RESULT=ALREADY_PRESENT
if ! command -v git >/dev/null || ! command -v python3.11 >/dev/null || ! python3.11 -m pip --version >/dev/null 2>&1; then
  export INSTALL_RESULT=ADMIN_OR_REPOSITORY_BLOCKED
  if command -v sudo >/dev/null; then
    # Uses existing privileges only. Never alters sudoers, agent, or networking.
    if timeout 240 sudo -n /usr/bin/dnf -y --setopt=timeout=20 --setopt=retries=1 install git python3.11 python3.11-pip > "$R/system-install-local.log" 2>&1; then
      export INSTALL_RESULT=INSTALLED
    fi
  fi
fi
if command -v python3.11 >/dev/null; then
  if python3.11 -m venv "$R/research-venv" && "$R/research-venv/bin/python" -m pip --version >/dev/null; then
    export RESEARCH_VENV=READY
  else
    export RESEARCH_VENV=BLOCKED
  fi
else
  export RESEARCH_VENV=BLOCKED
fi
# Actual read-only OCI permission probes and sanitized receipt; no resource creation.
# Serialize private repository pushes against the existing telemetry job.
exec 8>"$R/telemetry.lock"
flock -w 90 8
timeout 150 "$P" - "$R" <<'PY'
import datetime as dt
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import oci
from dulwich import porcelain
from dulwich.client import get_transport_and_path
R = Path(sys.argv[1])
sys.path.insert(0,str(R))
import telemetry as t
s={"schema":"albumist-system-stage-v1","utc":dt.datetime.now(dt.timezone.utc).isoformat(),
   "install":os.environ["INSTALL_RESULT"],"research_venv":os.environ["RESEARCH_VENV"],
   "git":bool(shutil.which("git")), "python311":bool(shutil.which("python3.11")),
   "root_total_gib":round(shutil.disk_usage("/").total/2**30,2),
   "root_free_gib":round(shutil.disk_usage("/").free/2**30,2),
   "storage_layout":[],"oci_read_probes":{},"cloud_writes":False,"model_tests_started":False}
try:
    raw=subprocess.check_output(["lsblk","-b","-J","-o","TYPE,SIZE,FSTYPE"],timeout=10)
    def walk(xs):
        for x in xs:
            s["storage_layout"].append({"type":x["type"],"size_gib":round(int(x["size"])/2**30,2),"fstype":x.get("fstype")})
            walk(x.get("children",[]))
    walk(json.loads(raw)["blockdevices"])
except Exception as e:
    s["storage_error"]=type(e).__name__
def probe(name,fn):
    try:
        fn()
        s["oci_read_probes"][name]="OK"
    except oci.exceptions.ServiceError as e:
        s["oci_read_probes"][name]="HTTP_"+str(e.status)
    except Exception as e:
        s["oci_read_probes"][name]=type(e).__name__
try:
    signer=oci.auth.signers.InstancePrincipalsSecurityTokenSigner()
    c=signer.tenancy_id
    kw=dict(signer=signer,timeout=(5,10),retry_strategy=oci.retry.NoneRetryStrategy())
    probe("compute",lambda:oci.core.ComputeClient({},**kw).list_instances(c,limit=1))
    probe("data_science",lambda:oci.data_science.DataScienceClient({},**kw).list_projects(compartment_id=c,limit=1))
    def bucket():
        cli=oci.object_storage.ObjectStorageClient({},**kw)
        ns=cli.get_namespace().data
        cli.list_buckets(ns,c,limit=1)
    probe("object_storage",bucket)
except Exception as e:
    s["principal_error"]=type(e).__name__
with tempfile.TemporaryDirectory(prefix="system-stage-",dir=str(R)) as tmp:
    repo=Path(tmp)/"repo"
    r=porcelain.clone(t.REMOTE,str(repo),branch="main",ssh_command=t.SSH)
    r.close()
    p=repo/"oracle-system-stage.json"
    if p.is_symlink() or (p.exists() and not p.is_file()):
        raise ValueError("unsafe target")
    p.write_text(json.dumps(s,sort_keys=True,indent=2)+"\n")
    porcelain.add(str(repo),paths=[str(p)])
    ident=b"Albumist Oracle Master <oracle-master@users.noreply.github.com>"
    commit=porcelain.commit(str(repo),message=b"Oracle system stage receipt",author=ident,committer=ident)
    porcelain.push(str(repo),t.REMOTE,refspecs=[t.BRANCH+b":"+t.BRANCH],ssh_command=t.SSH)
    client,path=get_transport_and_path(t.REMOTE,ssh_command=t.SSH)
    if client.get_refs(path).get(t.BRANCH)!=commit:
        raise RuntimeError("remote receipt mismatch")
print("SYSTEM_STAGE_RECEIPT_OK",s["install"],s["research_venv"])
PY
