import json,sys,itertools,hashlib,time
from pathlib import Path
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import cv2 as cv,numpy as np
from probe import LABELS,ROLES,ocr,status
from iteration2 import fixture,occurrence
ANGLES=(-17,-7,0,7,17)
def rotate(a,angle):
    h,w=a.shape[:2];return cv.warpAffine(a,cv.getRotationMatrix2D((w/2,h/2),angle,1),(w,h),borderValue=255 if a.ndim==2 else (255,255,255))
def estimate(a):
    g=cv.cvtColor(a,cv.COLOR_RGB2GRAY);h,w=g.shape;g=cv.resize(g,(min(w,540),round(h*min(w,540)/w)),interpolation=cv.INTER_AREA)
    def score(angle):
        m=rotate(g,angle)<128;r=m.sum(axis=1,dtype=np.float64);return float((r*r).sum()/max(1.,r.sum()**2))
    return max(range(-20,21),key=lambda k:(score(k),-abs(k),-k))
def run(out):
    def one(j):
        lang,angle,style,seed=j;a,t=fixture(lang,'decoy','clean',seed);a=rotate(a,angle)
        if style=='small':a=cv.resize(a,(540,300),interpolation=cv.INTER_AREA)
        start=time.perf_counter();k=estimate(a);seconds=time.perf_counter()-start;b=rotate(a,k) if k else a
        words={m:ocr(im,lang,11) for m,im in [('raw',a),('deskew',b)]};pred={m:occurrence(w,lang) for m,w in words.items()}
        return dict(lang=lang,angle=angle,style=style,seed=seed,sha256=hashlib.sha256(a.tobytes()).hexdigest(),correction=k,seconds=seconds,truth=t,words=words,pred=pred,decisions={m:{r:status(t[r],p[r]) for r in ROLES} for m,p in pred.items()})
    jobs=[(l,a,s,260000+i) for i,(l,a) in enumerate(itertools.product(LABELS,ANGLES)) for s in ('clean','small')]
    with ThreadPoolExecutor(max_workers=4) as pool:rows=list(pool.map(one,jobs))
    summary={m:{str(a):dict(Counter(v for r in rows if a=='all' or r['angle']==a for v in r['decisions'][m].values())) for a in ('all',*ANGLES)} for m in ('raw','deskew')}
    result=dict(rows=rows,summary=summary,angle_mae=float(np.mean([abs(r['angle']+r['correction']) for r in rows])),max_angle_error=max(abs(r['angle']+r['correction']) for r in rows),mean_deskew_seconds=float(np.mean([r['seconds'] for r in rows])))
    Path(out).write_text(json.dumps(result,indent=2,ensure_ascii=False));print(json.dumps({k:v for k,v in result.items() if k!='rows'},indent=2))
if __name__=='__main__':run(sys.argv[1])
