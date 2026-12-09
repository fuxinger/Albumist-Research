import pathlib,hashlib,zipfile
D=pathlib.Path(__file__).parent; P=pathlib.Path('/mnt/data'); H=lambda f:hashlib.file_digest(f.open('rb'),'sha256').hexdigest()
prev=P/'Albumist_MASTERARCHIV_CP41-100_BX230.zip';side=P/(prev.stem+'_SHA256.txt');assert H(prev)==side.read_text().split()[0]
out=P/'Albumist_MASTERARCHIV_CP41-100_BX235.zip';files={str(f.relative_to(D)):f for f in D.rglob('*') if f.is_file()};files['Vorgaenger/'+prev.name]=prev;files['Vorgaenger/'+side.name]=side
with zipfile.ZipFile(out,'w',allowZip64=True) as z:
 lines=[]
 for n,f in sorted(files.items()):
  z.write(f,n,compress_type=zipfile.ZIP_STORED if f.suffix=='.zip' else zipfile.ZIP_DEFLATED);lines.append(H(f)+'  '+n)
 z.writestr('SHA256SUMS.txt','\n'.join(lines)+'\n')
(P/(out.stem+'_SHA256.txt')).write_text(H(out)+'  '+out.name+'\n');print(out,out.stat().st_size,len(files))
