import cv2 as c, numpy as np, json, hashlib, sys, time
from pathlib import Path
import skimage, sklearn, PIL
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
c.setNumThreads(1); c.setRNGSeed(226230)
root=Path(skimage.__file__).parent/'data'; sk=Path(sklearn.__file__).parent/'datasets/images'
folds=[['astronaut.png','brick.png','coffee.png','moon.png','rocket.jpg','grass.png','coins.png'],['chelsea.png','camera.png','hubble_deep_field.jpg','horse.png','sk:china.jpg','cell.png','page.png'],['sk:flower.jpg','clock_motion.png','gravel.png','ihc.png','chessboard_RGB.png','text.png','color.png']]
trans=['jpeg','gamma','resize','crop','rotation','mirror','padding','noise']
methods=['phash','dhash','hsv','orb','sift','fusion']
manifest=[]; timings={}; rng=np.random.default_rng(226230)
def load(n):
 p=sk/n[3:] if n.startswith('sk:') else root/n
 b=p.read_bytes(); a=c.imdecode(np.frombuffer(b,np.uint8),c.IMREAD_COLOR); assert a is not None
 manifest.append({'name':n,'sha256':hashlib.sha256(b).hexdigest(),'shape':list(a.shape)})
 return c.resize(a,(256,256),interpolation=c.INTER_AREA)
def distort(a,k):
 if k=='jpeg':return c.imdecode(c.imencode('.jpg',a,[c.IMWRITE_JPEG_QUALITY,25])[1],1)
 if k=='gamma':return np.uint8(np.clip(255*(a/255.)**1.7,0,255))
 if k=='resize':return c.resize(c.resize(a,(80,80),interpolation=c.INTER_AREA),(256,256))
 if k=='crop':return c.resize(a[32:212,45:235],(256,256))
 if k=='rotation':return c.warpAffine(a,c.getRotationMatrix2D((128,128),19,.86),(256,256),borderMode=c.BORDER_REFLECT)
 if k=='mirror':return c.flip(a,1)
 if k=='padding':return c.copyMakeBorder(c.resize(a,(192,192)),32,32,32,32,c.BORDER_CONSTANT,value=(20,20,20))
 if k=='noise':return np.uint8(np.clip(a.astype(float)+rng.normal(0,15,a.shape),0,255))
def bits(a):
 g=c.cvtColor(a,c.COLOR_BGR2GRAY); d=c.dct(c.resize(g,(32,32)).astype(np.float32))[:8,:8].ravel()[1:]; p=d>np.median(d); h=c.resize(g,(9,8)); return p,h[:,1:]>h[:,:-1]
orb=c.ORB_create(nfeatures=700); sift=c.SIFT_create(nfeatures=700)
def feature(a):
 g=c.cvtColor(a,c.COLOR_BGR2GRAY); p,d=bits(a); hsv=c.cvtColor(a,c.COLOR_BGR2HSV); h=c.calcHist([hsv],[0,1],None,[24,16],[0,180,0,256]).ravel();h=h/h.sum();
 return (p,d,h,orb.detectAndCompute(g,None),sift.detectAndCompute(g,None))
def geo(x,y,norm):
 kp,des=x;kq,det=y
 if des is None or det is None or len(des)<4 or len(det)<4:return [0.,0.,0.]
 bf=c.BFMatcher(norm); m=[u for pair in bf.knnMatch(des,det,k=2) if len(pair)==2 for u,v in [pair] if u.distance<.75*v.distance]
 rev={u.queryIdx:u.trainIdx for pair in bf.knnMatch(det,des,k=2) if len(pair)==2 for u,v in [pair] if u.distance<.75*v.distance};m=[u for u in m if rev.get(u.trainIdx)==u.queryIdx]
 if len(m)<4:return [0.,0.,0.]
 a=np.float32([kp[u.queryIdx].pt for u in m]);b=np.float32([kq[u.trainIdx].pt for u in m]); H,mask=c.findHomography(a,b,c.RANSAC,4,maxIters=500,confidence=.99)
 if H is None or mask is None:return [0.,0.,0.]
 keep=mask.ravel()>0; count=int(keep.sum()); cov=min(c.contourArea(c.convexHull(a[keep])),c.contourArea(c.convexHull(b[keep])))/(256**2) if count>=3 else 0
 return [float(count),count/len(m),float(cov)]
def pair(x,y):
 p=1-np.mean(x[0]!=y[0]);d=1-np.mean(x[1]!=y[1]);h=float(np.sqrt(x[2]*y[2]).sum());o=geo(x[3],y[3],c.NORM_HAMMING);s=geo(x[4],y[4],c.NORM_L2)
 return [p,d,h,*o,*s]
def build(names):
 a={n:load(n) for n in names}; gal={n:feature(a[n]) for n in names[:5]}; rows=[]
 for n in names:
  for k in trans:
   q=feature(distort(a[n],k));rows.append({'query':n,'transform':k,'truth':n if n in gal else None,'pairs':[{'id':g,'features':pair(q,f)} for g,f in gal.items()]})
 return rows
start=time.perf_counter(); rows=[build(f) for f in folds];
x=[];y=[]
for r in rows[0]:
 for p in r['pairs']:x.append(p['features']);y.append(int(p['id']==r['truth']))
model=make_pipeline(StandardScaler(),LogisticRegression(C=1,max_iter=1000,random_state=226230)).fit(x,y)
def scores(p):
 f=p['features'];return [f[0],f[1],f[2],f[3],f[6],float(model.predict_proba([f])[0,1])]
for fold in rows:
 for r in fold:
  for p in r['pairs']:p['scores']=dict(zip(methods,scores(p)))
def order(r,m):return sorted(r['pairs'],key=lambda p:(-p['scores'][m],p['id']))
threshold={m:max([order(r,m)[0]['scores'][m] for r in rows[1] if order(r,m)[0]['id']!=r['truth']],default=-1.) for m in methods}
def report(fold,m):
 out={'positive':0,'excluded':0,'top1':0,'top3':0,'accepted_correct':0,'accepted_wrong':0,'abstain':0,'slices':{}}
 for r in fold:
  o=order(r,m);correct=o[0]['id']==r['truth'];accept=o[0]['scores'][m]>threshold[m];pos=r['truth'] is not None
  outcome='accepted_correct' if accept and correct else 'accepted_wrong' if accept else 'abstain';out[outcome]+=1;out['positive' if pos else 'excluded']+=1;out['top1']+=int(correct);out['top3']+=int(pos and r['truth'] in [p['id'] for p in o[:3]])
  s=out['slices'].setdefault(r['transform'],{'accepted_correct':0,'accepted_wrong':0,'abstain':0});s[outcome]+=1
 return out
# Additional deliberately separate true viewpoint case (not training/calibration)
a=feature(load('motorcycle_left.png'));b=feature(load('motorcycle_right.png'));st=pair(a,b);st_scores=dict(zip(methods,scores({'features':st})))
result={'seed':226230,'versions':{'python':sys.version,'opencv':c.__version__,'numpy':np.__version__,'sklearn':sklearn.__version__,'skimage':skimage.__version__,'pillow':PIL.__version__},'manifest':manifest,'folds':folds,'threshold_strictly_greater':threshold,'calibration':{m:report(rows[1],m) for m in methods},'test':{m:report(rows[2],m) for m in methods},'stereo_distinct_captures':{'features':st,'scores':st_scores,'accepted_as_copy':{m:bool(st_scores[m]>threshold[m]) for m in methods}},'model':{'coef':model[1].coef_.tolist(),'intercept':model[1].intercept_.tolist(),'mean':model[0].mean_.tolist(),'scale':model[0].scale_.tolist()},'rows':rows,'seconds':time.perf_counter()-start}
Path(sys.argv[1]).write_text(json.dumps(result,indent=2)); print(json.dumps({k:result[k] for k in ['threshold_strictly_greater','calibration','test','stereo_distinct_captures','seconds']},indent=2))
