"""Synthetic controls for exact pinned audit adapter; never real photos or inference."""
import contextlib,copy,hashlib,io,json,random,tempfile
from pathlib import Path
import numpy as np
from PIL import Image
import audit_30k_incremental as a

def rejects(fn):
 try:fn()
 except (ValueError,OSError):return True
 return False

def quiet(root,raw,count,budget):
 with contextlib.redirect_stdout(io.StringIO()):return a.run(root,a.sha(raw),count,budget)

def jsonl(rows):return b''.join((json.dumps(x,sort_keys=True)+'\n').encode() for x in rows)

c={}
with tempfile.TemporaryDirectory() as d:
 root=Path(d);rng=random.Random(23)
 old=root/'master10k_perceptual';old.mkdir();rep=root/'master10k_replacement_incremental_audit_v1';rep.mkdir();media=root/'master30k_commons';media.mkdir()
 prior=[{'sha256':a.sha(('prior-'+str(i)).encode()),'version':a.VERSION,'phash':f'{rng.getrandbits(64):016x}','dhash':f'{rng.getrandbits(64):016x}'} for i in range(12604)]
 raw=jsonl(prior[:12469]);(old/'hashes.jsonl').write_bytes(raw);a.OLD=a.sha(raw)
 raw=json.dumps(prior[12469:]).encode();(rep/'new_hashes.json').write_bytes(raw);a.REP=a.sha(raw)
 rows=[]
 for i in range(3):
  b=io.BytesIO();Image.fromarray(np.random.default_rng(i).integers(0,256,(64,64,3),dtype=np.uint8)).save(b,format='JPEG');raw=b.getvalue();p=media/(a.sha(raw)+'.jpg');p.write_bytes(raw)
  rows.append({'path':str(p.relative_to(root)),'bytes':len(raw),'sha256':a.sha(raw),'source_file_sha1':hashlib.sha1(raw).hexdigest(),'width':64,'height':64,'source_metadata':{'LicenseShortName':'CC0'}})
 j=media/'rows.jsonl';raw=jsonl(rows[:2]);j.write_bytes(raw)
 c['wrong_journal_pin']=rejects(lambda:a.run(root,'0'*64,2,1))
 c['wrong_count']=rejects(lambda:quiet(root,raw,1,1))
 c['bounded_budget']=rejects(lambda:quiet(root,raw,2,257))
 s=quiet(root,raw,2,1);out=root/'master30k_incremental_audit';q=out/'chunk_00000000.json';first=q.read_bytes()
 c['first_partial']=s['status']=='PARTIAL_RESUMABLE' and s['new_screened']==1 and s['new_pair_comparisons']==12604
 s=quiet(root,raw,2,1);c['resume_no_old_repetition']=s['previously_screened']==1 and s['new_pair_comparisons']==12605 and q.read_bytes()==first
 c['complete_two']=s['status']=='COMPLETE_INCREMENTAL_SCREEN_ONLY' and s['all_pair_comparisons']==25209
 s=quiet(root,raw,2,1);c['completed_no_new_comparisons']=s['new_screened']==0 and s['new_pair_comparisons']==0
 raw=jsonl(rows);j.write_bytes(raw);s=quiet(root,raw,3,1)
 c['append_only_new_batch']=s['previously_screened']==2 and s['new_screened']==1 and s['new_pair_comparisons']==12606 and s['all_pair_comparisons']==37815
 c['never_admits']=not any(s[x] for x in ('rights_review_complete','privacy_review_complete','model_tests_authorized'))
 tamper=copy.deepcopy(rows);tamper[0]['width']=65;bad=jsonl(tamper);j.write_bytes(bad);c['changed_prefix_rejected']=rejects(lambda:quiet(root,bad,3,1));j.write_bytes(raw)
 bad=jsonl(rows+[rows[0]]);j.write_bytes(bad);c['exact_duplicate_rejected']=rejects(lambda:quiet(root,bad,4,1));j.write_bytes(raw)
 x=copy.deepcopy(rows[0]);x['source_file_sha1']='0'*40;c['wrong_original_hash_rejected']=rejects(lambda:a.verify(root,x))
 x=copy.deepcopy(rows[0]);x['source_metadata']['LicenseShortName']='CC-BY';c['wrong_source_license_rejected']=rejects(lambda:a.verify(root,x))
 x=copy.deepcopy(rows[0]);x['path']='outside.jpg';c['path_escape_rejected']=rejects(lambda:a.verify(root,x))
 x={'sha256':'a'*64,'version':a.VERSION,'phash':'0000000000000000','dhash':'0000000000000000'};ps=[('b'*64,63,255),('c'*64,127,15),('d'*64,127,31),('a'*64,2**64-1,2**64-1)]
 pairs=a.compare(x,ps);c['fixed_radii_and_exact']=len(pairs)==3 and {p['other_sha256'] for p in pairs}=={'a'*64,'b'*64,'c'*64}
assert all(c.values()),c
print(json.dumps({'scope':'synthetic incremental audit controls; no real media admission or model tests','passed':sum(c.values()),'checks':c},sort_keys=True))
