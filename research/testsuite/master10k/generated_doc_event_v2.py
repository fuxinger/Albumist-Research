"""Fresh, fixed generated challenge for T06/T09. No actual corpus or model admission.
Document candidates use layout evidence, events use temporal, geospatial and observed
context signals. Identical-observation contradictory fixtures explicitly test limits."""
import collections,hashlib,json,math,random,time
import numpy as np
import cv2
from PIL import Image,ImageDraw,ImageFilter
from specialist_candidates import image_stats,doc,events,haversine
from evaluate_native import binary,boundaries
SEED=20261212
rng=random.Random(SEED)
cv2.setNumThreads(2)
raw=[]
def layout(im):
    # Fixed adaptive binarization and rotation-symmetric line grouping. No OCR
    # or truth access. Penalize chromatic backgrounds and non-page-like extent.
    a=np.asarray(im.convert("RGB").resize((384,288),Image.Resampling.BILINEAR))
    gray=cv2.cvtColor(a,cv2.COLOR_RGB2GRAY)
    chroma=np.max(a,axis=2).astype(np.int16)-np.min(a,axis=2).astype(np.int16)
    bright=(gray>=np.percentile(gray,55))&(gray>125)&(chroma<55)
    ink=cv2.adaptiveThreshold(gray,255,cv2.ADAPTIVE_THRESH_GAUSSIAN_C,cv2.THRESH_BINARY_INV,31,9)
    def line_evidence(m):
        k=cv2.getStructuringElement(cv2.MORPH_RECT,(17,1))
        z=cv2.morphologyEx(m,cv2.MORPH_CLOSE,k)
        n,labels,st,ctr=cv2.connectedComponentsWithStats(z)
        h,w=m.shape;boxes=[]
        for x,y,bw,bh,area in st[1:]:
            if .08*w<=bw<=.98*w and 2<=bh<=.08*h and bw>=3.5*bh and area>=.12*bw*bh:boxes.append((int(x),int(y),int(bw),int(bh)))
        if not boxes:return 0,0.,0.
        ys=[y for x,y,w,h in boxes];xs=[x for x,y,w,h in boxes]
        extent=(max(y+h for x,y,w,h in boxes)-min(ys))/h
        return len(boxes),float(extent),float(np.std(xs)/w)
    h=line_evidence(ink);v=line_evidence(ink.T);lines,extent,align=max((h,v),key=lambda x:(x[0],x[1]))
    return dict(lines=lines,extent=extent,align=align,bright=float(bright.mean()),chroma=float((chroma>55).mean()),ink=float((ink>0).mean()))
def layout_predict(s,arm):
    basic=s["lines"]>=5 and s["extent"]>=.28 and s["align"]<=.20 and .008<s["ink"]<.55
    if arm=="line-layout":return int(basic)
    return int(basic and s["bright"]>=.18 and s["chroma"]<.48)
def event_candidate(ids,obs,arm,policy):
    ts=[obs[i]["timestamp"] for i in ids];assert ts==sorted(ts) and len(ids)==len(set(ids))
    out=[]
    for j in range(1,len(ids)):
        a,b=obs[ids[j-1]],obs[ids[j]];gap=ts[j]-ts[j-1]
        dist=haversine(a["gps"],b["gps"]) if a.get("gps") is not None and b.get("gps") is not None else None
        # Adaptive gap: robust neighboring within-burst cadence, excluding gap
        # under test. Missing GPS never treated as distance zero.
        nearby=[ts[k]-ts[k-1] for k in range(max(1,j-3),min(len(ts),j+4)) if k!=j and ts[k]>ts[k-1]]
        typical=float(np.median(nearby)) if nearby else 60.
        cut=gap>max(900,min(3600,12*typical)) or (dist is not None and dist>policy["distance_km"] and gap>120)
        if arm=="context-adaptive":
            ca=a.get("context");cb=b.get("context")
            if ca is not None and cb is not None:
                sim=float(np.dot(ca,cb))
                if sim<.35 and gap>=90:cut=True
                elif sim>.85 and gap<4*3600:cut=False
        if cut:out.append(ts[j])
    return out
def generated_doc(i,kind):
    w,h=480,360;paper=kind in ("page","receipt","book","dim_page")
    im=Image.new("RGB",(w,h),(54,77,85));d=ImageDraw.Draw(im)
    if paper:
        if kind=="receipt":box=(145,15,330,345)
        elif kind=="book":box=(25,25,455,335)
        else:box=(45,20,435,340)
        bg=rng.randint(185,250) if kind!="dim_page" else rng.randint(125,170)
        d.rectangle(box,fill=(bg,bg,bg-4))
        x0,y0,x1,y1=box
        for y in range(y0+18,y1-12,rng.randint(11,15)):
            end=x1-rng.randint(15,max(20,(x1-x0)//3))
            for x in range(x0+12,end,8):
                ink=rng.randint(10,65);d.rectangle((x,y,x+rng.randint(3,6),y+3),fill=(ink,ink,ink))
        if kind=="book":d.line((240,25,240,335),fill=(100,100,100),width=2)
    elif kind=="sign":
        d.rectangle((15,115,465,245),fill=(240,240,235))
        for y in (132,158,184,210):
            for x in range(40,430,10):d.rectangle((x,y,x+5,y+5),fill=(20,20,20))
        d.rectangle((0,260,w,h),fill=(45,115,70))
    elif kind=="facade":
        d.rectangle((0,0,w,h),fill=(210,205,190))
        for y in range(25,340,50):
            for x in range(20,460,55):d.rectangle((x,y,x+25,y+27),fill=(65,90,120))
    elif kind=="bright_scene":
        d.rectangle((0,0,w,h),fill=(225,229,234));d.polygon([(0,300),(110,80),(245,250),(350,75),(480,320),(480,360),(0,360)],fill=(120,130,140))
    else:
        for j in range(40):
            x,y=rng.randrange(w),rng.randrange(h);r=rng.randint(5,38);d.ellipse((x,y,x+r,y+r),fill=tuple(rng.randrange(256) for _ in range(3)))
    variant=i%6
    if variant==1:im=im.rotate(90,expand=True)
    elif variant==2:im=im.filter(ImageFilter.GaussianBlur(1.7))
    elif variant==3:im=im.point(lambda x:int(30+.78*x))
    elif variant==4:
        a=np.array(im);M=cv2.getPerspectiveTransform(np.float32([[0,0],[w-1,0],[w-1,h-1],[0,h-1]]),np.float32([[30,15],[w-24,0],[w-6,h-20],[10,h-1]]))
        im=Image.fromarray(cv2.warpPerspective(a,M,(w,h),borderValue=(55,75,85)))
    elif variant==5:im=im.rotate(-12,expand=False,fillcolor=(54,77,85))
    return im,int(paper)
def main():
    for i in range(36):
        for kind in ("page","receipt","book","dim_page","sign","facade","bright_scene","texture"):
            im,t=generated_doc(i,kind);s=image_stats(im);z=layout(im)
            for arm in ("page-brightness","page-texture","line-layout","line-layout-color"):
                st=time.perf_counter();p=doc(s,arm) if arm.startswith("page-") else layout_predict(z,arm)
                raw.append(dict(suite="T06",case=f"{kind}-{i}",slice=kind,variant=i%6,arm=arm,truth=t,pred=p,decision_us=(time.perf_counter()-st)*1e6))
    policy={"gap_seconds":1800,"distance_km":30,"geo_min_gap_seconds":120}
    # Context values represent observed generic visual context similarity, not
    # event IDs. No face, location identity, real images or model features.
    for i in range(32):
        for kind in ("long_gap","geo_jump","missing_gps","same_intermission","same_travel","short_different","ambiguous_same","ambiguous_different"):
            gap=rng.randint(1900,2800) if kind in ("long_gap","missing_gps","same_intermission") else rng.randint(180,420)
            if kind.startswith("ambiguous"):gap=330
            ids=[str(k) for k in range(10)];ts=[k*45 for k in range(5)]+[180+gap+k*45 for k in range(5)]
            obs={}
            for k,t in enumerate(ts):
                gps=None if kind in ("missing_gps","ambiguous_same","ambiguous_different") else [48.,11.+(1.1 if k>=5 and kind in ("geo_jump","same_travel") else 0.)]
                context=None
                if not kind.startswith("ambiguous") and i%5!=0:
                    # Imperfect observations: 20% missing, 12.5% deliberately
                    # misleading cross-boundary cue. Same sensor input for arms.
                    changed=(kind in ("long_gap","geo_jump","missing_gps","short_different"))
                    if i%8==0:changed=not changed
                    theta=(1.35 if changed and k>=5 else .0)+rng.uniform(-.12,.12)
                    context=[math.cos(theta),math.sin(theta)]
                obs[str(k)]={"timestamp":t,"gps":gps,"context":context}
            ref=[] if kind in ("same_intermission","same_travel","ambiguous_same") else [ts[5]]
            for arm in ("time-gap","time-geo-gap","adaptive-gap","context-adaptive"):
                st=time.perf_counter();p=events(ids,obs,arm,policy)[0] if arm.startswith("time-") else event_candidate(ids,obs,arm,policy)
                m=boundaries(ref,p,0)
                raw.append(dict(suite="T09",case=f"{kind}-{i}",slice=kind,arm=arm,tp=m["tp"],fp=m["fp"],fn=m["fn"],exact=int(p==ref),decision_us=(time.perf_counter()-st)*1e6))
    results={}
    for suite in ("T06","T09"):
        results[suite]={}
        for arm in sorted({x["arm"] for x in raw if x["suite"]==suite}):
            rr=[x for x in raw if x["suite"]==suite and x["arm"]==arm]
            def agg(z):
                if suite=="T06":
                    m=binary([x["truth"] for x in z],[x["pred"] for x in z]);return {k:m[k] for k in ("tp","fp","tn","fn","f1")}|{"accuracy":sum(x["pred"]==x["truth"] for x in z)/len(z)}
                m={k:sum(x[k] for x in z) for k in ("tp","fp","fn","exact")};m["f1"]=2*m["tp"]/max(1,2*m["tp"]+m["fp"]+m["fn"]);return m
            results[suite][arm]={"cases":len(rr),**agg(rr),"slices":{k:agg([x for x in rr if x["slice"]==k]) for k in sorted({x["slice"] for x in rr})}}
    # No ranking winner or tuning after seeing results.
    encoded=json.dumps(raw,sort_keys=True,allow_nan=False).encode()
    return dict(status="DOC_EVENT_FRESH_CONTROLS_COMPLETE",results=results,raw_rows=len(raw),raw_result_sha256=hashlib.sha256(encoded).hexdigest(),seed=SEED,ambiguous_pairs=32,holdout_used=False,scientific_release=False,raw=raw)
if __name__=="__main__":print(json.dumps(main(),sort_keys=True,allow_nan=False))
