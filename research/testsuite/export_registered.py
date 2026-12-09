#!/usr/bin/env python3
"""Export only the registered historical test trees from hash-verified archives."""
import argparse, hashlib, json, shutil, subprocess, sys, tempfile
from pathlib import Path
from suite import plan


def selected_dirs():
    dirs=set()
    for t in plan('fresh'):
        d=t['dir']
        if d=='linked-ocr':dirs.update(f'BX{n}/bx{n}' for n in (260,265,270))
        elif d=='linked-travel':dirs.update(f'BX{n}/BX{n}' for n in (275,280,285,290))
        else:dirs.add(d)
    return sorted(dirs)


def digest(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()


def export(prepared,out):
    out.mkdir(parents=True,exist_ok=False)
    rows=[]
    for d in selected_dirs():
        src=prepared/d
        if not src.is_dir():raise ValueError('missing registered directory '+d)
        for p in sorted(src.rglob('*')):
            if p.is_symlink():raise ValueError('symlink '+str(p))
            if not p.is_file():continue
            rel=p.relative_to(prepared)
            if p.suffix not in ('.py','.sh','.swift','.json','.md','.log','.txt','.csv','.tsv'):
                raise ValueError('unexpected file type '+str(rel))
            dst=out/rel;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,dst)
            rows.append({'path':rel.as_posix(),'bytes':p.stat().st_size,'sha256':digest(p)})
    manifest={'scope':'Exact registered test trees; excludes original product source, nested archives and unregistered packages','directories':selected_dirs(),'files':rows}
    (out/'MANIFEST.json').write_text(json.dumps(manifest,indent=2)+'\n');return verify(out)


def verify(out):
    j=json.loads((out/'MANIFEST.json').read_text());seen=set();size=0
    if j['directories']!=selected_dirs():raise ValueError('directory inventory mismatch')
    for row in j['files']:
        rel=row['path'];p=out/rel
        if rel in seen or not p.resolve().is_relative_to(out.resolve()) or p.is_symlink():raise ValueError('invalid path '+rel)
        if p.stat().st_size!=row['bytes'] or digest(p)!=row['sha256']:raise ValueError('file mismatch '+rel)
        seen.add(rel);size+=row['bytes']
    actual={p.relative_to(out).as_posix() for p in out.rglob('*') if p.is_file()}-{'MANIFEST.json'}
    if actual!=seen:raise ValueError('inventory mismatch')
    return {'files':len(seen),'bytes':size,'directories':len(j['directories'])}


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out',type=Path,required=True);p.add_argument('--delta',type=Path);p.add_argument('--resume',type=Path);p.add_argument('--verify-only',action='store_true');a=p.parse_args()
    if a.verify_only:result=verify(a.out.resolve())
    else:
        if not a.delta or not a.resume:p.error('require both pinned source archives')
        with tempfile.TemporaryDirectory() as t:
            prepared=Path(t)/'prepared';subprocess.run([sys.executable,str(Path(__file__).with_name('prepare.py')),'--delta',str(a.delta.resolve()),'--resume',str(a.resume.resolve()),'--out',str(prepared)],check=True)
            result=export(prepared,a.out.resolve())
    print(json.dumps(result,indent=2))
