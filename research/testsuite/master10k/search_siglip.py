#!/usr/bin/env python3
"""T11 multilingual image/text search with pinned local SigLIP2 text tower.
Compare against lexical search and rank fusion over identical judged galleries.
No reference captions are provided as observable search metadata.
Development/validation only, with no confirmatory or product claim.
"""
import argparse,json,math,os,platform,sys
from pathlib import Path
import numpy as np
from semantic_probe import load_features,sha,need,component_ids
from retrieval_probe import rank_scores
from specialist_candidates import tokens
from specialist_run import gate
from evaluate_native import evaluate
from campaign_runner import atomic,contained
from collections import Counter
ARMS=("token-overlap","bm25","siglip2-text-image","bm25+siglip2:0.25","bm25+siglip2:0.5","bm25+siglip2:0.75")
TINY_ARMS=("tinyclip-text-image",)+tuple(f"{prefix}:{w}" for prefix in ("bm25+tinyclip","siglip2+tinyclip") for w in (.25,.5,.75))+("bm25+siglip2+tinyclip:equal",)
def search_arms(policy):
 return ARMS+TINY_ARMS if "tinyclip" in policy else ARMS
def inspect(root,bundle,manifest):
 b=json.loads(bundle.read_text());mh=sha(manifest);m=json.loads(manifest.read_text())
 need(b["schema"]=="albumist-T11-search-v1" and b["frozen"] is True and b["reference_review"]=="approved" and b["observation_review"]=="approved" and b["manifest_sha256"]==mh,"unreviewed search contract")
 need(m["schema"]=="albumist-master10k-v1" and m["frozen"] is True and sum(x["kind"]=="natural_photo" for x in m["rows"])>=10000,"unapproved manifest")
 for p,h in b["inputs"].items():
  f=contained(root,p);need(f.is_file() and sha(f)==h,"input pin mismatch")
 names=[b[k] for k in ("plan","reference","queries","observations","policy")];need(len(set(names))==5 and all(n in b["inputs"] for n in names),"missing pinned inputs")
 plan,refs,queries,obs,pol=[json.loads(contained(root,n).read_text()) for n in names]
 split=plan["split"];need(plan["task"]=="T11" and plan["metric"]=="retrieval" and split in ("dev","validation") and plan["frozen"] is True and plan["corpus_sha256"]==mh and "plan_sha256" not in plan,"plan mismatch")
 for k,n in zip(("reference_sha256","query_sha256","observation_sha256","policy_sha256"),names[1:]):need(plan[k]==b["inputs"][n],"plan pin mismatch")
 need(set(plan["candidate_arms"])==set(search_arms(pol)) and len(plan["candidate_arms"])==len(search_arms(pol)) and type(plan["k"])==int and plan["k"]>0,"candidate/metric contract")
 need(pol["frozen"] is True and pol["model_rights_review"]=="approved" and pol["weights_sha256"]=="612923381c76ec5a9bed335d1c48827e3f2e506ac31b044b63b2031fadee6a0b" and pol["max_length"]==64,"text tower pin missing")
 if "tinyclip" in pol:
  t=pol["tinyclip"]
  need(t["model_rights_review"]=="approved" and t["revision"]=="a2a8c6eaa2549ad66eb7c31b85022bf58273a26c" and t["max_length"]==77 and t["weights_sha256"]=="9339ee3d736344d0ddcaa6c03edc9f89688f08caaea5401220885233da726fcc","TinyCLIP text policy unapproved")
 rows=[x for x in m["rows"] if x["kind"] in ("natural_photo","catalog","document_photo","document_scan","screenshot","synthetic")];idx={x["id"]:i for i,x in enumerate(rows)}
 expected=sorted(plan["case_ids"]);need(bool(expected) and len(set(expected))==len(expected) and sorted(x["id"] for x in refs)==expected==sorted(x["id"] for x in queries),"case mismatch")
 by={x["id"]:x for x in refs};needed=set()
 for q in queries:
  need(set(q)=={"id","query","language","gallery"} and isinstance(q["query"],str) and q["query"].strip() and isinstance(q["language"],str) and q["language"],"invalid query")
  r=by[q["id"]];g=q["gallery"];need(len(g)>=2 and len(set(g))==len(g) and set(g)==set(r["truth"])==set(r["media_ids"]),"gallery must be fully judged, same candidates")
  need(any(v>0 for v in r["truth"].values()) and any(v==0 for v in r["truth"].values()),"need judged positive and negative")
  need(r["adjudicated"] is True and r["split"]==split and all(i in idx and rows[idx[i]]["split"]==split for i in g),"split/reference mismatch")
  need(any(r["group"] in rows[idx[i]]["groups"] for i in g),"unbound group")
  needed.update(g)
 need(set(obs)==needed and all(isinstance(v,dict) and set(v)=={"text","provenance_sha256"} and isinstance(v["text"],str) and len(v["provenance_sha256"])==64 for v in obs.values()),"missing observed independent text")
 need(pol["observation_source_review"]=="independent_of_relevance_and_reference_captions","reference caption leakage review missing")
 plan["plan_sha256"]=b["inputs"][b["plan"]];return b,plan,refs,queries,obs,pol,rows,idx
def lexical(gallery,obs,query):
 q=Counter(tokens(query));docs=[Counter(tokens(obs[i]["text"])) for i in gallery];n=len(docs)
 lengths=[sum(d.values()) for d in docs];avg=max(1e-12,sum(lengths)/n);df=Counter(k for d in docs for k in d)
 overlap=[];bm=[]
 for d,length in zip(docs,lengths):
  overlap.append(sum(min(v,d[k]) for k,v in q.items()))
  bm.append(sum(v*math.log(1+(n-df[k]+.5)/(df[k]+.5))*(d[k]*2.2)/(d[k]+1.2*(.25+.75*length/avg)) for k,v in q.items() if d[k]))
 return np.asarray(overlap),np.asarray(bm)
def rank(ids,s):
 return [ids[i] for i in np.lexsort((np.asarray(ids),-s))]
def execute(a):
 b,plan,refs,queries,obs,pol,rows,idx=inspect(a.root.resolve(),a.bundle,a.manifest);mh=sha(a.manifest);gate(a.out,mh)
 z,checkpoint=load_features(a.out,mh,rows,"siglip2")
 state=json.loads((a.out/"state.json").read_text())["stages"]["features-siglip2"]
 cp=[contained(a.out,p) for p in state["evidence"] if Path(p).name=="checkpoint.json"];need(len(cp)==1,"missing image tower receipt")
 image_identity=json.loads((cp[0].parent/"identity.json").read_text());need(image_identity["manifest"]==mh and image_identity["arm"]=="siglip2","image identity mismatch")
 # Same full model and tokenizer directory as the image tower. Pin each file before loading.
 model_dir=Path(pol["model_dir"]).resolve();assets={str(p.relative_to(model_dir)):sha(p) for p in sorted(model_dir.rglob("*")) if p.is_file()}
 need(assets==pol["asset_sha256"]==image_identity["assets"] and assets["model.safetensors"]==pol["weights_sha256"],"model/tokenizer asset drift")
 os.environ.update({"HF_HUB_OFFLINE":"1","TRANSFORMERS_OFFLINE":"1","HF_HUB_DISABLE_TELEMETRY":"1","TOKENIZERS_PARALLELISM":"false"})
 import torch,transformers
 from transformers import AutoModel,AutoTokenizer
 need(torch.__version__==pol["torch"]==image_identity["runtime"]["torch"] and transformers.__version__==pol["transformers"]==image_identity["runtime"]["transformers"],"runtime mismatch")
 torch.set_num_threads(2);model=AutoModel.from_pretrained(model_dir,local_files_only=True,trust_remote_code=False,use_safetensors=True).eval()
 tok=AutoTokenizer.from_pretrained(model_dir,local_files_only=True,trust_remote_code=False)
 identity={"bundle":sha(a.bundle),"manifest":mh,"checkpoint":checkpoint,"weights":pol["weights_sha256"],"assets":assets,"code":sha(Path(__file__)),"loader":sha(Path(__file__).with_name("semantic_probe.py")),"torch":torch.__version__,"transformers":transformers.__version__,"numpy":np.__version__}
 tiny=None
 if "tinyclip" in pol:
  from transformers import CLIPModel,CLIPTokenizerFast
  spec=pol["tinyclip"];tz,tcp=load_features(a.out,mh,rows,"tinyclip")
  st=json.loads((a.out/"state.json").read_text())["stages"]["features-tinyclip"]
  pp=[contained(a.out,p) for p in st["evidence"] if Path(p).name=="checkpoint.json"];need(len(pp)==1,"missing TinyCLIP image receipt")
  ident=json.loads((pp[0].parent/"identity.json").read_text());cc=json.loads(pp[0].read_text())
  import hashlib
  need(hashlib.sha256(json.dumps(ident,sort_keys=True).encode()).hexdigest()==cc["execution_identity"],"TinyCLIP identity digest mismatch")
  base=Path(spec["model_dir"]).resolve();ta={name:sha(contained(base,name)) for name in spec["asset_sha256"]}
  need(ident["manifest"]==mh and ident["arm"]=="tinyclip" and ta==spec["asset_sha256"]==ident["assets"] and ta["model.safetensors"]==spec["weights_sha256"],"TinyCLIP image/text mismatch")
  need(str(torch.__version__)==spec["torch"]==ident["runtime"]["torch"] and transformers.__version__==spec["transformers"]==ident["runtime"]["transformers"],"TinyCLIP runtime mismatch")
  tm=CLIPModel.from_pretrained(base,local_files_only=True,use_safetensors=True).eval()
  tt=CLIPTokenizerFast(tokenizer_file=str(base/"tokenizer.json"))
  need(tt.eos_token_id is not None and tt.bos_token_id is not None,"invalid CLIP tokenizer")
  tiny=(tz,tm,tt);identity["tinyclip"]={"checkpoint":tcp,"assets":ta,"policy":spec}
 predictions={arm:[] for arm in search_arms(pol)};details=[]
 for start in range(0,len(queries),32):
  qs=queries[start:start+32];t=tok([x["query"] for x in qs],padding="max_length",truncation=True,max_length=64,return_tensors="pt")
  with torch.inference_mode():v=model.get_text_features(**t)
  need(isinstance(v,torch.Tensor) and v.shape==(len(qs),z.shape[1]),"text feature shape");v=v.detach().float().cpu().numpy();n=np.linalg.norm(v,axis=1,keepdims=True)
  need(np.isfinite(v).all() and (n>0).all(),"invalid text feature");v/=n
  tv=None
  if tiny:
   tz,tm,tt=tiny;ti=tt([x["query"] for x in qs],padding="max_length",truncation=True,max_length=77,return_tensors="pt")
   with torch.inference_mode():tv=tm.text_projection(tm.text_model(input_ids=ti["input_ids"],attention_mask=ti["attention_mask"]).pooler_output)
   need(tv.shape==(len(qs),tz.shape[1]),"TinyCLIP text shape");tv=tv.detach().float().cpu().numpy();norm=np.linalg.norm(tv,axis=1,keepdims=True)
   need(np.isfinite(tv).all() and (norm>0).all(),"invalid TinyCLIP features");tv/=norm
  for j,(q,u) in enumerate(zip(qs,v)):
   ids=q["gallery"];s=z[[idx[i] for i in ids]]@u;over,bm=lexical(ids,obs,q["query"])
   rs=rank_scores(s);rb=rank_scores(bm)
   values={"token-overlap":over,"bm25":bm,"siglip2-text-image":s}
   for w in (.25,.5,.75):values[f"bm25+siglip2:{w}"]=w*rb+(1-w)*rs
   if tiny:
    ts=tz[[idx[i] for i in ids]]@tv[j];rt=rank_scores(ts);values["tinyclip-text-image"]=ts
    for w in (.25,.5,.75):
     values[f"bm25+tinyclip:{w}"]=w*rb+(1-w)*rt
     values[f"siglip2+tinyclip:{w}"]=w*rs+(1-w)*rt
    values["bm25+siglip2+tinyclip:equal"]=(rb+rs+rt)/3
   for arm,score in values.items():predictions[arm].append({"id":q["id"],"status":"ok","prediction":rank(ids,score)})
   details.append({"id":q["id"],"language":q["language"],"gallery_size":len(ids)})
 artifacts={};results=[]
 for arm,rr in predictions.items():
  f=a.work/(arm.replace(":","_").replace("+","_")+".json");atomic(f,{"identity":identity,"arm":arm,"rows":rr});h=sha(f);artifacts[str(f.relative_to(a.out))]=h
  results.append(evaluate(plan,refs,{"arm":arm,"plan_sha256":plan["plan_sha256"],"corpus_sha256":mh,"execution_sha256":h,"rows":rr}))
 f=a.work/("results-"+a.report.stem+".json");atomic(f,{"status":"T11_SEARCH_EVALUATED_NOT_CONFIRMED","identity":identity,"cases":details,"results":results,"scope":"All approved fully judged galleries, all frozen lexical/neural/fusion arms. Validation/development only. Not a complete search or native result."});artifacts[str(f.relative_to(a.out))]=sha(f)
 with a.report.open("x") as h:json.dump({"status":"T11_SEARCH_EVALUATED_NOT_CONFIRMED","complete":True,"artifacts":artifacts},h)
 return 0
def main():
 p=argparse.ArgumentParser();p.add_argument("--root",type=Path,required=True);p.add_argument("--bundle",type=Path,required=True);p.add_argument("--manifest",type=Path,required=True);p.add_argument("--out",type=Path,required=True);p.add_argument("--work",type=Path,required=True);p.add_argument("--report",type=Path,required=True);return execute(p.parse_args())
if __name__=="__main__":sys.exit(main())
