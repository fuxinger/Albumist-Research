import sys,zipfile,hashlib,pathlib
p=pathlib.Path(sys.argv[1]);side=p.with_name(p.stem+'_SHA256.txt')
if side.exists():
 with p.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==side.read_text().split()[0]
with zipfile.ZipFile(p) as z:
 names=z.namelist();assert len(names)==len(set(names));pairs=[l.split('  ',1) for l in z.read('SHA256SUMS.txt').decode().splitlines()];m={n:h for h,n in pairs};assert len(pairs)==len(m);assert set(m)==set(names)-{'SHA256SUMS.txt'}
 for n,h in m.items():
  with z.open(n) as f:assert hashlib.file_digest(f,'sha256').hexdigest()==h,n
 for n,h in m.items():
  if n.startswith('Vorgaenger/') and n.endswith('.zip'):assert h==z.read(n[:-4]+'_SHA256.txt').decode().split()[0]
 print('PASS',len(m),'entries; predecessor exact. Historical BX145 mismatch remains unresolved.')
