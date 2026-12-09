"""Restore the known research archives, never overwrite originals."""
import argparse, hashlib, io, json, zipfile
from pathlib import Path
D='0fb028ac362c501e847828da617cfa689c43b82edcebb16ec8291b50d61a0087'
M='9425c898918bc75ffdad23bb173760043ef6a7b94f5bcfec0d4cbc41bdcd7615'
DELTA=[f'BX310-Z{i}' for i in range(9,0,-1)]+['BX310','BX305','BX300','BX295','BX290','BX285','BX280','BX275','BX270','BX265','BX260','BX255','BX250']
MASTER=[f'BX{i}' for i in range(240,149,-5)]
def digest(b):return hashlib.sha256(b).hexdigest()
def checked(b,expected):
 if digest(b)!=expected:raise ValueError('outer SHA256 mismatch')
 return b
def levels(b,names,root):
 for name in names:
  with zipfile.ZipFile(io.BytesIO(b)) as z:
   rows=[l.split('  ',1) for l in z.read('SHA256SUMS.txt').decode().splitlines()]
   if len(rows)!=len({n for _,n in rows}) or len(z.namelist())!=len(set(z.namelist())) or set(n for _,n in rows)!=set(z.namelist())-{'SHA256SUMS.txt'}:raise ValueError('manifest inventory mismatch '+name)
   d=root/name;d.mkdir()
   for h,n in rows:
    a=z.read(n)
    if digest(a)!=h:raise ValueError('manifest hash mismatch '+name+'/'+n)
    if n.startswith(('Vorgaenger/','Vorgaenger_mit_Abweichung/')):continue
    p=d/n
    if not p.resolve().is_relative_to(d.resolve()):raise ValueError('unsafe member')
    p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(a)
   print(name,len(rows),flush=True)
   nexts=[n for n in z.namelist() if n.startswith('Vorgaenger/') and n.endswith('.zip')]
   if name!=names[-1]:
    if len(nexts)!=1:raise ValueError('predecessor count '+name)
    b=z.read(nexts[0])
 return None
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--delta',type=Path,required=True);p.add_argument('--resume',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();a.out.mkdir(parents=True,exist_ok=False)
 with zipfile.ZipFile(a.resume) as z: master=checked(z.read('Archive/Albumist_MASTERARCHIV_CP41-100_BX240.zip'),M)
 levels(checked(a.delta.read_bytes(),D),DELTA,a.out);levels(master,MASTER,a.out)
 print('Verified and extracted 22 delta + 19 master levels; historical BX145 predecessor discrepancy NOT resolved; BX245 original master not supplied.')
