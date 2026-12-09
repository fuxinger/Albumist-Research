import json,sys,hashlib
from pathlib import Path
import numpy as np,cv2 as cv
from probe import ann,load,patch,change,center,unit,sal,measures,METHODS
base=Path(__file__).resolve().parent
r=json.loads((base/'results.json').read_text());rng=np.random.default_rng(241245);out=[]
for a in ann:
 orig,_=load(a['name']);im=cv.resize(orig,(320,320),interpolation=cv.INTER_AREA);m,box=patch(a['detail']);_,bg=patch(a['context'])
 for kind,amount in [('blur',2),('blur',5),('noise',12),('noise',30),('exposure',60),('exposure',110)]:
  noise=rng.normal(size=(box[2]-box[0],box[3]-box[1],3)).astype(np.float32);variants=[change(im,p,kind,amount,noise) for p in (box,bg)]
  for x,y in ((0,0),(160,0),(0,160),(160,160)):
   def padded(a):
    c=np.full((480,480,3),128,np.uint8);c[y:y+320,x:x+320]=a;return c
   ref=padded(im);oracle=np.zeros((480,480));oracle[y:y+320,x:x+320]=m
   weights={'ssim_uniform':unit(np.ones((480,480))),'ssim_center':center(480,480),'ssim_saliency':sal(ref),'ssim_oracle':unit(oracle)}
   vals=[measures(ref,padded(v),weights) for v in variants]
   out.append({'name':a['name'],'kind':kind,'amount':amount,'offset':[x,y],'pair':vals})
summary={m:{'correct':sum(v['pair'][1][m]-v['pair'][0][m]>1e-8 for v in out),'wrong':sum(v['pair'][1][m]-v['pair'][0][m]<-1e-8 for v in out)} for m in METHODS}
for v in summary.values():v['tie']=len(out)-v['correct']-v['wrong']
# Fraction of destination canvas filled under contain; independent of scaling resolution.
contain=[]
for c in r['crops']:
 h,w=c['image_shape'];a=c['aspect'][0]/c['aspect'][1];ratio=w/h;fill=min(ratio/a,a/ratio);contain.append({'name':c['name'],'aspect':c['aspect'],'fill':fill,'target_coverage':1.,'best_cover_target_coverage':c['max_coverage']})
data={'source_sha256':hashlib.sha256((base/'results.json').read_bytes()).hexdigest(),'rows':out,'summary':summary,'contain':contain,'impossible_cover':sum(c['best_cover_target_coverage']<1-1e-8 for c in contain),'mean_contain_fill':float(np.mean([c['fill'] for c in contain]))}
Path(sys.argv[1]).write_text(json.dumps(data,indent=2));print(json.dumps({k:v for k,v in data.items() if k not in ('rows','contain')},indent=2))
