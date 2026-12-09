import json,hashlib,sys
from pathlib import Path
from collections import Counter
import cv2 as cv,numpy as np,skimage,sklearn
from probe import patch_bounds,region,features,ref,decision
NAMES='coins.png clock_motion.png page.png motorcycle_left.png text.png color.png cell.png sk:china.jpg'.split()
SIZES=(256,96,32)
def degrade(a,side,kind,severity,rng):
    if kind=='grain':
        z=cv.GaussianBlur(rng.normal(0,1,a.shape).astype(np.float32),(0,0),.9)
        z*= (12,28)[severity]/max(1e-6,z.std()); b=np.clip(a.astype(float)+z,0,255)
    else:
        n=(9,23)[severity]; k=np.zeros((n,n),np.float32);np.fill_diagonal(k,1/n);b=cv.filter2D(a,-1,k)
    mask=np.zeros((256,256),np.float32); x,y,X,Y=patch_bounds(side); mask[y:Y,x:X]=1
    mask=cv.GaussianBlur(mask,(0,0),2)[...,None]
    return np.round(a*(1-mask)+b*mask).astype(np.uint8)
def scores(a):
    g=cv.cvtColor(a,cv.COLOR_BGR2GRAY).astype(np.float32); residual=g-cv.GaussianBlur(g,(0,0),.8)
    noise=float(np.median(np.abs(residual-np.median(residual))))
    sharp=features(a)['smooth_ten']
    return sharp,sharp/(1+noise**2)
def main():
    roots=[Path(skimage.__file__).parent/'data',Path(sklearn.__file__).parent/'datasets/images']; rng=np.random.default_rng(244245); rows=[]; manifest=[]
    for n in NAMES:
      p=roots[int(n.startswith('sk:'))]/n.removeprefix('sk:'); data=p.read_bytes(); a=cv.resize(cv.imdecode(np.frombuffer(data,np.uint8),1),(256,256),interpolation=cv.INTER_AREA)
      manifest.append({'name':n,'sha256':hashlib.sha256(data).hexdigest()})
      for kind in ('grain','motion'):
       for severity in range(2):
        vs=[degrade(a,s,kind,severity,rng) for s in (0,1)]
        for size in SIZES:
         orig=cv.resize(a,(size,size),interpolation=cv.INTER_AREA); imgs=[cv.resize(v,(size,size),interpolation=cv.INTER_AREA) for v in vs]
         for side in (0,1):
          box=patch_bounds(side); r=[ref(region(orig,box),region(v,box)) for v in imgs]; truth=0 if abs(r[0]-r[1])<.005 else decision(*r)
          for shift in (0,16,48):
            center=shift if side==0 else -shift
            f=[]
            for offset in (-16,0,16):
              box=patch_bounds(side,center+offset); ss=[scores(region(v,box)) for v in imgs];f.append([[a[k] for a in ss] for k in (0,1)])
            d=[[decision(*pair) for pair in m] for m in f]; flat=[v for a in d for v in a]; consensus=flat[0] if len(set(flat))==1 else 0
            rows.append(dict(source=n,kind=kind,severity=severity,size=size,role=side,shift=shift,reference=r,truth=truth,scores=f,decisions=dict(gradient=d[1][0],noise_ratio=d[1][1],consensus=consensus)))
    def stat(rs):
        out={}
        for m in ('gradient','noise_ratio','consensus'):
            c=Counter('unresolved_reference' if r['truth']==0 else 'abstain' if r['decisions'][m]==0 else 'correct' if r['decisions'][m]==r['truth'] else 'wrong' for r in rs)
            out[m]={k:c[k] for k in ('correct','wrong','abstain','unresolved_reference')}
        return out
    summary={'all':stat(rows),'by_shift':{str(s):stat([r for r in rows if r['shift']==s]) for s in (0,16,48)},'by_kind':{k:stat([r for r in rows if r['kind']==k]) for k in ('grain','motion')}}
    Path(sys.argv[1]).write_text(json.dumps(dict(manifest=manifest,rows=rows,summary=summary),indent=2));print(json.dumps(summary,indent=2))
if __name__=='__main__':main()
