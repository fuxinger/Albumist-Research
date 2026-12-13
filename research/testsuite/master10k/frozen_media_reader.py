"""Local exact-byte reader for approved corpus adapters.
No persistent cache, no archive copying, no external data, no approval logic.
All rows still require independent gate approval by the caller."""
import hashlib,threading,zipfile,os
from pathlib import Path
from collections import OrderedDict
def need(x,msg):
    if not x:raise ValueError(msg)
def stamp(p):
    s=p.stat();return (s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
def sha(p):
    h=hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda:f.read(1024*1024),b""):h.update(chunk)
    return h.hexdigest()
class FrozenMediaReader:
    def __init__(self,root,max_open=8):
        self.root=Path(root).resolve()
        need(type(max_open) is int and 1<=max_open<=32,"invalid archive descriptor limit")
        self.max_open=max_open;self.handles=OrderedDict();self.pins={};self.lock=threading.RLock()
        self.stats={"archive_hash_reads":0,"archive_bytes_hashed":0,"archive_opens":0,"member_reads":0,"direct_reads":0,"bytes_read":0}
    def path(self,name):
        need(isinstance(name,str) and bool(name),"missing media path")
        p=(self.root/name).resolve();need(p.is_relative_to(self.root) and p.is_file(),"media path outside corpus or missing")
        return p
    def _archive(self,p,expected):
        before=stamp(p);prior=self.pins.get(p)
        if prior is None:
            got=sha(p);need(stamp(p)==before,"archive changed while hashing")
            need(got==expected,"archive mismatch");self.pins[p]=(before,got)
            self.stats["archive_hash_reads"]+=1;self.stats["archive_bytes_hashed"]+=before[2]
        else:
            need(prior==(before,expected),"archive changed or conflicting pin")
        if p in self.handles:
            z=self.handles.pop(p);self.handles[p]=z
        else:
            if len(self.handles)>=self.max_open:
                _,z=self.handles.popitem(last=False);z.close()
            z=zipfile.ZipFile(p,"r");self.handles[p]=z;self.stats["archive_opens"]+=1
        return z,before
    def bytes(self,row):
        if row.get("archive_path"):
            p=self.path(row["archive_path"])
            # Serialize only archive reads and handle creation; decode/features
            # occur outside the lock. LRU cannot close an in-use archive.
            with self.lock:
                z,before=self._archive(p,row["archive_sha256"])
                info=z.getinfo(row["member"]);need(info.file_size==row["bytes"],"archive member size mismatch")
                b=z.read(info)
                need(stamp(p)==before,"archive changed during member read")
                self.stats["member_reads"]+=1;self.stats["bytes_read"]+=len(b)
        else:
            p=self.path(row["path"]);before=stamp(p)
            need(before[2]==row["bytes"],"media size mismatch")
            b=p.read_bytes();need(stamp(p)==before,"media changed during read")
            with self.lock:self.stats["direct_reads"]+=1;self.stats["bytes_read"]+=len(b)
        need(len(b)==row["bytes"] and hashlib.sha256(b).hexdigest()==row["sha256"],"media bytes/hash mismatch")
        return b
    def close(self):
        with self.lock:
            for z in self.handles.values():z.close()
            self.handles.clear()
    def __enter__(self):return self
    def __exit__(self,*args):self.close()
