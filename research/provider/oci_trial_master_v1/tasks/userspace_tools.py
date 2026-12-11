"""Install native Git and Python 3.11 in isolated user prefix, no sudo or OCI writes."""
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import sys
import urllib.request
R=Path.home()/".albumist-oci"
if os.getuid()==0 or shutil.disk_usage(R).free<8*2**30:
    sys.exit(10)
m=R/"micromamba-2.3.3-0"
sha="0289350c2c89f7410554041e25b444cce30df326b227e70ead3e4a1e0b316286"
url="https://github.com/mamba-org/micromamba-releases/releases/download/2.3.3-0/micromamba-linux-aarch64"
def digest(p):
    h=hashlib.sha256()
    with p.open("rb") as f:
        for b in iter(lambda:f.read(1024*1024),b""): h.update(b)
    return h.hexdigest()
if not m.exists() or digest(m)!=sha:
    tmp=m.with_suffix(".tmp")
    try:
        with urllib.request.urlopen(url,timeout=25) as f,tmp.open("wb") as out:
            size=0
            for b in iter(lambda:f.read(1024*1024),b""):
                size+=len(b)
                if size>20952072: raise ValueError("binary size")
                out.write(b)
        if digest(tmp)!=sha: raise ValueError("binary digest")
        tmp.chmod(0o700);os.replace(tmp,m)
    finally:
        if tmp.exists(): tmp.unlink()
prefix=R/"research-conda"
env=dict(os.environ,MAMBA_ROOT_PREFIX=str(R/"mamba-root"),MAMBA_NO_BANNER="1")
def verify():
    for tool,args in [("python",["-c","import sys; assert sys.version_info[:2]==(3,11); print(sys.version)"]),("git",["--version"])]:
        subprocess.run([str(prefix/"bin"/tool)]+args,check=True,timeout=10)
try:
    verify()
except (OSError,subprocess.SubprocessError):
    # No shell init; conda-forge only, avoid commercial defaults.
    subprocess.run([str(m),"--no-rc","create","-y","--override-channels","-c","https://conda.anaconda.org/conda-forge","-p",str(prefix),"python=3.11","git","pip"],env=env,check=True,timeout=135)
    verify()
print("USERSPACE_TOOLS_OK")
