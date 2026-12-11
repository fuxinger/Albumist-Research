"""T05 objective selection constraints and T08 planar matching stress, generated media only."""
import collections,hashlib,json,math,random,time
import numpy as np
import cv2
from PIL import Image,ImageDraw,ImageFilter
from specialist_candidates import image_stats,technical
SEED=20261211
raw=[]
def main():
    rng=np.random.default_rng(SEED);cv2.setNumThreads(2);cv2.setRNGSeed(SEED)
    # T08: distinct generated planar scenes with similar grayscale distributions.
    # Known transformations supply correspondence truth, not actual landmark truth.
    N=12;W=320;H=240;gallery=[]
    for i in range(N):
        a=np.full((H,W),150,np.uint8)
        for k in range(90):
            x=int(rng.integers(10,W-10));y=int(rng.integers(10,H-10));r=int(rng.integers(3,13));col=int(rng.choice([35,70,100,200,230]))
            if k%2:cv2.circle(a,(x,y),r,col,-1)
            else:cv2.rectangle(a,(x-r,y-r),(x+r,y+r),col,-1)
        cv2.putText(a,"PLACE "+str(i),(35,120),cv2.FONT_HERSHEY_SIMPLEX,1.3,25,2,cv2.LINE_AA)
        gallery.append(a)
    orb=cv2.ORB_create(nfeatures=512)
    sift=cv2.SIFT_create(nfeatures=512)
    akaze=cv2.AKAZE_create()
    arms={"orb":(orb,cv2.NORM_HAMMING),"sift":(sift,cv2.NORM_L2),"akaze":(akaze,cv2.NORM_HAMMING)}
    def feat(a,arm):
        k,d=arms[arm][0].detectAndCompute(a,None)
        return k,d
    refs={arm:[feat(a,arm) for a in gallery] for arm in arms}
    def hist(a):
        h=cv2.calcHist([a],[0],None,[32],[0,256]).ravel();return h/h.sum()
    hists=[hist(a) for a in gallery]
    def match(a,b,arm):
        k,d=a;l,e=b
        if d is None or e is None or len(e)<2:return 0,None
        m=cv2.BFMatcher(arms[arm][1]).knnMatch(d,e,k=2)
        good=[z[0] for z in m if len(z)==2 and z[0].distance<.75*z[1].distance]
        if len(good)<4:return 0,None
        src=np.float32([k[z.queryIdx].pt for z in good]);dst=np.float32([l[z.trainIdx].pt for z in good])
        mat,mask=cv2.findHomography(src,dst,cv2.RANSAC,3.0,maxIters=1000,confidence=.995)
        if mat is None or mask is None or not np.isfinite(mat).all():return 0,None
        return int(mask.sum()),mat
    corners=np.float32([[[20,20],[W-20,20],[W-20,H-20],[20,H-20]]])
    for i,base in enumerate(gallery):
        for kind in ("rotation","perspective","illumination","crop_resize"):
            if kind=="rotation":
                m=cv2.getRotationMatrix2D((W/2,H/2),24,0.9);M=np.vstack((m,[0,0,1]))
            elif kind=="perspective":
                M=cv2.getPerspectiveTransform(np.float32([[0,0],[W-1,0],[W-1,H-1],[0,H-1]]),np.float32([[20,12],[W-25,35],[W-12,H-8],[45,H-24]]))
            elif kind=="crop_resize":M=np.array([[1.25,0,-40],[0,1.25,-30],[0,0,1]],dtype=float)
            else:M=np.eye(3)
            query=cv2.warpPerspective(base,M,(W,H),borderValue=150)
            if kind=="illumination":query=np.clip(query.astype(float)*.65+35,0,255).astype(np.uint8)
            start=time.perf_counter();qh=hist(query);s=[float(np.minimum(qh,h).sum()) for h in hists];rank=sorted(range(N),key=lambda j:(-s[j],j)).index(i)+1
            raw.append(dict(suite="T08",arm="gray_histogram",slice=kind,case=i,top1=int(rank==1),reciprocal_rank=1/rank,elapsed_ms=(time.perf_counter()-start)*1000))
            for arm in arms:
                start=time.perf_counter();q=feat(query,arm);mm=[match(x,q,arm) for x in refs[arm]];scores=[x[0] for x in mm];rank=sorted(range(N),key=lambda j:(-scores[j],j)).index(i)+1
                found=mm[i][1];err=None
                if found is not None:
                    truth=cv2.perspectiveTransform(corners,M);pred=cv2.perspectiveTransform(corners,found)
                    if np.isfinite(pred).all():err=float(np.mean(np.linalg.norm(truth-pred,axis=2)))
                raw.append(dict(suite="T08",arm=arm+"_ransac",slice=kind,case=i,top1=int(rank==1),reciprocal_rank=1/rank,correct_inliers=scores[i],max_negative_inliers=max(v for j,v in enumerate(scores) if j!=i),corner_error_px=err,geometry_success=int(err is not None and err<=5),elapsed_ms=(time.perf_counter()-start)*1000))
    # T05: objective generated album coverage, no assertion about human aesthetics.
    # Candidate labels (scene and excluded state) from fixture generator, not image model.
    pr=random.Random(SEED)
    for i in range(48):
        rows=[]
        for group in range(6):
            base=Image.new("RGB",(180,140),(30+group*30,110+group*10,170-group*18));dr=ImageDraw.Draw(base)
            for k in range(35):
                x=pr.randrange(0,160);y=pr.randrange(0,120)
                dr.rectangle((x,y,x+12,y+7),fill=(pr.randrange(255),pr.randrange(255),pr.randrange(255)))
            for j in range(3):
                im=base.filter(ImageFilter.GaussianBlur(j*.8+(0 if group<2 else 1.0)))
                st=image_stats(im);rows.append(dict(id=group*3+j,group=group,excluded=(j==0 and group%3==0),technical=technical(st,"technical-composite"),composition=technical(st,"composition-proxy")))
        eligible=[x for x in rows if not x["excluded"]];budget=6
        for arm,key in (("technical_top","technical"),("composition_top","composition"),("group_coverage","composition")):
            ordered=sorted(eligible,key=lambda x:(-x[key],x["id"]))
            if arm=="group_coverage":
                chosen=[];seen=set()
                for x in ordered:
                    if x["group"] not in seen:seen.add(x["group"]);chosen.append(x)
                    if len(chosen)==budget:break
            else:chosen=ordered[:budget]
            ids=[x["id"] for x in chosen]
            raw.append(dict(suite="T05",arm=arm,case=i,scene_coverage=len({x["group"] for x in chosen})/6,mean_technical=sum(x["technical"] for x in chosen)/len(chosen),protection_pass=int(len(ids)==len(set(ids))==budget and not any(x["excluded"] for x in chosen))))
    out={}
    for suite in ("T05","T08"):
        out[suite]={}
        for arm in sorted({x["arm"] for x in raw if x["suite"]==suite}):
            rr=[x for x in raw if x["suite"]==suite and x["arm"]==arm];m={"cases":len(rr)}
            if suite=="T05":m.update(mean_scene_coverage=sum(x["scene_coverage"] for x in rr)/len(rr),mean_technical_proxy=sum(x["mean_technical"] for x in rr)/len(rr),protection_passed=sum(x["protection_pass"] for x in rr))
            else:
                m.update(top1=sum(x["top1"] for x in rr)/len(rr),mrr=sum(x["reciprocal_rank"] for x in rr)/len(rr),median_elapsed_ms=float(np.median([x["elapsed_ms"] for x in rr])))
                if arm!="gray_histogram":
                    m.update(geometry_successes=sum(x["geometry_success"] for x in rr),max_negative_inliers=max(x["max_negative_inliers"] for x in rr),median_correct_inliers=float(np.median([x["correct_inliers"] for x in rr])))
            out[suite][arm]=m
    payload=json.dumps(raw,sort_keys=True,allow_nan=False).encode()
    return dict(status="GENERATED_GEOMETRY_SELECTION_COMPLETE",results=out,raw_rows=len(raw),raw_result_sha256=hashlib.sha256(payload).hexdigest(),runtime=dict(numpy=np.__version__,opencv=cv2.__version__),seed=SEED,holdout_used=False,scientific_release=False,raw=raw)
if __name__=="__main__":print(json.dumps(main(),sort_keys=True,allow_nan=False))
