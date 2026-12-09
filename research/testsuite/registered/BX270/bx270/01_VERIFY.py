import zipfile,hashlib,sys
with zipfile.ZipFile(sys.argv[1]) as z:
 rows=[line.split('  ',1) for line in z.read('SHA256SUMS.txt').decode().splitlines()]
 assert len(rows)==len(z.namelist())-1 and set(n for h,n in rows)==set(z.namelist())-{'SHA256SUMS.txt'}
 for h,n in rows:
  with z.open(n) as f:assert hashlib.file_digest(f,'sha256').hexdigest()==h,n
 print(f'PASS {len(rows)}/{len(rows)}')
