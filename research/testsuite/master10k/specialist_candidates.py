#!/usr/bin/env python3
"""Actual transparent non-neural specialist candidates. No access to reference truths.
Each algorithm has a narrow explicitly declared scope, not full task completion.
"""
import math,re,subprocess,tempfile,hashlib,io,zipfile,unicodedata
from pathlib import Path
from collections import Counter
import numpy as np
from PIL import Image,ImageOps,ImageFile
ImageFile.LOAD_TRUNCATED_IMAGES=False
ARMS={
 "T01":("verify-first","stage-first"),
 "T14":("verify-first","stage-first"),
 "T04":("sharpness","technical-composite"),
 "T05":("technical-rank","composition-proxy"),
 "T06":("page-brightness","page-texture"),
 "T07":("tesseract-block","tesseract-auto"),
 "T09":("time-gap","time-geo-gap"),
 "T10":("literal-rule","normalized-rule"),
 "T11":("token-overlap","bm25"),
 "T12":("frame-difference","histogram-difference"),
 "T13":("chronological-uniform","quality-coverage")
}
METRICS={"T01":{"invariants"},"T14":{"invariants"},"T04":{"spearman","binary"},"T05":{"preference","spearman"},"T06":{"multilabel"},"T07":{"cer","wer"},"T09":{"boundaries","clusters"},"T10":{"binary","multilabel"},"T11":{"retrieval"},"T12":{"boundaries"},"T13":{"invariants"}}
def need(x,msg):
 if not x:raise ValueError(msg)
def finite(x):return type(x) in (float,int) and math.isfinite(x)
def sha(b):return hashlib.sha256(b).hexdigest()
def file_sha(p):
 with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def safe(root,p):
 q=(root/p).resolve();need(q.is_relative_to(root),"path escape");return q
class Media:
 def __init__(self,root,rows):
  self.root=root.resolve();self.rows=rows;self.zips={}
 def close(self):
  for z in self.zips.values():z.close()
 def bytes(self,i):
  x=self.rows[i]
  if x.get("archive_path"):
   p=safe(self.root,x["archive_path"])
   if p not in self.zips:
    need(file_sha(p)==x["archive_sha256"],"archive changed");self.zips[p]=zipfile.ZipFile(p)
   b=self.zips[p].read(x["member"])
  else:b=safe(self.root,x["path"]).read_bytes()
  need(len(b)==x["bytes"] and sha(b)==x["sha256"],"media bytes changed")
  return b
 def image(self,i):
  with Image.open(io.BytesIO(self.bytes(i))) as im:
   return ImageOps.exif_transpose(im).convert("RGB")
def image_stats(im):
 # Fixed resize removes most resolution dependence; raw resolution retained separately.
 w,h=im.size;a=np.asarray(im.resize((256,256),Image.Resampling.BILINEAR),dtype=np.float32)/255
 g=a@np.array([.299,.587,.114],dtype=np.float32)
 lap=g[:-2,1:-1]+g[2:,1:-1]+g[1:-1,:-2]+g[1:-1,2:]-4*g[1:-1,1:-1]
 sharp=float(np.var(lap));dark=float(np.mean(g<.02));bright=float(np.mean(g>.98));exposure=float(g.mean())
 contrast=float(g.std());sat=float(np.mean(a.max(2)-a.min(2)))
 gy,gx=np.gradient(g);mag=np.hypot(gx,gy);den=float(mag.sum())
 ys,xs=np.indices(g.shape)
 # Proxy for spatial edge concentration near thirds, not subjective beauty.
 thirds=(np.minimum(abs(xs/255-1/3),abs(xs/255-2/3))<.08)|(np.minimum(abs(ys/255-1/3),abs(ys/255-2/3))<.08)
 thirds_energy=float(mag[thirds].sum())/den if den else 0
 return dict(sharp=sharp,clipping=dark+bright,exposure=exposure,contrast=contrast,saturation=sat,thirds=thirds_energy,resolution=w*h,white=float(np.mean(g>.8)),dark_ink=float(np.mean(g<.4)),horizontal=float(np.mean(np.abs(gy))),vertical=float(np.mean(np.abs(gx))))
def technical(s,arm):
 sharp=s["sharp"]/(s["sharp"]+.002)
 if arm in ("sharpness","technical-rank"):return sharp
 q=.5*sharp+.25*(1-s["clipping"])+.15*(1-min(1,abs(s["exposure"]-.5)*2))+.1*min(1,s["resolution"]/2000000)
 return q if arm=="technical-composite" else .7*q+.2*s["thirds"]+.1*min(1,s["contrast"]/.25)
def doc(s,arm):
 base=s["white"]>.35 and s["saturation"]<.18 and .005<s["dark_ink"]<.5
 if arm=="page-brightness":return int(base)
 return int(base and s["horizontal"]>.008 and s["horizontal"]>=.7*s["vertical"])
def norm(x):return unicodedata.normalize("NFKC",x).casefold()
def tokens(x):return re.findall(r"[^\W_]+",norm(x),flags=re.UNICODE)
def haversine(a,b):
 need(all(isinstance(x,list) and len(x)==2 and all(map(finite,x)) and abs(x[0])<=90 and abs(x[1])<=180 for x in (a,b)),"invalid coordinates")
 u,v=map(math.radians,a);x,y=map(math.radians,b);z=math.sin((x-u)/2)**2+math.cos(u)*math.cos(x)*math.sin((y-v)/2)**2
 return 12742*math.asin(math.sqrt(min(1,z)))
def events(ids,obs,arm,policy):
 ts=[obs[i].get("timestamp") for i in ids];need(all(map(finite,ts)) and ts==sorted(ts) and len(set(ids))==len(ids),"invalid chronological observations")
 clusters=[];bounds=[];g=0
 for j,i in enumerate(ids):
  if j:
   a,b=obs[ids[j-1]],obs[i];gap=ts[j]-ts[j-1]
   separate=gap>policy["gap_seconds"]
   if arm=="time-geo-gap" and a.get("gps") is not None and b.get("gps") is not None:
    separate|=haversine(a["gps"],b["gps"])>policy["distance_km"] and gap>policy["geo_min_gap_seconds"]
   if separate:g+=1;bounds.append(ts[j])
  clusters.append("event-"+str(g))
 return bounds,clusters
def album(i,obs,rule,arm):
 a=obs[i]
 if a.get("excluded") is True or a.get("eligible") is not True:return 0
 if "start" in rule and (not finite(a.get("timestamp")) or a["timestamp"]<rule["start"]):return 0
 if "end" in rule and (not finite(a.get("timestamp")) or a["timestamp"]>=rule["end"]):return 0
 if rule.get("kind") and a.get("kind")!=rule["kind"]:return 0
 # These are observed tags, not target membership labels.
 terms=rule.get("terms",[]);tag=a.get("tags",[])
 need(all(isinstance(x,str) for x in terms+tag),"invalid tag")
 if arm=="literal-rule":return int(set(terms)<=set(tag))
 return int(set(map(norm,terms))<=set(map(norm,tag)))
def search(ids,obs,query,arm):
 q=Counter(tokens(query));need(bool(q),"empty query")
 docs=[Counter(tokens(obs[i].get("text",""))) for i in ids];n=len(ids);avg=sum(sum(d.values()) for d in docs)/max(1,n)
 df=Counter(k for d in docs for k in d);out=[]
 for i,d in zip(ids,docs):
  if arm=="token-overlap":s=sum(min(v,d[k]) for k,v in q.items())
  else:
   length=sum(d.values());s=sum(v*math.log(1+(n-df[k]+.5)/(df[k]+.5))*(d[k]*2.2)/(d[k]+1.2*(.25+.75*length/max(avg,1e-12))) for k,v in q.items() if d[k])
  out.append((i,s))
 return [i for i,s in sorted(out,key=lambda a:(-a[1],a[0]))]
def executable(policy,key):
 x=policy[key];p=Path(x["path"]).resolve();need(p.is_file() and file_sha(p)==x["sha256"],"missing or changed pinned runtime "+key);return p
def ocr(im,arm,policy):
 exe=executable(policy,"tesseract");data=Path(policy["tessdata_dir"]).resolve();langs=policy["languages"]
 need(bool(langs) and all(re.fullmatch(r"[a-zA-Z0-9_]+",x) for x in langs),"invalid OCR languages")
 for l in langs:need(file_sha(safe(data,l+".traineddata"))==policy["language_sha256"][l],"OCR language changed")
 with tempfile.TemporaryDirectory() as d:
  p=Path(d)/"input.png";im.save(p)
  q=subprocess.run([str(exe),str(p),"stdout","--tessdata-dir",str(data),"-l","+".join(langs),"--psm","6" if arm=="tesseract-block" else "3"],capture_output=True,timeout=120)
  need(q.returncode==0,"OCR runtime failed");return q.stdout.decode("utf-8").rstrip("\n\f")
def shot_boundaries(raw,arm,policy):
 exe=executable(policy,"ffmpeg");fps=policy["sample_fps"];limit=policy["max_video_seconds"]
 need(finite(fps) and 0<fps<=4 and finite(limit) and 0<limit<=180,"invalid video bounds")
 with tempfile.TemporaryDirectory() as d:
  p=Path(d)/"media";p.write_bytes(raw)
  q=subprocess.run([str(exe),"-nostdin","-v","error","-i",str(p),"-t",str(limit),"-an","-sn","-vf",f"fps={fps},scale=64:64,format=rgb24","-f","rawvideo","pipe:1"],capture_output=True,timeout=120)
  need(q.returncode==0 and len(q.stdout)%12288==0,"video decoding failed")
  a=np.frombuffer(q.stdout,dtype=np.uint8).reshape(-1,64,64,3).astype(np.float32)/255;need(len(a)>1,"not enough frames")
  if arm=="frame-difference":s=np.mean(abs(np.diff(a,axis=0)),axis=(1,2,3))
  else:
   v=np.stack([np.concatenate([np.histogram(x[:,:,k],bins=16,range=(0,1))[0]/4096 for k in range(3)]) for x in a]);s=np.sum(abs(np.diff(v,axis=0)),axis=1)/6
  return [float((i+1)/fps) for i in np.flatnonzero(s>=policy["thresholds"][arm])]
def film(ids,obs,arm,policy):
 # Actual deterministic editorial candidate sequence, only invariant assessment here.
 eligible=[i for i in ids if obs[i].get("eligible") is True and obs[i].get("excluded") is not True and finite(obs[i].get("timestamp")) and finite(obs[i].get("duration")) and obs[i]["duration"]>0]
 eligible.sort(key=lambda i:(obs[i]["timestamp"],i))
 total=policy["duration_budget"];need(finite(total) and total>0,"invalid film budget")
 cap=policy["max_clips"];need(type(cap)==int and cap>0,"invalid film clip cap")
 if arm=="quality-coverage":
  # Group candidates by chronological bins, highest externally computed quality first.
  bins=np.array_split(np.array(eligible,dtype=object),min(cap,len(eligible))) if eligible else []
  order=[min(list(b),key=lambda i:(-float(obs[i].get("quality",0)),i)) for b in bins]
 else:
  order=[eligible[int(j)] for j in np.linspace(0,len(eligible)-1,min(cap,len(eligible)),dtype=int)] if eligible else []
 clips=[];used=0.
 for i in order:
  d=min(obs[i]["duration"],policy["clip_seconds"],total-used)
  if d<=0:break
  clips.append({"id":i,"start":0.,"duration":d});used+=d
 clips.sort(key=lambda x:(obs[x["id"]]["timestamp"],x["id"]))
 return clips
def predict(task,metric,arm,case,obs,media,policy):
 need(arm in ARMS[task] and metric in METRICS[task],"unsupported arm or metric")
 ids=case["media_ids"];need(ids and len(set(ids))==len(ids),"invalid media list")
 if task in ("T01","T14"):
  from portable_media_probe import check_media
  need(len(ids)==1,"single portable media case")
  i=ids[0];row=media.rows[i]
  return check_media(media.bytes(i),row["sha256"],row["kind"],arm,case["invariant"])
 if task in ("T04","T05"):
  v=[technical(image_stats(media.image(i)),arm) for i in ids]
  if metric=="preference":
   need(len(v)==2,"pair required");delta=v[0]-v[1];t=policy["tie_margin"];return (1 if delta>t else -1 if delta<-t else 0),None
  need(len(v)==1,"single image required");return (int(v[0]>=policy["thresholds"][arm]) if metric=="binary" else v[0]),None
 if task=="T06":
  need(len(ids)==1 and policy["label_order"]==["document"],"document-only label contract")
  return [doc(image_stats(media.image(ids[0])),arm)],None
 if task=="T07":
  need(len(ids)==1,"single OCR image");return ocr(media.image(ids[0]),arm,policy),None
 if task=="T09":
  b,c=events(ids,obs,arm,policy);return (b if metric=="boundaries" else c),None
 if task=="T10":
  need(len(ids)==1,"single album case");rules=case["rules"];v=[album(ids[0],obs,r,arm) for r in rules];need(bool(v),"no rules")
  need(metric!="binary" or len(v)==1,"one binary rule required")
  return (v[0] if metric=="binary" else v),None
 if task=="T11":return search(ids,obs,case["query"],arm),None
 if task=="T12":
  need(len(ids)==1 and media.rows[ids[0]]["kind"]=="video" and obs[ids[0]]["duration"]<=policy["max_video_seconds"],"video outside declared scope")
  return shot_boundaries(media.bytes(ids[0]),arm,policy),None
 clips=film(ids,obs,arm,policy);selected=[x["id"] for x in clips]
 check=case["invariant"]
 if check=="eligible-only":v=all(obs[i].get("eligible") is True and obs[i].get("excluded") is not True for i in selected)
 elif check=="duration-budget":v=sum(x["duration"] for x in clips)<=policy["duration_budget"]+1e-8
 elif check=="chronology":v=selected==sorted(selected,key=lambda i:(obs[i]["timestamp"],i))
 elif check=="unique":v=len(selected)==len(set(selected))
 elif check=="nonempty-when-eligible":v=bool(clips) or not any(obs[i].get("eligible") is True and obs[i].get("excluded") is not True and finite(obs[i].get("duration")) and obs[i]["duration"]>0 for i in ids)
 else:raise ValueError("unknown film invariant")
 return bool(v),{"clips":clips}
