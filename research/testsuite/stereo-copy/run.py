"""Real stereo hard-negative copy study. No network or source-image redistribution."""
import cv2 as c, numpy as np, json, hashlib, pathlib, skimage, sklearn, importlib.metadata as md, argparse
c.setNumThreads(1);c.setRNGSeed(1701)
p=argparse.ArgumentParser();p.add_argument('--prior',type=pathlib.Path,required=True);p.add_argument('--out',type=pathlib.Path,required=True);p.add_argument('--part',choices=['dev','challenge','stereo'],required=True);args=p.parse_args()
assert not args.out.exists();b=args.prior.read_bytes();assert hashlib.sha256(b).hexdigest()=='e7e09ffe2a5dc6fecabe525fc94ef53c6b0d5ad7c1829c89557379c90f096057';prior=json.loads(b)
S=pathlib.Path(skimage.__file__).parent/'data';K=pathlib.Path(sklearn.__file__).parent/'datasets/images';images={};meta=[]
for r in prior['meta']:
    f=(S if r['package']=='skimage' else K)/r['source'];b=f.read_bytes();assert hashlib.sha256(b).hexdigest()==r['sha256'];im=c.imdecode(np.frombuffer(b,np.uint8),c.IMREAD_GRAYSCALE);assert list(im.shape)==r['shape'];images[r['id']]=im;meta.append(r)
for n in ('left','right'):
    f=S/f'motorcycle_{n}.png';b=f.read_bytes();im=c.imdecode(np.frombuffer(b,np.uint8),c.IMREAD_GRAYSCALE);assert im.shape==(500,741);images[n]=im;meta.append(dict(id=n,source=f.name,package='skimage',sha256=hashlib.sha256(b).hexdigest(),bytes=len(b),shape=list(im.shape),split='stereo',rights='Middlebury 2014 via installed skimage; no redistribution or commercial clearance assumed'))
f=S/'motorcycle_disp.npz';disp_hash=hashlib.sha256(f.read_bytes()).hexdigest();_,_,disp=skimage.data.stereo_motorcycle();assert disp.shape==images['left'].shape
# Exact T2 image-domain transforms.
def queries(im):
    h,w=im.shape;I=np.eye(3);yield 'identity',im,I;yield 'exposure',np.clip(im.astype(float)*1.35+12,0,255).astype('uint8'),I
    yield 'mirror',c.flip(im,1),np.array([[-1,0,w-1],[0,1,0],[0,0,1.]])
    yield 'rot90',c.rotate(im,c.ROTATE_90_CLOCKWISE),np.array([[0,1,0],[-1,0,h-1],[0,0,1.]])
    for name,s,ox,oy in [('crop76',.76,.5,.5),('off62',.62,.21,.77),('off46',.46,.83,.18),('off46jpeg',.46,.83,.18)]:
        ww,hh=round(w*s),round(h*s);x,y=round((w-ww)*ox),round((h-hh)*oy);q=im[y:y+hh,x:x+ww];H=np.array([[1.,0,x],[0,1.,y],[0,0,1.]])
        if name=='off46jpeg':
            nw,nh=max(32,round(ww*.55)),max(32,round(hh*.55));q=c.resize(q,(nw,nh),interpolation=c.INTER_AREA);ok,b=c.imencode('.jpg',q,[c.IMWRITE_JPEG_QUALITY,35]);assert ok;q=c.imdecode(b,c.IMREAD_GRAYSCALE);sx,sy=ww/nw,hh/nh;H=H@np.array([[sx,0,(sx-1)/2],[0,sy,(sy-1)/2,],[0,0,1.]])
        yield name,q,H
    src=np.float32([[0,0],[w-1,0],[w-1,h-1],[0,h-1]]);dst=np.float32([[.09*w,.06*h],[.93*w,.02*h],[.83*w,.93*h],[.04*w,.84*h]]);H=c.getPerspectiveTransform(src,dst);yield 'perspective',c.warpPerspective(im,H,(w,h)),np.linalg.inv(H)
det={'sift':c.SIFT_create(nfeatures=600),'orb':c.ORB_create(nfeatures=800)}
def extract(im,m):
    k,d=det[m].detectAndCompute(im,None);return np.array([x.pt for x in k],dtype=np.float32).reshape(-1,2),d
gallery={n:{m:extract(im,m) for m in det} for n,im in images.items()}
def match(query,ref,m,truth):
    p,d=query;rp,rd=ref;H=None;points=None
    if d is None or rd is None or len(rd)<2:return dict(score=0,ratio_matches=0,inliers=0,inlier_fraction=0.,truth_median_error=None),H,points
    kn=c.BFMatcher(c.NORM_L2 if m=='sift' else c.NORM_HAMMING).knnMatch(d,rd,k=2);by={}
    for pair in kn:
        if len(pair)!=2:continue
        a,b=pair
        if a.distance<.75*b.distance and (a.trainIdx not in by or a.distance<by[a.trainIdx].distance):by[a.trainIdx]=a
    good=list(by.values());n=len(good);k=0;err=None
    if n>=4:
        a=np.float32([p[x.queryIdx] for x in good]);b=np.float32([rp[x.trainIdx] for x in good]);c.setRNGSeed(1701);H,mask=c.findHomography(a,b,c.RANSAC,4,maxIters=1500,confidence=.995)
        if H is not None and mask is not None and np.isfinite(H).all():
            mask=mask.ravel().astype(bool);k=int(mask.sum());points=(a[mask],b[mask])
            if truth is not None and k>=4:err=float(np.median(np.linalg.norm(c.perspectiveTransform(a[mask].reshape(-1,1,2),truth).reshape(-1,2)-b[mask],axis=1)))
        else:H=None
    return dict(score=k if n and k/n>=.5 else 0,ratio_matches=n,inliers=k,inlier_fraction=k/n if n else 0.,truth_median_error=err),H,points
# Dense verification: fixed patches, no stereo-derived parameters.
def dense(q,ref,H):
    if H is None:return dict(eligible=0,agree=0)
    h,w=q.shape;rw=c.warpPerspective(ref,H,(w,h),flags=c.INTER_LINEAR|c.WARP_INVERSE_MAP);valid=c.warpPerspective(np.full(ref.shape,255,np.uint8),H,(w,h),flags=c.INTER_LINEAR|c.WARP_INVERSE_MAP)==255
    h=h//16*16;w=w//16*16
    def patch(a):return a[:h,:w].reshape(h//16,16,w//16,16).transpose(0,2,1,3).reshape(-1,256)
    a=patch(q).astype(float);b=patch(rw).astype(float);v=patch(valid).mean(axis=1)>=.95;sa=a.std(axis=1);sb=b.std(axis=1);ok=v&(sa>=8)&(sb>=8);a=a[ok];b=b[ok];sa=sa[ok];sb=sb[ok]
    ncc=((a-a.mean(axis=1,keepdims=True))*(b-b.mean(axis=1,keepdims=True))).mean(axis=1)/(sa*sb) if len(a) else np.array([])
    return dict(eligible=int(ok.sum()),agree=int((ncc>=.8).sum()))
def measured(points,flipped,w):
    if points is None:return []
    a,b=points;a=a.copy()
    if flipped:a[:,0]=w-1-a[:,0]
    x=np.rint(a[:,0]).astype(int).clip(0,disp.shape[1]-1);y=np.rint(a[:,1]).astype(int).clip(0,disp.shape[0]-1);d=disp[y,x];ok=np.isfinite(d);a=a[ok];b=b[ok];d=d[ok];pred=np.column_stack((a[:,0]-d,a[:,1]));return [float(x) for x in np.linalg.norm(pred-b,axis=1)]
rows=[];old={(r['id'],r['kind'],r['ref']):r for r in prior['rows']};original_checks=0
for item in meta:
    if item['split']!=args.part:continue
    n=item['id'];split=item['split'];g=[x['id'] for x in meta if split=='stereo' or (x['split']!='stereo' and (split=='challenge' or x['split']=='dev'))]
    for kind,q,T in queries(images[n]):
        qs=[q,c.flip(q,1)];qdata={m:[extract(v,m) for v in qs] for m in det};flip=np.array([[-1.,0,q.shape[1]-1],[0,1,0],[0,0,1.]])
        for r in g:
            rec=dict(id=n,kind=kind,ref=r,split=split)
            for m in det:
                z=[match(qdata[m][i],gallery[r][m],m,(T if i==0 else T@flip) if r==n else None) for i in range(2)];win=max(range(2),key=lambda i:(z[i][0]['score'],z[i][0]['inliers'],-i));v,H,points=z[win];base={**v,'mirror':bool(win)}
                if (n,kind,r) in old:assert base==old[n,kind,r][m],(n,kind,r,m,base,old[n,kind,r][m]);original_checks+=1
                rec[m]={**base,**(dense(qs[win],images[r],H) if v['score']>={'sift':6,'orb':8}[m] else dict(eligible=0,agree=0)),'measured_errors':measured(points,bool(win),q.shape[1]) if (n,kind,r)==('left','identity','right') else []}
            rows.append(rec)
    print(n,'done',flush=True)
assert original_checks=={'dev':450,'challenge':900,'stereo':0}[args.part] and len(rows)=={'dev':225,'challenge':450,'stereo':216}[args.part]
args.out.write_text(json.dumps(dict(part=args.part,meta=meta,disparity_sha256=disp_hash,versions={x:md.version(x) for x in prior['versions']},original_score_contracts=original_checks,rows=rows),indent=2)+'\n');print('PART PASS',args.part,len(rows),original_checks,flush=True)
