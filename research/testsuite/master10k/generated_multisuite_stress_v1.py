"""Generated golden cases against actual existing classical specialist candidates.
No real photos, no external data, no scientific admission or native iPhone claims."""
import collections,hashlib,io,json,math,random,time,unicodedata
from PIL import Image,ImageDraw,ImageFilter
import PIL,numpy as np
from specialist_candidates import image_stats,doc,events,album,search,film
from portable_media_probe import check_media
from evaluate_native import binary,boundaries
SEED=20261211
rng=random.Random(SEED)
raw=[]
def emit(suite,case,arm,**metrics):
    raw.append(dict(suite=suite,case=case,arm=arm,**metrics))
def run():
    # T06: explicit generated page vs scene with bright text/sign-like elements.
    for i in range(24):
        w,h=360,280
        for kind in ("page","receipt","sign_in_scene","bright_scene","dark_scene"):
            im=Image.new("RGB",(w,h),(236,236,231) if kind in ("page","receipt") else (90+i*3,130+i*2,185-i*2))
            d=ImageDraw.Draw(im);truth=int(kind in ("page","receipt"))
            if kind=="page":
                for y in range(25,240,12):d.rectangle((25,y,320-rng.randrange(0,100),y+3),fill=(35,35,35))
            elif kind=="receipt":
                d.rectangle((95,12,270,268),fill=(250,250,247))
                for y in range(30,250,13):
                    d.rectangle((110,y,180+rng.randrange(0,65),y+3),fill=(30,30,30))
            elif kind=="sign_in_scene":
                d.rectangle((0,160,w,h),fill=(64,110,68))
                d.rectangle((35,35,325,145),fill=(245,245,243))
                for y in (50,75,100,125):d.rectangle((55,y,305-rng.randrange(0,80),y+4),fill=(30,30,30))
            elif kind=="bright_scene":
                im.paste((225,225,225),(0,0,w,h));d=ImageDraw.Draw(im)
                d.polygon([(0,220),(100,85),(230,220),(300,90),(360,210),(360,280),(0,280)],fill=(130,137,142))
            else:
                im.paste((22,25,32),(0,0,w,h));d=ImageDraw.Draw(im);d.ellipse((140,30,200,90),fill=(235,220,170))
            if i%4==1:im=im.rotate(90,expand=True)
            if i%4==2:im=im.filter(ImageFilter.GaussianBlur(2))
            if i%4==3:im=im.point(lambda x:int(100+.55*x))
            s=image_stats(im)
            for a in ("page-brightness","page-texture"):
                pred=doc(s,a);emit("T06",kind+"_"+str(i),a,truth=truth,pred=pred)
    # T09: fixed generated event identities; deliberate ambiguous timing/geography.
    policy={"gap_seconds":1800,"distance_km":30,"geo_min_gap_seconds":120}
    for i in range(12):
        for kind in ("long_gap","geo_jump","missing_gps","same_event_intermission","same_event_movement","short_different_event"):
            ids=[str(k) for k in range(8)]
            gap=2400+i*10 if kind in ("long_gap","same_event_intermission","missing_gps") else 300+i*5
            ts=[0,60,120,180,180+gap,240+gap,300+gap,360+gap]
            obs={k:{"timestamp":t,"gps":None if kind=="missing_gps" else [48.1,11.5+(1.0 if int(k)>=4 and kind in ("geo_jump","same_event_movement") else 0)]} for k,t in zip(ids,ts)}
            ref=[] if kind.startswith("same_event") else [ts[4]]
            for a in ("time-gap","time-geo-gap"):
                pred,_=events(ids,obs,a,policy);q=boundaries(ref,pred,0)
                emit("T09",kind+"_"+str(i),a,tp=q["tp"],fp=q["fp"],fn=q["fn"],exact=int(ref==pred))
    # T10: exact independently specified fixtures, not inferred personal preference.
    for i in range(16):
        for kind,tags,rule,eligible,excluded,t,truth in (
          ("literal",["cafe"],{"terms":["cafe"]},True,False,100,1),
          ("casefold",["CAFÉ"],{"terms":["café"]},True,False,100,1),
          ("decomposed",["Cafe\u0301"],{"terms":["Café"]},True,False,100,1),
          ("excluded",["cafe"],{"terms":["cafe"]},True,True,100,0),
          ("ineligible",["cafe"],{"terms":["cafe"]},False,False,100,0),
          ("missing_tag",["museum"],{"terms":["cafe"]},True,False,100,0),
          ("end_boundary",["cafe"],{"terms":["cafe"],"end":100},True,False,100,0),
          ("start_boundary",["cafe"],{"terms":["cafe"],"start":100},True,False,100,1)):
            obs={"x":{"eligible":eligible,"excluded":excluded,"tags":tags,"timestamp":t}}
            for a in ("literal-rule","normalized-rule"):
                pred=album("x",obs,rule,a);emit("T10",kind+"_"+str(i),a,truth=truth,pred=pred,protection_violation=int((excluded or not eligible) and pred!=0))
    # T11: explicit target galleries with lexical, spelling and cross-language cases.
    examples=[
      ("exact","alpine mountain",["alpine mountain trail","mountain lake","coastal town"]),
      ("unicode","café",["Cafe\u0301 in Paris","coffee shop","museum"]),
      ("synonym","automobile",["car parked at station","bicycle lane","train platform"]),
      ("german_english","Hund",["dog in garden","cat on chair","bird on roof"]),
      ("french_english","plage",["beach by sea","mountain snow","city square"]),
      ("long_distractor","train station",["train station","train train train station station station unrelated shopping museum cafe hotel streets","garden tree"])]
    for i in range(24):
        for kind,q,docs in examples:
            ids=[hashlib.sha256(f"{SEED}:{i}:{kind}:{k}".encode()).hexdigest()[:16] for k in range(3)]
            obs={k:{"text":v} for k,v in zip(ids,docs)}
            for a in ("token-overlap","bm25"):
                pred=search(ids,obs,q,a);rank=pred.index(ids[0])+1
                emit("T11",kind+"_"+str(i),a,top1=int(rank==1),reciprocal_rank=1/rank)
    # T13: deterministic synthetic clip sets; objective protection/budget/coverage only.
    for i in range(96):
        ids=[f"c{k:02d}" for k in range(18)]
        obs={k:{"eligible":j%7!=0,"excluded":j%5==0,"timestamp":j*300,"duration":1+rng.randrange(1,10),"quality":rng.random()} for j,k in enumerate(ids)}
        pol={"duration_budget":4+i%20,"max_clips":1+i%6,"clip_seconds":1+i%4}
        allowed={k for k in ids if obs[k]["eligible"] and not obs[k]["excluded"]}
        for a in ("chronological-uniform","quality-coverage"):
            pp=film(ids,obs,a,pol);sel=[x["id"] for x in pp]
            good=int(set(sel)<=allowed and len(sel)==len(set(sel)) and len(sel)<=pol["max_clips"] and sum(x["duration"] for x in pp)<=pol["duration_budget"]+1e-8 and sel==sorted(sel,key=lambda k:obs[k]["timestamp"]) and all(0<x["duration"]<=obs[x["id"]]["duration"] for x in pp) and bool(sel))
            emit("T13",str(i),a,all_invariants=good,selected=len(sel),covered_temporal_bins=len({int(obs[k]["timestamp"]//1800) for k in sel}),duration_used=sum(x["duration"] for x in pp))
    # T14: execute actual portable importer, generated bytes, no Apple claims.
    for i in range(16):
        im=Image.new("RGB",(30+i,40+i),(i*11,80,150));b=io.BytesIO();im.save(b,format="PNG" if i%2 else "JPEG");data=b.getvalue();h=hashlib.sha256(data).hexdigest()
        for a in ("verify-first","stage-first"):
            for inv in ("bytes-roundtrip","stable-id","idempotent","corruption-rejected","image-decode","orientation-preserved","path-confined","delete-derived","source-unchanged"):
                start=time.perf_counter()
                try:ok,_=check_media(data,h,"synthetic",a,inv);error=0
                except Exception:ok=False;error=1
                emit("T14",inv+"_"+str(i),a,passed=int(ok),runtime_failure=error,elapsed_ms=(time.perf_counter()-start)*1000)
    results={}
    for suite in sorted({x["suite"] for x in raw}):
        rr=[x for x in raw if x["suite"]==suite];out={}
        for arm in sorted({x["arm"] for x in rr}):
            z=[x for x in rr if x["arm"]==arm];m={"cases":len(z)}
            if suite in ("T06","T10"):
                q=binary([x["truth"] for x in z],[x["pred"] for x in z]);m.update({k:q[k] for k in ("tp","fp","tn","fn","f1")});m["accuracy"]=sum(x["pred"]==x["truth"] for x in z)/len(z)
                if suite=="T10":m["protection_violations"]=sum(x["protection_violation"] for x in z)
            elif suite=="T09":
                for k in ("tp","fp","fn","exact"):m[k]=sum(x[k] for x in z)
                m["f1"]=2*m["tp"]/max(1,2*m["tp"]+m["fp"]+m["fn"])
            elif suite=="T11":m.update(top1=sum(x["top1"] for x in z)/len(z),mrr=sum(x["reciprocal_rank"] for x in z)/len(z))
            elif suite=="T13":m.update(passed=sum(x["all_invariants"] for x in z),mean_covered_bins=sum(x["covered_temporal_bins"] for x in z)/len(z),mean_duration_used=sum(x["duration_used"] for x in z)/len(z))
            else:m.update(passed=sum(x["passed"] for x in z),runtime_failures=sum(x["runtime_failure"] for x in z),median_elapsed_ms=float(np.median([x["elapsed_ms"] for x in z])))
            out[arm]=m
        results[suite]=out
    # Raw generated rows stay on Oracle; full aggregate results exported.
    encoded=json.dumps(raw,sort_keys=True,allow_nan=False).encode()
    return dict(schema="albumist-generated-multisuite-stress-v1",status="GENERATED_MULTISUITE_COMPLETE",seed=SEED,results=results,raw_rows=len(raw),raw_result_sha256=hashlib.sha256(encoded).hexdigest(),runtime=dict(numpy=np.__version__,pillow=PIL.__version__),holdout_used=False,scientific_release=False,raw=raw)
if __name__=="__main__":
    print(json.dumps(run(),sort_keys=True,allow_nan=False))
