#!/usr/bin/env python3
"""Stage GLDv2.1 test shards; no rights admission, no Git upload or paid services."""
import argparse, csv, hashlib, io, json, os, re, shutil, tarfile, tempfile
from pathlib import Path
from urllib.request import urlopen
from PIL import Image
BASE = 'https://s3.amazonaws.com/google-landmark/'
ID = re.compile(r'[0-9a-f]{16}')
CAP = 24 * 1024 * 1024
Image.MAX_IMAGE_PIXELS = 40_000_000

def digest(path, algorithm='sha256'):
    with path.open('rb') as f:
        return hashlib.file_digest(f, algorithm).hexdigest()

def fetch(url, path, limit):
    if path.exists():
        if path.stat().st_size > limit: raise ValueError('cached file exceeds cap')
        return
    tmp = path.with_suffix(path.suffix + '.part')
    try:
        with urlopen(url, timeout=45) as src, tmp.open('wb') as out:
            n = 0
            while chunk := src.read(1024 * 1024):
                n += len(chunk)
                if n > limit: raise ValueError('download exceeds cap')
                out.write(chunk)
        tmp.replace(path)
    finally:
        tmp.unlink(missing_ok=True)

def stage(archive, expected_md5, output, allowed, labels, source):
    if not re.fullmatch(r'[0-9a-fA-F]{32}', expected_md5) or digest(archive,'md5') != expected_md5.lower():
        raise ValueError('archive MD5 mismatch')
    archive_sha = digest(archive)
    output.mkdir(parents=True, exist_ok=True)
    records=[]; rejected=[]; ids=set(); hashes=set()
    with tarfile.open(archive, 'r:') as tar:
        for member in tar:
            if not member.isfile(): continue
            # Never extract arbitrary archive paths; write only validated ID names.
            ident=Path(member.name).stem
            if not ID.fullmatch(ident) or Path(member.name).suffix.lower()!='.jpg' or ident not in allowed or ident in ids or not 0 < member.size <= CAP:
                rejected.append({'member':member.name,'reason':'unexpected ID, extension, duplicate ID or size'}); continue
            ids.add(ident)
            try:
                with tar.extractfile(member) as f: data=f.read(CAP+1)
                if len(data)!=member.size or not data.startswith(b'\xff\xd8'): raise ValueError('invalid JPEG bytes')
                sha=hashlib.sha256(data).hexdigest()
                if sha in hashes: raise ValueError('duplicate bytes within shard')
                with Image.open(io.BytesIO(data)) as im:
                    if im.format!='JPEG' or im.width*im.height>40_000_000: raise ValueError('format/dimensions')
                    im.load(); width,height=im.size
                path=output / (sha+'.jpg')
                if path.exists() and digest(path)!=sha: raise ValueError('existing object corrupted')
                if not path.exists():
                    with tempfile.NamedTemporaryFile(dir=output,delete=False) as f: f.write(data); tmp=Path(f.name)
                    tmp.replace(path)
                hashes.add(sha)
                records.append({'id':ident,'sha256':sha,'bytes':len(data),'width':width,'height':height,'path':path.name,'source':source,'archive_sha256':archive_sha,'archive_md5':expected_md5,'landmark_annotation':labels.get(ident),'rights_status':'quarantine_item_review_required','admitted':False})
            except (OSError,ValueError,Image.DecompressionBombError) as e:
                rejected.append({'member':member.name,'reason':str(e)})
    return records,rejected

def main():
    p=argparse.ArgumentParser();p.add_argument('root',type=Path);p.add_argument('--shards',type=int,nargs='+',required=True);p.add_argument('--max-gib',type=float,default=4);a=p.parse_args()
    if not a.shards or any(i<0 or i>19 for i in a.shards) or a.max_gib<=0: p.error('valid GLD test shard range 0..19; positive disk cap required')
    root=a.root.resolve();root.mkdir(parents=True,exist_ok=True);cache=root/'source';cache.mkdir(exist_ok=True);out=root/'quarantine';out.mkdir(exist_ok=True)
    budget=int(a.max_gib*1024**3)
    # conservative initial space check; caps per shard and current footprint prevent unbounded growth
    if shutil.disk_usage(root).free < budget: raise ValueError('insufficient free disk for requested budget')
    def used(): return sum(x.stat().st_size for x in root.rglob('*') if x.is_file())
    def bounded(url,path,limit):
        if not path.exists():
            remaining=budget-used()
            if remaining<=0: raise ValueError('disk budget exhausted')
            limit=min(limit,remaining)
        fetch(url,path,limit)
    index=cache/'test.csv';truth=cache/'recognition_solution_v2.1.csv'
    bounded(BASE+'metadata/test.csv',index,16*1024**2);bounded(BASE+'ground_truth/recognition_solution_v2.1.csv',truth,32*1024**2)
    with index.open(newline='') as f: allowed={r['id'] for r in csv.DictReader(f)}
    with truth.open(newline='') as f: labels={r['id']:{'landmarks':r['landmarks'],'Usage':r['Usage']} for r in csv.DictReader(f)}
    manifests=[]
    for i in sorted(set(a.shards)):
        name=f'images_{i:03}.tar';archive=cache/name;md=cache/f'md5.images_{i:03}.txt';url=BASE+'test/'+name
        bounded(BASE+'md5sum/test/'+md.name,md,4096);bounded(url,archive,800*1024**2)
        if used()+archive.stat().st_size > budget: raise ValueError('budget insufficient for staging this shard')
        expected=md.read_text().split()[0];records,rejected=stage(archive,expected,out,allowed,labels,url)
        path=root/f'shard_{i:03}.json';path.write_text(json.dumps({'source':url,'index_sha256':digest(index),'annotation_sha256':digest(truth),'records':records,'rejected':rejected},indent=2)+'\n');manifests.append(path.name)
        print(name,len(records),'quarantined decoded records;',len(rejected),'rejected; admitted 0',flush=True)
    # count distinct file hashes across the selected shards only, not transformed samples
    unique={r['sha256'] for m in manifests for r in json.loads((root/m).read_text())['records']};print(json.dumps({'manifests':manifests,'distinct_staged_hashes':len(unique),'admitted':0}))
if __name__=='__main__': main()
