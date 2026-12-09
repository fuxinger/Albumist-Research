import cv2 as c, numpy as np, json, hashlib, pathlib, skimage, sklearn, importlib.metadata as md
P=pathlib.Path(__file__).parent
c.setNumThreads(1);c.setRNGSeed(1701)
S=pathlib.Path(skimage.__file__).parent/'data';K=pathlib.Path(sklearn.__file__).parent/'datasets/images'
files=[('brick',S/'brick.png','dev','CC0'),('coffee',S/'coffee.png','dev','CC0 Rachel Michetti'),('rocket',S/'rocket.jpg','dev','public domain per skimage docs, SpaceX'),('china',K/'china.jpg','dev','CC BY 2.0 per sklearn README, danielbuechele'),('coins',S/'coins.png','dev','no known restrictions per skimage docs, Brooklyn Museum'),('grass',S/'grass.png','challenge','CC0'),('gravel',S/'gravel.png','challenge','CC0'),('chelsea',S/'chelsea.png','challenge','CC0 Stefan van der Walt'),('flower',K/'flower.jpg','challenge','CC BY 2.0 per sklearn README; attribution inconsistent, see README'),('text',S/'text.png','challenge','public domain per skimage docs')]
images={};meta=[]
for name,p,split,rights in files:
 b=p.read_bytes();im=c.imdecode(np.frombuffer(b,np.uint8),c.IMREAD_GRAYSCALE);assert im is not None;images[name]=im;meta.append(dict(id=name,source=p.name,package='skimage' if p.parent==S else 'sklearn',sha256=hashlib.sha256(b).hexdigest(),bytes=len(b),shape=list(im.shape),split=split,rights=rights))
# Transform returns query pixels and homogeneous query-to-source mapping.
def queries(im):
 h,w=im.shape;I=np.eye(3);yield 'identity',im,I;yield 'exposure',np.clip(im.astype(float)*1.35+12,0,255).astype('uint8'),I
 yield 'mirror',c.flip(im,1),np.array([[-1,0,w-1],[0,1,0],[0,0,1.]])
 yield 'rot90',c.rotate(im,c.ROTATE_90_CLOCKWISE),np.array([[0,1,0],[-1,0,h-1],[0,0,1.]])
 for name,s,ox,oy in [('crop76',.76,.5,.5),('off62',.62,.21,.77),('off46',.46,.83,.18),('off46jpeg',.46,.83,.18)]:
  ww,hh=round(w*s),round(h*s);x,y=round((w-ww)*ox),round((h-hh)*oy);q=im[y:y+hh,x:x+ww];H=np.array([[1.,0,x],[0,1.,y],[0,0,1.]])
  if name=='off46jpeg':
   nw,nh=max(32,round(ww*.55)),max(32,round(hh*.55));q=c.resize(q,(nw,nh),interpolation=c.INTER_AREA);ok,b=c.imencode('.jpg',q,[c.IMWRITE_JPEG_QUALITY,35]);assert ok;q=c.imdecode(b,c.IMREAD_GRAYSCALE);sx,sy=ww/nw,hh/nh;H=H@np.array([[sx,0,(sx-1)/2],[0,sy,(sy-1)/2],[0,0,1.]])
  yield name,q,H
 src=np.float32([[0,0],[w-1,0],[w-1,h-1],[0,h-1]]);dst=np.float32([[.09*w,.06*h],[.93*w,.02*h],[.83*w,.93*h],[.04*w,.84*h]]);H=c.getPerspectiveTransform(src,dst);yield 'perspective',c.warpPerspective(im,H,(w,h)),np.linalg.inv(H)
def phash(im):
 a=c.dct(c.resize(im,(32,32),interpolation=c.INTER_AREA).astype(np.float32))[:8,:8].ravel()[1:];return a>np.median(a)
def orbit(im):return [phash(np.rot90(x,k).copy()) for x in [im,np.fliplr(im)] for k in range(4)]
det={'sift':c.SIFT_create(nfeatures=600),'orb':c.ORB_create(nfeatures=800)}
def extract(im,m):
 k,d=det[m].detectAndCompute(im,None);return np.array([x.pt for x in k],dtype=np.float32).reshape(-1,2),d
gallery={n:{'dct':orbit(im),**{m:extract(im,m) for m in det}} for n,im in images.items()}
def match(query,ref,m,truth):
 p,d=query;rp,rd=ref
 if d is None or rd is None or len(rd)<2:return dict(score=0,ratio_matches=0,inliers=0,inlier_fraction=0.,truth_median_error=None)
 kn=c.BFMatcher(c.NORM_L2 if m=='sift' else c.NORM_HAMMING).knnMatch(d,rd,k=2);by={}
 for pair in kn:
  if len(pair)!=2:continue
  a,b=pair
  if a.distance<.75*b.distance and (a.trainIdx not in by or a.distance<by[a.trainIdx].distance):by[a.trainIdx]=a
 good=list(by.values());n=len(good);k=0;err=None
 if n>=4:
  a=np.float32([p[x.queryIdx] for x in good]);b=np.float32([rp[x.trainIdx] for x in good]);c.setRNGSeed(1701);H,mask=c.findHomography(a,b,c.RANSAC,4,maxIters=1500,confidence=.995)
  if H is not None and mask is not None and np.isfinite(H).all():
   mask=mask.ravel().astype(bool);k=int(mask.sum())
   if truth is not None and k>=4:
    projected=c.perspectiveTransform(a[mask].reshape(-1,1,2),truth).reshape(-1,2);err=float(np.median(np.linalg.norm(projected-b[mask],axis=1)))
 return dict(score=k if n and k/n>=.5 else 0,ratio_matches=n,inliers=k,inlier_fraction=k/n if n else 0.,truth_median_error=err)
rows=[]
for item in meta:
 n=item['id'];g=[x['id'] for x in meta if item['split']=='challenge' or x['split']=='dev']
 for kind,q,T in queries(images[n]):
  qh=phash(q);qdata={m:[extract(q,m),extract(c.flip(q,1),m)] for m in det};flip=np.array([[-1.,0,q.shape[1]-1],[0,1,0],[0,0,1.]])
  for r in g:
   rec={'id':n,'kind':kind,'ref':r,'split':item['split'],'dct':float(min(np.mean(qh!=z) for z in gallery[r]['dct']))}
   for m in det:
    z=[match(qdata[m][i],gallery[r][m],m,(T if i==0 else T@flip) if r==n else None) for i in range(2)];win=max(range(2),key=lambda i:(z[i]['score'],z[i]['inliers'],-i));rec[m]={**z[win],'mirror':bool(win)}
   rows.append(rec)
 print(n,'done',flush=True)
thresholds={'dct':[.10,.15,.20,.25,.30,.35,.40],'sift':[30,20,16,12,10,8,6,4],'orb':[30,20,16,12,10,8,6,4]}
def stats(m,t,split,kind=None):
 rr=[r for r in rows if r['split']==split and (kind is None or r['kind']==kind)];q={}
 for r in rr:q.setdefault((r['id'],r['kind']),[]).append(r)
 def value(r):return r[m] if m=='dct' else -r[m]['score']
 def accept(r):return value(r)<= (t if m=='dct' else -t)
 z=dict(queries=len(q),pos=0,fp=0,neg=0,top1=0,geom_over4=0,geom_measured=0)
 for g in q.values():
  p=next(r for r in g if r['id']==r['ref']);n=[r for r in g if r is not p];z['pos']+=accept(p);z['fp']+=sum(map(accept,n));z['neg']+=len(n);z['top1']+=all(value(p)<value(r) for r in n)
  if m!='dct' and accept(p) and p[m]['truth_median_error'] is not None:z['geom_measured']+=1;z['geom_over4']+=p[m]['truth_median_error']>4
 return z
fit={};summary={}
for m,tt in thresholds.items():
 fit[m]=[{'threshold':t,**stats(m,t,'dev')} for t in tt];ok=[x for x in fit[m] if x['fp']*100<=x['neg']];t=max(ok,key=lambda x:x['pos'])['threshold'] if ok else (-1 if m=='dct' else 1000000);summary[m]={'threshold':t,'dev':stats(m,t,'dev'),'challenge':stats(m,t,'challenge'),'variants':{k:stats(m,t,'challenge',k) for k,_,_ in queries(images['brick'])}}
result={'meta':meta,'versions':{x:md.version(x) for x in ['opencv-python','numpy','scikit-image','scikit-learn']},'rows':rows,'fit':fit,'summary':summary};(P/'results.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(summary,indent=2))
