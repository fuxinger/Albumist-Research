import cv2 as c, numpy as np, skimage, pathlib, hashlib, json, time, itertools, platform, sys
from skimage import data
P=pathlib.Path(data.__file__).parent
names=['motorcycle_left.png','motorcycle_right.png','brick.png','grass.png','gravel.png','rocket.jpg']
# moon excluded: item rights not confirmed. No replacement after registration.
c.setNumThreads(1); c.ocl.setUseOpenCL(False)
D=data.stereo_motorcycle()[2]
I=[c.imread(str(P/n),c.IMREAD_GRAYSCALE) for n in names]; assert all(x is not None for x in I)
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
manifest=[dict(path=n,sha256=sha(P/n),bytes=(P/n).stat().st_size,shape=list(im.shape)) for n,im in zip(names,I)]
def extract(im,kind,cap):
 h,w=im.shape; sw=min(w,cap); sh=round(h*sw/w); z=c.resize(im,(sw,sh),interpolation=c.INTER_AREA) if sw!=w else im
 det={'SIFT':lambda:c.SIFT_create(nfeatures=1000),'ORB':lambda:c.ORB_create(nfeatures=1000),'AKAZE':c.AKAZE_create}[kind]()
 t=time.perf_counter(); k,d=det.detectAndCompute(z,None); ms=(time.perf_counter()-t)*1000
 order=sorted(range(len(k)),key=lambda i:(-k[i].response,k[i].pt[1],k[i].pt[0],i))[:1000]
 return np.array([((k[i].pt[0]+.5)*w/sw-.5,(k[i].pt[1]+.5)*h/sh-.5) for i in order],dtype=np.float64).reshape(-1,2),d[order],ms

def matches(a,b,kind):
 bf=c.BFMatcher(c.NORM_L2 if kind=='SIFT' else c.NORM_HAMMING); f=bf.knnMatch(a,b,k=2); r=bf.match(b,a); rev={m.queryIdx:m.trainIdx for m in r}
 out={key:[] for key in ['MNN','ratio','both']}
 for row in f:
  if len(row)<2: continue
  m,n=row; mutual=rev.get(m.trainIdx)==m.queryIdx; ratio=m.distance<.75*n.distance
  for key,ok in zip(out,[mutual,ratio,mutual and ratio]):
   if ok: out[key].append((m.queryIdx,m.trainIdx))
 return {k:np.asarray(v,dtype=int).reshape(-1,2) for k,v in out.items()}

def gt(a,b):
 err=np.full(len(a),np.nan)
 for i,((x,y),(u,v)) in enumerate(zip(a,b)):
  ix,iy=int(round(x)),int(round(y)); h,w=D.shape
  if not (1<=ix<w-1 and 1<=iy<h-1):continue
  p=D[iy-1:iy+2,ix-1:ix+2]
  if not np.isfinite(p).all() or np.ptp(p)>2:continue
  target=x-float(D[iy,ix]);
  if 0<=target<w:err[i]=np.hypot(target-u,y-v)
 return err

def geom(a,b,shapeA,shapeB,typ):
 e=np.full(len(a),np.inf); M=None
 if len(a)>=(4 if typ=='H' else 8):
  c.setRNGSeed(2201)
  try:
   if typ=='H':M,_=c.findHomography(a,b,c.USAC_MAGSAC,3,maxIters=5000,confidence=.999)
   else:M,_=c.findFundamentalMat(a,b,c.USAC_MAGSAC,3,.999,5000)
   if M is not None and M.shape==(3,3) and np.isfinite(M).all():
    if typ=='H':
     u=c.perspectiveTransform(a[:,None,:],M)[:,0];v=c.perspectiveTransform(b[:,None,:],np.linalg.inv(M))[:,0]; e=np.maximum(np.linalg.norm(u-b,axis=1),np.linalg.norm(v-a,axis=1))
    else:
     aa=np.c_[a,np.ones(len(a))];bb=np.c_[b,np.ones(len(b))];la=bb@M;lb=aa@M.T;num=np.abs(np.sum(bb*lb,axis=1));e=np.maximum(num/np.maximum(1e-15,np.linalg.norm(la[:,:2],axis=1)),num/np.maximum(1e-15,np.linalg.norm(lb[:,:2],axis=1)))
  except (c.error,np.linalg.LinAlgError):M=None
 mask=np.isfinite(e)&(e<=3)
 def cells(x,sh):return len(set(map(tuple,np.clip((x[mask]/[sh[1],sh[0]]*4).astype(int),0,3))))
 n=int(mask.sum()); ca,cb=cells(a,shapeA),cells(b,shapeB);accepted=n>=12 and min(ca,cb)>=4 and n>=.25*len(a)
 return e,mask,dict(n=n,cells=[ca,cb],accept=bool(accepted))

def count(err,mask):
 z=err[mask];return [int(np.isfinite(z).sum()),*[int((z<=t).sum()) for t in [1,3,5]]]

def run():
 rows=[]; raw=[]; timings=[]
 for cap,kind in itertools.product([10000,320],['SIFT','ORB','AKAZE']):
  feats=[extract(im,kind,cap) for im in I];timings.append([cap,kind,[len(f[0]) for f in feats],[round(f[2],2) for f in feats]])
  for i,j in itertools.combinations(range(len(I)),2):
   p,q=feats[i],feats[j]
   for rule,idx in matches(p[1],q[1],kind).items():
    a,b=p[0][idx[:,0]],q[0][idx[:,1]]; pos=(i,j)==(0,1);err=gt(a,b) if pos else np.full(len(a),np.nan)
    row=dict(cap=cap,kind=kind,pair=[i,j],rule=rule,m=len(a),gt=count(err,np.ones(len(a),bool)) if pos else None)
    ge=[]
    for typ in ['H','F']:
     e,mask,s=geom(a,b,I[i].shape,I[j].shape,typ);s['gt']=count(err,mask) if pos else None;row[typ]=s;ge.append(e)
    rows.append(row)
    for (x,y),(u,v),g,h,f in zip(a,b,err,*ge): raw.append([cap,kind,i,j,rule,float(x),float(y),float(u),float(v),*[float(t) if np.isfinite(t) else None for t in [g,h,f]]])
 return rows,raw,timings
if __name__=='__main__':
 t=time.perf_counter(); rows,raw,timings=run(); rows2,raw2,_=run();assert rows==rows2 and raw==raw2
 # independent row arithmetic for GT and residual inlier counts (not independent estimator)
 buckets={}
 for r in raw:buckets.setdefault(tuple(r[:5]),[]).append(r[5:])
 for r in rows:
  key=(r['cap'],r['kind'],*r['pair'],r['rule']);z=buckets.get(key,[]);assert len(z)==r['m']
  for typ,ix in [('H',5),('F',6)]:
   zz=[x for x in z if x[ix] is not None and x[ix]<=3];assert len(zz)==r[typ]['n']
   if r['gt'] is not None:
    for aa,expected in [(z,r['gt']),(zz,r[typ]['gt'])]:
     g=[x[4] for x in aa if x[4] is not None];assert [len(g),*[sum(v<=t for v in g) for t in [1,3,5]]]==expected
 rawtext=json.dumps(raw,separators=(',',':'),allow_nan=False);pathlib.Path('raw.json').write_text(rawtext)
 out=dict(versions=[c.__version__,skimage.__version__,np.__version__,platform.platform(),sys.version.split()[0]],manifest=manifest,disparity_sha256=sha(P/'motorcycle_disp.npz'),disparity_bytes=(P/'motorcycle_disp.npz').stat().st_size,disparity_finite=int(np.isfinite(D).sum()),disparity_median=float(np.median(D[np.isfinite(D)])),rows=rows,raw_count=len(raw),raw_sha256=hashlib.sha256(rawtext.encode()).hexdigest(),timings=timings,repeat=True,arithmetic=True,elapsed=round(time.perf_counter()-t,2))
 pathlib.Path('results.json').write_text(json.dumps(out,separators=(',',':')))
 print(json.dumps({k:v for k,v in out.items() if k!='rows'},separators=(',',':')))
 for r in rows:
  if r['gt'] is None:continue
  other=[x for x in rows if x['cap']==r['cap'] and x['kind']==r['kind'] and x['rule']==r['rule'] and x['gt'] is None];print(r['cap'],r['kind'],r['rule'],r['m'],r['gt'],r['H'],r['F'],'neg',sum(x['H']['accept'] for x in other),sum(x['F']['accept'] for x in other))
