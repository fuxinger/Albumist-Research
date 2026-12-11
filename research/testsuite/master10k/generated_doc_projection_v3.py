"""New T06 candidate after line-component failure. Generated development controls only.
Compare projection-band features with earlier arms on new seed. No holdout tuning."""
import collections,hashlib,json,math,time
import numpy as np
import cv2
from PIL import Image
import generated_doc_event_v2 as prior
from specialist_candidates import image_stats,doc
from evaluate_native import binary
SEED=20261213
prior.rng.seed(SEED);cv2.setNumThreads(2)
def bands(gray):
    h,w=gray.shape
    m=cv2.adaptiveThreshold(gray,255,cv2.ADAPTIVE_THRESH_GAUSSIAN_C,cv2.THRESH_BINARY_INV,31,9)>0
    m=m[int(.05*h):int(.95*h),int(.08*w):int(.92*w)]
    hh,ww=m.shape
    f=m.mean(axis=1)
    # Row projection band needs substantial horizontal support and interline contrast.
    threshold=max(.085,float(np.percentile(f,30))+.055)
    active=f>=threshold
    q=np.flatnonzero(np.diff(np.r_[False,active,False])).reshape(-1,2)
    thin=[(int(a),int(b)) for a,b in q if 1<=b-a<=max(3,int(.055*hh))]
    if len(thin)<3:return (0,0.,0.,0.)
    centers=np.array([(a+b)/2 for a,b in thin])
    gaps=np.diff(centers);med=float(np.median(gaps))
    regular=float(np.mean((gaps>=.4*med)&(gaps<=2.1*med))) if med>0 else 0.
    extent=float((centers[-1]-centers[0])/hh)
    strength=float(np.median([f[a:b].mean() for a,b in thin]))
    return len(thin),extent,regular,strength
def features(im):
    a=np.asarray(im.convert("RGB").resize((384,288),Image.Resampling.BILINEAR))
    g=cv2.cvtColor(a,cv2.COLOR_RGB2GRAY)
    chroma=np.max(a,axis=2).astype(np.int16)-np.min(a,axis=2).astype(np.int16)
    light=float(((g>118)&(chroma<48)).mean())
    candidates=[]
    for src in (g,g.T.copy()):
        h,w=src.shape
        for angle in (-12,0,12):
            if angle:
                mat=cv2.getRotationMatrix2D((w/2,h/2),angle,1)
                z=cv2.warpAffine(src,mat,(w,h),borderMode=cv2.BORDER_REPLICATE)
            else:z=src
            candidates.append(bands(z))
    return candidates,light
def pred(f,arm):
    candidates,light=f
    base=any(n>=6 and extent>=.27 and regular>=.60 and strength>=.12 for n,extent,regular,strength in candidates)
    if arm=="projection":return int(base)
    return int(base and light>=.15)
def main():
    raw=[]
    for i in range(48):
        for kind in ("page","receipt","book","dim_page","sign","facade","bright_scene","texture"):
            im,t=prior.generated_doc(i,kind)
            a=image_stats(im);b=prior.layout(im);f=features(im)
            for arm in ("page-brightness","page-texture","line-layout","projection","projection-paper"):
                y=doc(a,arm) if arm.startswith("page-") else prior.layout_predict(b,"line-layout") if arm=="line-layout" else pred(f,arm)
                raw.append(dict(arm=arm,case=f"{kind}-{i}",slice=kind,variant=i%6,truth=t,pred=y))
    results={}
    for arm in sorted({x["arm"] for x in raw}):
        rr=[x for x in raw if x["arm"]==arm]
        def agg(z):
            m=binary([x["truth"] for x in z],[x["pred"] for x in z])
            return {k:m[k] for k in ("tp","fp","tn","fn","f1")}|{"accuracy":sum(x["truth"]==x["pred"] for x in z)/len(z)}
        results[arm]={"cases":len(rr),**agg(rr),"slices":{k:agg([x for x in rr if x["slice"]==k]) for k in sorted({x["slice"] for x in rr})},"variants":{str(k):agg([x for x in rr if x["variant"]==k]) for k in range(6)}}
    payload=json.dumps(raw,sort_keys=True,allow_nan=False).encode()
    return dict(status="DOC_PROJECTION_FRESH_CONTROLS_COMPLETE",results=results,raw_rows=len(raw),raw_result_sha256=hashlib.sha256(payload).hexdigest(),seed=SEED,holdout_used=False,scientific_release=False,raw=raw)
if __name__=="__main__":print(json.dumps(main(),sort_keys=True,allow_nan=False))
