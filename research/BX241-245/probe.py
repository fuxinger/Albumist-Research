import cv2 as cv, numpy as np, skimage, json, sys, hashlib
from pathlib import Path
from skimage.metrics import structural_similarity as ssim
from collections import Counter
cv.setNumThreads(1)
NAMES='astronaut.png brick.png coffee.png moon.png rocket.jpg grass.png chelsea.png camera.png hubble_deep_field.jpg horse.png gravel.png ihc.png'.split()
KINDS=('blur','noise','resolution','mixed')
SIZES=(256,96,32)
METHODS=('lap','ten','smooth_ten')

def patch_bounds(side,shift=0):
    # normalized from 256x256 source: 80x128 rectangles, deliberately not detected objects
    x=24 if side==0 else 152
    return (x+shift,64,x+shift+80,192)

def region(a,box):
    f=a.shape[0]/256
    x,y,X,Y=[round(v*f) for v in box]
    return a[y:Y,x:X]

def degrade(a,side,kind,severity,rng):
    sigma=(1.5,4.)[severity]; noise=(10.,25.)[severity]
    if kind=='blur': b=cv.GaussianBlur(a,(0,0),sigma)
    elif kind=='noise': b=np.clip(a.astype(float)+rng.normal(0,noise,a.shape),0,255).astype(np.uint8)
    elif kind=='resolution':
        d=(128,48)[severity]; b=cv.resize(cv.resize(a,(d,d),interpolation=cv.INTER_AREA),(256,256),interpolation=cv.INTER_LINEAR)
    else:
        b=np.clip(cv.GaussianBlur(a,(0,0),sigma).astype(float)+rng.normal(0,noise,a.shape),0,255).astype(np.uint8)
    mask=np.zeros((256,256),np.float32); x,y,X,Y=patch_bounds(side); mask[y:Y,x:X]=1
    mask=cv.GaussianBlur(mask,(0,0),2)[...,None]
    return np.round(a*(1-mask)+b*mask).astype(np.uint8)

def features(a):
    g=cv.cvtColor(a,cv.COLOR_BGR2GRAY).astype(np.float32)
    if g.size==0: raise ValueError('empty region')
    def ten(x): return float(np.mean(cv.Sobel(x,cv.CV_32F,1,0)**2+cv.Sobel(x,cv.CV_32F,0,1)**2))
    return {'lap':float(cv.Laplacian(g,cv.CV_32F).var()),'ten':ten(g),'smooth_ten':ten(cv.GaussianBlur(g,(0,0),1))}

def ref(a,b):
    return float(ssim(a,b,channel_axis=2,data_range=255,win_size=7))

def decision(x,y):
    return 0 if abs(x-y)<=1e-9*max(1,abs(x),abs(y)) else 1 if x>y else -1

def run():
    manifest=[]; rows=[]; root=Path(skimage.__file__).parent/'data'; rng=np.random.default_rng(241245)
    for n in NAMES:
        p=root/n; data=p.read_bytes(); a=cv.resize(cv.imdecode(np.frombuffer(data,np.uint8),1),(256,256),interpolation=cv.INTER_AREA)
        manifest.append({'name':n,'sha256':hashlib.sha256(data).hexdigest()})
        for kind in KINDS:
          for severity in range(2):
            variants=[degrade(a,k,kind,severity,rng) for k in (0,1)]
            for size in SIZES:
              original=cv.resize(a,(size,size),interpolation=cv.INTER_AREA); imgs=[cv.resize(v,(size,size),interpolation=cv.INTER_AREA) for v in variants]
              gs=[features(v) for v in imgs]; gr=[ref(original,v) for v in imgs]
              for side in (0,1):
                exact=patch_bounds(side); rr=[ref(region(original,exact),region(v,exact)) for v in imgs]
                truth=0 if abs(rr[0]-rr[1])<.005 else decision(*rr)
                scores={'global_'+m:[v[m] for v in gs] for m in METHODS}; scores['global_ssim']=gr
                for tag,box in [('exact',exact),('shift',patch_bounds(side,64 if side==0 else -64)),('wrong',patch_bounds(1-side))]:
                    ff=[features(region(v,box)) for v in imgs]
                    scores.update({tag+'_'+m:[v[m] for v in ff] for m in METHODS})
                rows.append(dict(source=n,kind=kind,severity=severity,size=size,role=side,reference=rr,truth=truth,scores=scores,decisions={k:decision(*v) for k,v in scores.items()}))
    def summarize(rs):
        out={}
        for m in rows[0]['scores']:
            c=Counter('unresolved_reference' if r['truth']==0 else 'tie' if r['decisions'][m]==0 else 'correct' if r['decisions'][m]==r['truth'] else 'wrong' for r in rs)
            out[m]={k:c[k] for k in ('correct','wrong','tie','unresolved_reference')}
        return out
    summary={'all':summarize(rows),'by_kind':{k:summarize([r for r in rows if r['kind']==k]) for k in KINDS},'by_size':{str(s):summarize([r for r in rows if r['size']==s]) for s in SIZES}}
    both=sum(rows[i]['truth']*rows[i+1]['truth']==-1 for i in range(0,len(rows),2))
    out=dict(manifest=manifest,rows=rows,summary=summary,opposite_role_oracle_pairs=both,versions={'opencv':cv.__version__,'numpy':np.__version__,'skimage':skimage.__version__})
    Path(sys.argv[1]).write_text(json.dumps(out,indent=2));print(json.dumps({'all':summary['all'],'by_size':summary['by_size'],'opposite_role_oracle_pairs':both,'rows':len(rows)},indent=2))
if __name__=='__main__':run()
