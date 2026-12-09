import zipfile,hashlib,sys
with zipfile.ZipFile(sys.argv[1]) as z:
    rows=[line.split("  ",1) for line in z.read("SHA256SUMS.txt").decode().splitlines()]
    assert set(n for h,n in rows)==set(z.namelist())-{"SHA256SUMS.txt"}
    for expected,name in rows:
        with z.open(name) as f: actual=hashlib.file_digest(f,"sha256").hexdigest()
        assert actual==expected,name
    print(f"PASS {len(rows)}/{len(rows)}")
