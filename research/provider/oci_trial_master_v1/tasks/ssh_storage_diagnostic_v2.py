"""Read-only guest network/storage diagnosis and archive checkpoint observation.
No sudo, service changes, firewall changes, storage writes, or cloud resource actions.
Only bounded aggregate observations are exported to the existing private log repository.
"""
import datetime as dt
import ipaddress
import json
from pathlib import Path
import shutil
import socket
import subprocess
import sys
import tempfile

R=Path.home()/".albumist-oci"
sys.path.insert(0,str(R))
import telemetry as t
from dulwich import porcelain
from dulwich.client import get_transport_and_path

def command(args):
    try:
        p=subprocess.run(args,capture_output=True,text=True,timeout=5)
        return p.returncode,p.stdout
    except (OSError,subprocess.TimeoutExpired):
        return None,""

def json_command(args):
    rc,out=command(args)
    if rc!=0:return None
    try:return json.loads(out)
    except ValueError:return None

def banner(host):
    try:
        with socket.create_connection((host,22),timeout=2) as s:
            s.settimeout(2)
            return s.recv(256).startswith(b"SSH-")
    except OSError:return False

def listener_summary():
    # /proc uses hexadecimal TCP port 0016 and state 0A for LISTEN.
    result={"ipv4_listeners":0,"ipv4_wildcard":False,"ipv6_listeners":0,"ipv6_wildcard":False,"readable":True}
    for family in ("ipv4","ipv6"):
        name="/proc/net/tcp" if family=="ipv4" else "/proc/net/tcp6"
        try:
            for row in Path(name).read_text().splitlines()[1:]:
                cols=row.split()
                address,port=cols[1].split(":")
                if port=="0016" and cols[3]=="0A":
                    result[family+"_listeners"]+=1
                    result[family+"_wildcard"]|=not int(address,16)
        except (OSError,ValueError,IndexError):
            result["readable"]=False
    return result

def network():
    addresses=[]
    a=json_command(["ip","-j","-4","address","show","scope","global"])
    if isinstance(a,list):
        for interface in a:
            for addr in interface.get("addr_info",[]):
                try:
                    ip=ipaddress.ip_address(addr["local"])
                    if ip.version==4 and not ip.is_loopback and not ip.is_link_local:
                        addresses.append(str(ip))
                except (KeyError,ValueError):pass
    addresses=sorted(set(addresses))[:4]
    # Do not export interface names, addresses or firewall rule contents.
    rc,zone=command(["firewall-cmd","--get-default-zone"])
    zone=zone.strip()
    query=None
    if rc==0 and zone and zone.replace("-","").isalnum() and len(zone)<64:
        q,_=command(["firewall-cmd","--zone="+zone,"--query-service=ssh"])
        query={0:True,1:False}.get(q)
    return dict(local_loopback_banner=banner("127.0.0.1"),
                nonloopback_ipv4_count=len(addresses),
                nonloopback_ipv4_ssh_banners=[banner(a) for a in addresses],
                tcp_listeners=listener_summary(),
                firewalld_default_zone_ssh_service=query,
                note="Local NIC test is not a Bastion reachability test; default zone is not necessarily active zone.")

def storage():
    tree=json_command(["lsblk","-b","-J","-o","TYPE,SIZE,FSTYPE,MOUNTPOINT"])
    def node(x):
        return {"type":x.get("type"),"size_bytes":x.get("size"),
                "filesystem":x.get("fstype"),"is_root":x.get("mountpoint")=="/",
                "children":[node(c) for c in x.get("children",[])]}
    usage=shutil.disk_usage("/")
    return dict(root_total_bytes=usage.total,root_free_bytes=usage.free,
                block_layout=[node(x) for x in tree.get("blockdevices",[])] if isinstance(tree,dict) else None,
                growfs_present=bool(shutil.which("oci-growfs") or Path("/usr/libexec/oci-growfs").is_file()),
                note="Layout observation only; no backup or resize attempted.")

def archive():
    p=R/"public-corpus"/"master30k_crowdsource_bulk"/"state.json"
    try:
        s=json.loads(p.read_text())
        n=s["committed_bytes"];total=s["identity"]["size"]
        if type(n) is not int or type(total) is not int or not 0<=n<=total:raise ValueError()
        return dict(committed_bytes=n,total_bytes=total,admitted_images=0,
                    note="Atomic checkpoint observation, not terminal receipt or checksum verification.")
    except (OSError,ValueError,KeyError,TypeError):
        return {"available":False}

def main():
    report={"schema":"albumist-ssh-storage-diagnostic-v2","utc":dt.datetime.now(dt.timezone.utc).isoformat(),
            "network":network(),"storage":storage(),"archive":archive(),
            "scope":"read-only observations; no privileges or infrastructure changes"}
    with tempfile.TemporaryDirectory(prefix="ssh-storage-v2-",dir=str(R)) as tmp:
        repo=Path(tmp)/"repo"
        r=porcelain.clone(t.REMOTE,str(repo),branch="main",ssh_command=t.SSH);r.close()
        dest=repo/"oracle-ssh-storage-diagnostic-v2.json"
        if dest.is_symlink():raise ValueError("unsafe target")
        dest.write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
        porcelain.add(str(repo),paths=[str(dest)])
        ident=b"Albumist Oracle Master <oracle-master@users.noreply.github.com>"
        commit=porcelain.commit(str(repo),message=b"Read-only network and storage diagnostic",author=ident,committer=ident)
        ref=b"refs/heads/oracle-ssh-storage-diagnostic-v2"
        porcelain.push(str(repo),t.REMOTE,refspecs=[t.BRANCH+b":"+ref],ssh_command=t.SSH)
        client,path=get_transport_and_path(t.REMOTE,ssh_command=t.SSH)
        if client.get_refs(path).get(ref)!=commit:raise RuntimeError("receipt mismatch")
    print("SSH_STORAGE_DIAGNOSTIC_V2_PUSHED")
if __name__=="__main__":main()
