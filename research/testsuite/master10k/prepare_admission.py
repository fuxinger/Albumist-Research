#!/usr/bin/env python3
"""Real corpus admission preparation, using the completed byte/perceptual audit.
Conservatively quarantine cross-split connected components; no duplicate verdict.
Do not promote inspected/development material into holdout. No model execution."""
import csv,hashlib,json,re,collections,urllib.parse
from pathlib import Path
ROOT=Path.cwd().resolve();OUT=ROOT/"master10k_admission";OUT.mkdir(exist_ok=True)
def need(x,msg):
 if not x:raise ValueError(msg)
def sha(p):
 with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def load(n):
 p=ROOT/n;return json.loads(p.read_text()),sha(p)
def lines(n):
 p=ROOT/n;return [json.loads(l) for l in p.read_text().splitlines()],sha(p)
def normalized_url(s):
 u=urllib.parse.urlsplit(s or "")
 if u.scheme not in ("http","https") or not u.netloc:return ""
 return u.netloc.lower().removeprefix("www.")+urllib.parse.unquote(u.path).rstrip("/").casefold()
def main():
 m,mh=load("master10k_reconciled_latest/candidate_manifest.json");a,ah=load("master10k_perceptual/summary.json");p,ph=lines("master10k_perceptual/candidate_pairs.jsonl");labels,lh=lines("master10k_verified_label_overlay/labels.jsonl")
 need(mh=="a4e37bcb15245a87b2ed316ebde0adea1bcb6a40471b8a462f7b8df834d01d4c","unexpected terminal inventory")
 need(a["complete_snapshot"] and a["pair_scan_complete"] and a["pending"]==0 and not a["errors"] and a["pair_output_sha256"]==ph,"incomplete perceptual audit")
 need(lh=="33a864c8001ed348f86adbe236d6a14914368e819f4fdc42435f8a206acfd629","label overlay changed")
 need(a["snapshot_pins"]==m["source_pins"],"inventory and audit snapshots differ")
 rows=m["rows"];need(len(rows)==a["rows"]==a["hashed_rows"] and len(p)==a["candidate_pairs"],"coverage mismatch")
 index={(x["source"],x["id"]):i for i,x in enumerate(rows)};need(len(index)==len(rows)==len({x["sha256"] for x in rows}),"duplicate identity")
 parent=list(range(len(rows)));keys={};edge_counts=collections.Counter()
 def find(i):
  while parent[i]!=i:parent[i]=parent[parent[i]];i=parent[i]
  return i
 def union(i,j):
  a,b=find(i),find(j)
  if a!=b:parent[max(a,b)]=min(a,b)
 def key(i,t,v):
  if not v:return
  k=(t,v)
  if k in keys:union(i,keys[k]);edge_counts[t]+=1
  else:keys[k]=i
 bulk,bh=load("bulk_public29/manifest.json");commons={x["sha256"]:x.get("metadata",{}) for x in bulk["rows"] if x["source"]=="commons-quality"}
 lab={x["id"]:x for x in labels};need(len(lab)==len(labels)==sum(x["source"]=="openimages-v7" for x in rows),"overlay coverage")
 privacy_classes=collections.defaultdict(set)
 f=ROOT/"master10k_reference_sources/classes.csv"
 with f.open(encoding="utf-8-sig",newline="") as h:
  names={r["LabelName"]:r["DisplayName"] for r in csv.DictReader(h)}
 # Observable labels are screening signals, never a proof of identity or privacy absence.
 terms={"human_presence":r"^(person|man|woman|boy|girl|child|baby|human body|human face|human head|human eye|human hand|human mouth|human nose|human hair|human arm|human leg|human foot|human ear|human beard)$",
 "document_or_identifier":r"\b(passport|identity document|identity card|driver.s license|license plate|number plate|credit card|bank statement|medical record|birth certificate|social security|receipt|invoice)\b",
 "medical_or_intimate":r"\b(medical record|medical imaging|x-ray|mammogram|nudity|nude|underwear|lingerie|swimsuit|surgical procedure)\b"}
 for k,n in names.items():
  for tag,pattern in terms.items():
   if re.search(pattern,n,re.I):privacy_classes[k].add(tag)
 for i,x in enumerate(rows):
  need(x["split"] in ("dev","validation","holdout") and x["group"],"missing original split/group")
  key(i,"original_group",x["group"]);s=x["source"]
  if s=="openimages-v7":
   y=lab[x["id"]];need(y["sha256"]==x["sha256"],"overlay image identity drift")
   need(all(type(v)==int and v in (0,1) for v in y["labels"].values()),"invalid verified label")
   x["labels"]=y["labels"];x["label_overlay_sha256"]=lh
   a0=x["attribution"];key(i,"author_profile",normalized_url(a0.get("AuthorProfileURL")));key(i,"original_md5",a0.get("OriginalMD5"));key(i,"original_page",normalized_url(a0.get("OriginalLandingURL")))
   u=normalized_url(a0.get("OriginalLandingURL"));match=re.fullmatch(r"flickr\.com/photos/[^/]+/([0-9]+)",u)
   if match:key(i,"flickr_photo_id",match[1])
  elif s=="commons-quality":
   x["attribution"]=commons.get(x["sha256"],{});key(i,"original_page",normalized_url(x["attribution"].get("page")));key(i,"commons_author",(x["attribution"].get("author") or "").casefold())
 for e in p:
  ix=[]
  for k in ("a","b"):
   t=e[k];i=index[t["source"],t["id"]];need(rows[i]["sha256"]==t["sha256"] and rows[i]["split"]==t["split"],"pair drift");ix.append(i)
  need(ix[0]!=ix[1] and (e["phash_distance"]<=6 or e["dhash_distance"]<=4),"invalid pair")
  union(*ix);edge_counts["perceptual_candidate"]+=1
 comps=collections.defaultdict(list)
 for i in range(len(rows)):comps[find(i)].append(i)
 conflicted={k for k,v in comps.items() if len({rows[i]["split"] for i in v})>1}
 admitted=[];quarantine=[];reason_counts=collections.Counter();privacy=collections.Counter();source_split=collections.Counter();metadata_license=collections.Counter();groups_by_source=collections.defaultdict(set)
 for root,indices in comps.items():
  g="component:"+hashlib.sha256("|".join(sorted(rows[i]["sha256"] for i in indices)).encode()).hexdigest()
  for i in indices:
   x=rows[i];s=x["source"];a0=x.get("attribution",{});reasons=[]
   if root in conflicted:reasons.append("cross_split_component")
   if x["kind"]!="natural_photo":reasons.append("separate_media_kind")
   if s=="openimages-v7":
    complete=all(a0.get(k) for k in ("Author","AuthorProfileURL","Title","OriginalURL","OriginalLandingURL","License","OriginalMD5")) and a0["License"]=="https://creativecommons.org/licenses/by/2.0/" and x.get("source_url")
    license_state="publisher_per_image_cc_by_2_metadata" if complete else "incomplete_metadata"
   elif s=="commons-quality":
    complete=all(a0.get(k) for k in ("author","file","page","url","license")) and a0["license"] in ("CC0","Public domain")
    license_state="commons_declared_cc0_pd" if complete else "incomplete_metadata"
   elif s=="gldv2":license_state="publisher_index_cc0_pd_scope_individual_pending";complete=False
   else:license_state="catalog_license_pending";complete=False
   metadata_license[license_state]+=1
   if not complete:reasons.append("individual_license_metadata_gap")
   tags={t for c,v in x.get("labels",{}).items() if v==1 for t in privacy_classes[c]}
   if s=="commons-quality" and a0.get("subject")=="people":tags.add("human_presence")
   if not tags:tags.add("no_positive_screening_flag_unknown_not_safe")
   for t in tags:privacy[t]+=1
   x["groups"]=[x["group"],g];x["rights_status"]="pending";x["privacy_status"]="pending";x["declared_license_evidence"]=license_state;x["privacy_review_queue"]=sorted(tags)
   if reasons:
    for t in reasons:reason_counts[t]+=1
    quarantine.append({"row":x,"reasons":reasons})
   else:
    admitted.append(x);source_split[(s,x["split"])]+=1;groups_by_source[s].add(g)
 # Every candidate edge among remaining rows is same-split, with a shared component.
 chosen={(x["source"],x["id"]):x for x in admitted}
 for e in p:
  aa,bb=[chosen.get((e[k]["source"],e[k]["id"])) for k in ("a","b")]
  if aa and bb:need(aa["split"]==bb["split"] and aa["groups"][-1]==bb["groups"][-1],"remaining perceptual leakage")
 seen={}
 for x in admitted:
  for g in x["groups"]:need(seen.setdefault(g,x["split"])==x["split"],"remaining group leakage")
 pins={"inventory":mh,"perceptual_summary":ah,"candidate_pairs":ph,"label_overlay":lh,"commons_metadata":bh,"class_names":sha(f)}
 candidate={"schema":"albumist-master10k-admission-candidate-v1","frozen":False,"rows":admitted,"source_pins":pins,"cross_corpus_near_duplicate_review":"pending","independent_group_split_review":"pending","model_tests_authorized":False,"scope":"Conservative exclusion of all observed cross-split components, not adjudicated duplicate truth, source independence, rights or privacy approval."}
 out=OUT/"candidate_manifest.json";out.write_text(json.dumps(candidate,ensure_ascii=False,indent=2));(OUT/"quarantine.json").write_text(json.dumps(quarantine,ensure_ascii=False,indent=2))
 result={"status":"GROUP_AND_PROVENANCE_PREPARATION_ONLY","source_pins":pins,"input_rows":len(rows),"candidate_natural_rows":len(admitted),"quarantined_rows":len(quarantine),"quarantine_reasons":dict(reason_counts),"cross_split_components":len(conflicted),"cross_split_component_rows":sum(len(comps[k]) for k in conflicted),"components":len(comps),"candidate_edges":len(p),"edge_counts":dict(edge_counts),"remaining_known_edge_leakage":0,"declared_license_inventory":dict(metadata_license),"privacy_screening_flags":dict(privacy),"candidate_source_splits":[{"source":s,"split":k,"count":v} for (s,k),v in sorted(source_split.items())],"component_groups_per_source":{s:len(g) for s,g in groups_by_source.items()},"candidate_manifest_sha256":sha(out),"rights_review_complete":False,"privacy_review_complete":False,"source_independent_holdout_complete":False,"model_tests_authorized":False}
 (OUT/"summary.json").write_text(json.dumps(result,indent=2));print(json.dumps(result),flush=True)
if __name__=="__main__":main()
