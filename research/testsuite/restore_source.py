"""Recover the independently hash-pinned historic source; do not endorse BX145 archive discrepancy."""
import argparse,hashlib,io,json,zipfile
from pathlib import Path
MASTER='9425c898918bc75ffdad23bb173760043ef6a7b94f5bcfec0d4cbc41bdcd7615'
PIN='dde39dd4a081cec6267219e4cb7476e591c21fd4d47fcc51e96e9858310eca75'
U2='b71e7d794d538a9fd2ebc675b12a37c8b22dee303c8505813a7bedb73ec8e1aa'
sha=lambda b:hashlib.sha256(b).hexdigest()
def restore(resume,prepared,out):
 u=next((prepared/'BX220').rglob('*U2.zip'));assert sha(u.read_bytes())==U2
 with zipfile.ZipFile(u) as z:pb=z.read('Evidenz/BX136/PIN_VERIFIKATION.json')
 assert sha(pb)==PIN;pin=json.loads(pb);files=pin['archive_files'];assert len(files)==1220
 with zipfile.ZipFile(resume) as z:b=z.read('Archive/Albumist_MASTERARCHIV_CP41-100_BX240.zip')
 assert sha(b)==MASTER
 # BX145 predecessor is historically discrepant. It is traversed solely to recover an independently pinned source tree.
 for _ in range(100):
  z=zipfile.ZipFile(io.BytesIO(b));n=[n for n in z.namelist() if n.endswith('.zip') and 'MASTERARCHIV' in n and 'Vorgaenger' in n]
  if not n:break
  assert len(n)==1;b=z.read(n[0])
 else:raise ValueError('master recursion limit')
 b=z.read('01_Hauptkette/Albumist_CP0041_20_Zwischencheckpoint(1).zip')
 for _ in range(100):
  z=zipfile.ZipFile(io.BytesIO(b));n=[n for n in z.namelist() if n.endswith('.zip') and 'Vorgaenger/' in n]
  if not n:break
  assert len(n)==1;b=z.read(n[0])
 else:raise ValueError('CP recursion limit')
 q=[(n,z.read(n),0) for n in z.namelist() if n.endswith('.zip')];seen=0;marker=next(iter(files))
 while q:
  n,b,d=q.pop(0);seen+=1
  if seen>500:raise ValueError('nested archive search cap')
  zz=zipfile.ZipFile(io.BytesIO(b));names=set(zz.namelist())
  if marker in names:
   out.mkdir(parents=True,exist_ok=False)
   for name,h in files.items():
    p=out/name;assert p.resolve().is_relative_to(out.resolve());a=zz.read(name);assert sha(a)==h,name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(a)
   (out/'PIN_VERIFIKATION.json').write_bytes(pb);print('SOURCE PASS 1220/1220',n);return
  if d<9:
   for x in zz.infolist():
    if x.filename.endswith('.zip') and x.file_size<512*1024**2:q.append((n+' / '+x.filename,zz.read(x),d+1))
 raise ValueError('exact source missing')
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--resume',type=Path,required=True);p.add_argument('--prepared',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();restore(a.resume,a.prepared,a.out)
