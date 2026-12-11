"""First bounded, resumable public archive acquisition; quarantine only."""
import hashlib, json, os, shutil, subprocess, sys, tempfile, urllib.request
from pathlib import Path
from dulwich import porcelain
from dulwich.client import get_transport_and_path
R=Path.home()/".albumist-oci"
sys.path.insert(0,str(R))
import telemetry as t
ROOT=R/"public-corpus"
ROOT.mkdir(mode=0o700,exist_ok=True)
if shutil.disk_usage(ROOT).free<8*2**30: sys.exit(10)
URL="https://raw.githubusercontent.com/fuxinger/Albumist-Research/de515447fba4ad2efa4536c3488517a16167e459/research/testsuite/master10k/acquire_crowdsource_archive.py"
with tempfile.TemporaryDirectory(prefix="archive-code-",dir=str(R)) as tmp:
    p=Path(tmp)/"acquire.py"
    with urllib.request.urlopen(URL,timeout=15) as f:
        if f.geturl()!=URL: raise ValueError("redirect")
        b=f.read(65537)
    if len(b)>65536 or hashlib.sha1(("blob %d"%len(b)).encode()+b"\0"+b).hexdigest()!="f58fab19d6b34f1672d4c4eca4d6ac24ab7b6db6":
        raise ValueError("source digest")
    p.write_bytes(b)
    subprocess.run([sys.executable,str(p),"--root",str(ROOT),"--budget",str(256*1024**2),"--seconds","85"],timeout=120,check=True)
    s=json.loads((ROOT/"master30k_crowdsource_bulk"/"summary.json").read_text())
    # No image bytes or source-derived data published; only aggregate checkpoint receipt.
    out={k:s[k] for k in ("status","committed_bytes","new_bytes","archive_sha256","elapsed_seconds","admitted_images","model_tests_authorized")}
    out["source"]="official Google Crowdsource archive"
    out["archive_size_bytes"]=s["archive_identity"]["size"]
    repo=Path(tmp)/"repo"
    r=porcelain.clone(t.REMOTE,str(repo),branch="main",ssh_command=t.SSH);r.close()
    dest=repo/"oracle-corpus-acquisition.json"
    if dest.is_symlink(): raise ValueError("unsafe report target")
    dest.write_text(json.dumps(out,sort_keys=True,indent=2)+"\n")
    porcelain.add(str(repo),paths=[str(dest)])
    ident=b"Albumist Oracle Master <oracle-master@users.noreply.github.com>"
    commit=porcelain.commit(str(repo),message=b"Quarantined public archive checkpoint",author=ident,committer=ident)
    ref=b"refs/heads/oracle-corpus-initial-v1"
    porcelain.push(str(repo),t.REMOTE,refspecs=[t.BRANCH+b":"+ref],ssh_command=t.SSH)
    client,path=get_transport_and_path(t.REMOTE,ssh_command=t.SSH)
    if client.get_refs(path).get(ref)!=commit: raise RuntimeError("receipt mismatch")
print("CORPUS_ARCHIVE_CHECKPOINT_OK")
