"""Incremental replacement pool duplicate screening; no admission or model inference.
Reuse the completed descriptor inventory, never rerun old-vs-old comparisons.
"""
import hashlib,io,json,os
from pathlib import Path
import numpy as np
from PIL import Image,ImageOps,ImageFile
from scipy.fft import dctn
ImageFile.LOAD_TRUNCATED_IMAGES=False
ROOT=Path.cwd().resolve()
OUT=ROOT/"master10k_replacement_incremental_audit_v1"
VERSION="phash-dct32-low8-median-noDC-dhash9x8-exif-v1"
def need(ok,msg):
 if not ok: raise ValueError(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
def fs(p):
 with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def rows(p):return [json.loads(l) for l in p.read_text().splitlines() if l.strip()]
def bitstr(v):return format(sum(int(x)<<i for i,x in enumerate(v)),"016x")
def descriptor(b):
 with Image.open(io.BytesIO(b)) as im:
  g=ImageOps.exif_transpose(im).convert("L");a=np.asarray(g.resize((32,32),Image.Resampling.LANCZOS),dtype=np.float64)
  z=dctn(a,norm="ortho")[:8,:8].ravel();p=z>np.median(z[1:]);p[0]=False
  d=np.asarray(g.resize((9,8),Image.Resampling.LANCZOS),dtype=np.int16)
  return bitstr(p),bitstr((d[:,1:]>d[:,:-1]).ravel())
def write(p,x):
 t=p.with_suffix(".tmp");t.write_text(json.dumps(x,sort_keys=True,indent=2));os.replace(t,p)
def main():
 OUT.mkdir(exist_ok=True)
 need(not (OUT/"summary.json").exists(),"completed audit already exists; no repetition")
 old=ROOT/"master10k_perceptual/hashes.jsonl";new=ROOT/"master10k_commons_replacement/rows.jsonl"
 prev=json.loads((ROOT/"master10k_perceptual/summary.json").read_text())
 need(prev["pair_scan_complete"] and prev["algorithm"]==VERSION and prev["hashed_rows"]==12469,"previous inventory contract")
 need(fs(ROOT/"master10k_perceptual/candidate_pairs.jsonl")==prev["pair_output_sha256"]=="9c95e2d7dbc18d27357c268436cec10f205565396d15d18d0b6b994d306cc4ae","previous pair pin")
 need(fs(new)=="4891fd91ae0d47cd4a0e7a20cd4969cef9915258b0a63fdfba061a47cc70d97b","replacement journal pin")
 a=rows(old);b=rows(new)
 need(len(a)==12469 and len({x["sha256"] for x in a})==12469 and all(x["version"]==VERSION for x in a),"old descriptor coverage")
 need(len(b)==135 and len({x["sha256"] for x in b})==135,"new inventory coverage")
 p=[int(x["phash"],16) for x in a];d=[int(x["dhash"],16) for x in a]
 hashes=[x["sha256"] for x in a];seen=set(hashes);pairs=[];errors=[];exact=0;new_hashes=[]
 for i,x in enumerate(b):
  try:
   path=(ROOT/x["path"]).resolve();need(path.is_relative_to(ROOT/"master10k_commons_replacement"),"path escape")
   raw=path.read_bytes();need(len(raw)==x["bytes"] and sha(raw)==x["sha256"],"byte mismatch")
   need(hashlib.sha1(raw).hexdigest()==x["source_file_sha1"],"original SHA1 mismatch")
   with Image.open(io.BytesIO(raw)) as im:
    need(im.size==(x["width"],x["height"]),"dimension mismatch");im.load()
   need(x["source_metadata"].get("LicenseShortName")=="CC0","source license metadata mismatch")
   h,k=descriptor(raw);v,w=int(h,16),int(k,16)
   exact+=int(x["sha256"] in seen)
   for j,(pv,dv) in enumerate(zip(p,d)):
    pd=(v^pv).bit_count();dd=(w^dv).bit_count()
    if pd<=6 or dd<=4 or x["sha256"]==hashes[j]:
     pairs.append({"new_sha256":x["sha256"],"other_sha256":hashes[j],"other_pool":"prior" if j<len(a) else "replacement","phash_distance":pd,"dhash_distance":dd,"exact":x["sha256"]==hashes[j]})
   p.append(v);d.append(w);hashes.append(x["sha256"]);seen.add(x["sha256"])
   new_hashes.append({"sha256":x["sha256"],"version":VERSION,"phash":h,"dhash":k})
  except Exception as e:errors.append({"index":i,"reason":str(e)})
 write(OUT/"pairs.json",pairs);write(OUT/"new_hashes.json",new_hashes)
 summary={"scope":"incremental duplicate candidates only; no rights, privacy, split or model approval","status":"COMPLETE_INCREMENTAL_SCREEN_ONLY" if not errors else "INCOMPLETE","old_descriptors_reused":len(a),"new_candidates":len(b),"new_verified":len(new_hashes),"pair_comparisons":len(a)*len(new_hashes)+len(new_hashes)*(len(new_hashes)-1)//2,"cross_pool_candidates":sum(x["other_pool"]=="prior" for x in pairs),"within_replacement_candidates":sum(x["other_pool"]=="replacement" for x in pairs),"exact_matches":exact,"errors":errors,"algorithm":VERSION,"phash_radius":6,"dhash_radius":4,"old_descriptor_sha256":fs(old),"replacement_journal_sha256":fs(new),"pair_sha256":fs(OUT/"pairs.json"),"new_descriptor_sha256":fs(OUT/"new_hashes.json"),"model_tests_authorized":False,"rights_review_complete":False,"privacy_review_complete":False}
 write(OUT/"summary.json",summary);print(json.dumps(summary,sort_keys=True));need(not errors,"new candidate verification incomplete")
if __name__=="__main__":main()
