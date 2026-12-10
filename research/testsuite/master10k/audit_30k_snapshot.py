#!/usr/bin/env python3
"""Incremental audit of a frozen append-only journal prefix; no inference or admission."""
import argparse,fcntl,hashlib,io,json,os,re
from pathlib import Path
from PIL import Image
from replacement_incremental_audit import descriptor,VERSION
OLD="f62b72a055d92f7b210e1710b0de6252df5126d8bb308f406db556a72d623171"
REP="4915313517106c9c61fb0d8737cb3138968eac14e0c89419e8502975501483c8"
def sha(b):return hashlib.sha256(b).hexdigest()
def need(x,m):
 if not x:raise ValueError(m)
def pin(p,h):
 b=p.read_bytes();need(sha(b)==h,"input digest mismatch: "+p.name);return b
def atomic(p,x):
 t=p.with_suffix(".tmp")
 with t.open("w") as f:json.dump(x,f,sort_keys=True,separators=(",",":"));f.flush();os.fsync(f.fileno())
 os.replace(t,p)
def parse(lines):return [json.loads(l) for l in lines]
def desc(x):
 need(x["version"]==VERSION and re.fullmatch("[0-9a-f]{64}",x["sha256"]) and all(re.fullmatch("[0-9a-f]{16}",x[k]) for k in ("phash","dhash")),"invalid descriptor")
 return (x["sha256"],int(x["phash"],16),int(x["dhash"],16))
def compare(x,prior):
 h,p,d=desc(x);out=[]
 for oh,op,od in prior:
  pd,dd=(p^op).bit_count(),(d^od).bit_count()
  if h==oh or pd<=6 or dd<=4:out.append({"new_sha256":h,"other_sha256":oh,"phash_distance":pd,"dhash_distance":dd,"exact":h==oh})
 return out
def prefix(lines,n):return sha(b"".join(lines[:n]))
def restore(out,lines,base):
 p=list(base);n=0;chain="0"*64;total=0
 for f in sorted(out.glob("chunk_*.json")):
  raw=f.read_bytes();j=json.loads(raw);end=j["end"]
  need(f.name==f"chunk_{n:08d}.json" and j["start"]==n and n<end<=len(lines),"checkpoint sequence")
  need(j["previous_sha256"]==chain and j["journal_prefix_sha256"]==prefix(lines,end),"checkpoint chain or changed journal prefix")
  ds=j["descriptors"];need(len(ds)==end-n,"checkpoint coverage")
  need([x["sha256"] for x in ds]==[x["sha256"] for x in parse(lines[n:end])],"checkpoint row identities")
  need(j["pair_comparisons"]==len(p)*len(ds)+len(ds)*(len(ds)-1)//2,"checkpoint pair coverage")
  p.extend(map(desc,ds));total+=len(j["pairs"]);n=end;chain=sha(raw)
 need(len({x[0] for x in p})==len(p),"duplicate exact checkpoint")
 return n,p,chain,total
def verify(root,x):
 path=(root/x["path"]).resolve()
 need(path.is_relative_to(root/"master30k_commons"),"path escape")
 raw=path.read_bytes()
 need(len(raw)==x["bytes"] and sha(raw)==x["sha256"] and hashlib.sha1(raw).hexdigest()==x["source_file_sha1"],"original bytes mismatch")
 need(x["source_metadata"].get("LicenseShortName")=="CC0","source license metadata mismatch")
 with Image.open(io.BytesIO(raw)) as im:
  need(im.format=="JPEG" and im.size==(x["width"],x["height"]),"decode/dimensions mismatch");im.load()
 p,d=descriptor(raw)
 return {"sha256":x["sha256"],"version":VERSION,"phash":p,"dhash":d}
def journal_prefix_matches(journal,raw):
 with journal.open("rb") as f:return f.read(len(raw))==raw

def run(root,expected,count,budget,snapshot=None):
 root=root.resolve();out=root/"master30k_incremental_audit";out.mkdir(exist_ok=True)
 need(1<=budget<=256,"bounded batch")
 with (out/"writer.lock").open("a") as lock:
  fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
  old=parse(pin(root/"master10k_perceptual/hashes.jsonl",OLD).splitlines())
  rep=json.loads(pin(root/"master10k_replacement_incremental_audit_v1/new_hashes.json",REP))
  need(len(old)==12469 and len(rep)==135,"prior descriptor counts")
  base=list(map(desc,old+rep));need(len({x[0] for x in base})==12604,"prior exact unique")
  journal=root/"master30k_commons/rows.jsonl"
  raw=pin(journal,expected) if snapshot is None else snapshot
  need(isinstance(raw,bytes) and sha(raw)==expected and journal_prefix_matches(journal,raw),"snapshot digest or prefix mismatch")
  lines=raw.splitlines(keepends=True)
  need(len(lines)==count and all(x.endswith(b"\n") for x in lines),"journal coverage")
  rs=parse(lines);hs=[x["sha256"] for x in rs];need(len(set(hs))==count and not(set(hs)&{x[0] for x in base}),"journal exact overlap")
  n,prior,chain,total=restore(out,lines,base);start=n;end=min(count,n+budget)
  ds=[];pairs=[];comparisons=0
  for x in rs[n:end]:
   d=verify(root,x);pairs.extend(compare(d,prior));comparisons+=len(prior);prior.append(desc(d));ds.append(d)
  need(journal_prefix_matches(journal,raw),"journal prefix changed during audit")
  if snapshot is None:need(sha(journal.read_bytes())==expected,"journal changed during audit")
  if ds:
   chunk={"start":start,"end":end,"previous_sha256":chain,"journal_prefix_sha256":prefix(lines,end),"descriptors":ds,"pairs":pairs,"pair_comparisons":comparisons}
   q=out/f"chunk_{start:08d}.json";need(not q.exists(),"immutable checkpoint collision");atomic(q,chunk);chain=sha(q.read_bytes())
  summary={"scope":"incremental duplicate screen only; no rights/privacy admission or inference","status":"COMPLETE_INCREMENTAL_SCREEN_ONLY" if end==count else "PARTIAL_RESUMABLE","journal_sha256":expected,"journal_rows":count,"snapshot_mode":snapshot is not None,"prior_descriptors_reused":12604,"previously_screened":start,"new_screened":end-start,"screened_total":end,"new_pair_comparisons":comparisons,"all_pair_comparisons":12604*end+end*(end-1)//2,"candidate_pairs_total":total+len(pairs),"checkpoint_chain_sha256":chain,"algorithm":VERSION,"rights_review_complete":False,"privacy_review_complete":False,"model_tests_authorized":False}
  atomic(out/"summary.json",summary);print(json.dumps(summary,sort_keys=True))
  return summary
def main():
 p=argparse.ArgumentParser();p.add_argument("--root",type=Path,default=Path.cwd());p.add_argument("--journal-sha256",required=True);p.add_argument("--count",type=int,required=True);p.add_argument("--budget",type=int,default=128);a=p.parse_args();run(a.root,a.journal_sha256,a.count,a.budget)
if __name__=="__main__":main()
