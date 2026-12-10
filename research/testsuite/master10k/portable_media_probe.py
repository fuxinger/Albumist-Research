"""Portable reference importer and local lifecycle checks; NOT Albumist or iPhone."""
import hashlib,io,os,tempfile,time
from pathlib import Path
from PIL import Image,ImageOps
def sha(b):return hashlib.sha256(b).hexdigest()
def need(x,msg):
 if not x:raise ValueError(msg)
class Store:
 def __init__(self,root,mode):
  self.root=root.resolve();self.mode=mode;self.index={}
 def path(self,h):
  need(len(h)==64 and all(c in "0123456789abcdef" for c in h),"invalid content identity")
  p=(self.root/(h+".media")).resolve();need(p.is_relative_to(self.root),"path escape");return p
 def import_bytes(self,b,expected):
  p=self.path(expected)
  if p.exists():
   need(sha(b)==expected and sha(p.read_bytes())==expected,"corrupted duplicate")
   self.index[expected]=p
   return expected
  if self.mode=="verify-first":need(sha(b)==expected,"hash mismatch")
  t=p.with_suffix(".tmp")
  try:
   with t.open("xb") as f:f.write(b);f.flush();os.fsync(f.fileno())
   need(sha(t.read_bytes())==expected,"hash mismatch")
   os.replace(t,p);self.index[expected]=p
  finally:
   if t.exists():t.unlink()
  return expected
 def remove(self,h):
  self.path(h).unlink(missing_ok=True)
  (self.root/(h+".derived")).unlink(missing_ok=True)
  self.index.pop(h,None)
def check_media(raw,expected,kind,arm,invariant):
 need(arm in ("verify-first","stage-first"),"unknown importer")
 t0=time.perf_counter();source_before=sha(raw);need(source_before==expected,"wrong source")
 with tempfile.TemporaryDirectory() as d:
  root=Path(d);s=Store(root,arm)
  identity=s.import_bytes(raw,expected);p=s.path(identity)
  if invariant=="bytes-roundtrip":ok=p.read_bytes()==raw
  elif invariant=="stable-id":ok=identity==expected and s.import_bytes(raw,expected)==identity
  elif invariant=="idempotent":
   s.import_bytes(raw,expected);ok=len(list(root.glob("*.media")))==1 and len(s.index)==1
  elif invariant=="corruption-rejected":
   corrupt=raw+b"x";other=sha(corrupt);fake=sha(b"not-matching-"+raw)
   try:s.import_bytes(corrupt,fake);ok=False
   except ValueError:ok=not s.path(fake).exists() and not list(root.glob("*.tmp"))
   try:s.import_bytes(corrupt,expected);ok=False
   except ValueError:ok=ok and p.read_bytes()==raw
  elif invariant=="image-decode":
   need(kind in ("natural_photo","catalog","document_photo","document_scan","screenshot","synthetic"),"not an image")
   with Image.open(io.BytesIO(raw)) as im:im.verify()
   with Image.open(p) as im:im.load();ok=im.width>0 and im.height>0
  elif invariant=="orientation-preserved":
   need(kind in ("natural_photo","catalog","document_photo","document_scan","screenshot","synthetic"),"not an image")
   with Image.open(io.BytesIO(raw)) as a,Image.open(p) as b:
    aa=ImageOps.exif_transpose(a).convert("RGB");bb=ImageOps.exif_transpose(b).convert("RGB");ok=aa.size==bb.size and sha(aa.tobytes())==sha(bb.tobytes())
  elif invariant=="path-confined":
   try:s.path("../escape");ok=False
   except ValueError:ok=True
  elif invariant=="delete-derived":
   (root/(identity+".derived")).write_text("local-derived-control")
   s.remove(identity);ok=not s.index and not list(root.iterdir())
  elif invariant=="source-unchanged":
   s.remove(identity);ok=sha(raw)==source_before
  else:raise ValueError("unknown portable invariant")
  return bool(ok),{"elapsed_ms":(time.perf_counter()-t0)*1000,"bytes":len(raw),"scope":"portable isolated reference lifecycle, not native Albumist"}
