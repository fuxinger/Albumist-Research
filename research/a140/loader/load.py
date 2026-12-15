"""Pinned media fetch only. No acquisition or clearance is inferred here.
Public CI receives hash-only receipts; bytes stay in a private temporary directory.
"""
import argparse, hashlib, json, os, re, shutil, tempfile, urllib.parse, urllib.request
from pathlib import Path

HOSTS={'upload.wikimedia.org','raw.pixls.us','raw.githubusercontent.com','media.githubusercontent.com'}
TYPES={'photo_gps','raw','video','hdr','panorama','document','heic_native','proraw_native','hevc_native','live_pair'}
HEX=re.compile(r'[0-9a-f]{64}')
ID=re.compile(r'm-[a-z0-9-]{1,60}')
MAX_FILE=150*1024**2
MAX_TOTAL=500*1024**2

def allowed(url):
    p=urllib.parse.urlsplit(url)
    if p.scheme!='https' or p.hostname not in HOSTS or p.username or p.password or p.port not in (None,443) or p.fragment:
        raise ValueError('URL not allowlisted')
    return url

class Redirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,req,fp,code,msg,headers,newurl):
        allowed(newurl)
        return super().redirect_request(req,fp,code,msg,headers,newurl)

def check_manifest(m, limit):
    if m.get('schema')!='a140-media-manifest/2' or m.get('status')!='LAUFFAEHIG':
        raise ValueError('manifest is not cleared')
    files=m.get('files')
    if not isinstance(files,list) or len(files)<limit or limit!=10: raise ValueError('pilot requires ten files')
    seen=set()
    for x in files:
        if not ID.fullmatch(x.get('id','')) or x['id'] in seen: raise ValueError('invalid id')
        seen.add(x['id'])
        allowed(x['original_url'])
        if x.get('kind') not in TYPES or x.get('license') not in ('CC0-1.0','CC-BY-4.0'):
            raise ValueError('media kind or license')
        for k in ('source_revision','license_url','license_evidence','author','mime','codec','purpose','provenance'):
            if not isinstance(x.get(k),str) or not x[k].strip(): raise ValueError('missing provenance')
        if x['provenance'] not in ('native','real','constructed'): raise ValueError('provenance class')
        if x['kind'] in ('heic_native','proraw_native','hevc_native') and x['provenance']!='native': raise ValueError('native claim')
        if not HEX.fullmatch(x.get('sha256','')) or type(x.get('bytes')) is not int or not 0<x['bytes']<=MAX_FILE:
            raise ValueError('missing byte pin')
        f=x.get('person_filter',{})
        if f.get('status')!='clear' or f.get('coverage')!='all_decoded_frames_and_images' or f.get('face')!='none_detected' or f.get('person')!='none_detected' or not HEX.fullmatch(f.get('model_sha256','')) or f.get('input_sha256')!=x['sha256'] or not f.get('revision') or not HEX.fullmatch(f.get('receipt_sha256','')):
            raise ValueError('missing automatic safety clearance tied to exact bytes')
        if x.get('privacy_review')!='cleared_for_ephemeral_private_processing': raise ValueError('privacy gate')
    if sum(x['bytes'] for x in files[:limit])>MAX_TOTAL: raise ValueError('pilot exceeds byte budget')
    return files[:limit]

def read_verified(source,dst,expected_size,expected_hash):
    n=0; h=hashlib.sha256()
    while True:
        chunk=source.read(1024*1024)
        if not chunk: break
        n+=len(chunk)
        if n>expected_size: raise ValueError('oversize')
        h.update(chunk); dst.write(chunk)
    if n!=expected_size or h.hexdigest()!=expected_hash: raise ValueError('size or SHA mismatch')
    return h.hexdigest()

def load(m, receipt,limit=10):
    files=check_manifest(m,limit)
    opener=urllib.request.build_opener(Redirect())
    receipts=[]
    with tempfile.TemporaryDirectory(prefix='a140-private-') as tmp:
        os.chmod(tmp,0o700)
        if shutil.disk_usage(tmp).free<MAX_TOTAL*2: raise ValueError('disk budget')
        for x in files:
            req=urllib.request.Request(allowed(x['original_url']),headers={'User-Agent':'Albumist-test-pinned/1','Accept-Encoding':'identity'})
            path=Path(tmp)/x['id']
            with opener.open(req,timeout=30) as f, path.open('xb') as out:
                os.chmod(path,0o600)
                allowed(f.geturl())
                digest=read_verified(f,out,x['bytes'],x['sha256'])
            receipts.append({'id':x['id'],'bytes':x['bytes'],'sha256':digest,'status':'hash_match'})
            path.unlink()
    # No URLs, metadata, persons, frames, or media in output.
    with receipt.open('x',encoding='utf-8') as f: json.dump({'schema':'a140-loader-receipt/1','count':len(receipts),'files':receipts},f,indent=2)

if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('manifest',type=Path);a.add_argument('receipt',type=Path);args=a.parse_args()
    try: load(json.loads(args.manifest.read_text()),args.receipt)
    except Exception: raise SystemExit('A140 stopped: validation, network or hash failure (details suppressed)')
