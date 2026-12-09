import cv2 as cv, numpy as np, json, itertools, hashlib, sys
from collections import Counter
from pathlib import Path
cv.setNumThreads(1)
Q=('red_square','blue_circle','red_circle','blue_square','red_left_blue','red_above_blue','no_red_circle','exactly_one_red')
STYLES=('clean','jpeg','tint','occluded','tint_occluded')
# BGR; a neutral cover is a deliberately recognizable missing-evidence sentinel, not a natural occlusion detector.
def render(objects,style):
    a=np.full((160,160,3),240,np.uint8)
    for o in objects:
        x,y,r=o['x'],o['y'],o['r']; col=(25,35,220) if o['color']=='red' else (220,60,25)
        if o['shape']=='square': cv.rectangle(a,(x-r,y-r),(x+r,y+r),col,-1)
        else: cv.circle(a,(x,y),r,col,-1)
    if 'occluded' in style:
        o=objects[0]; x,y,r=o['x'],o['y'],o['r']+5
        cv.rectangle(a,(x-r,y-r),(x+r,y+r),(125,125,125),-1)
    if 'tint' in style:
        a=np.clip(a.astype(float)*np.array([.73,1.07,.78])+np.array([18,5,20]),0,255).astype(np.uint8)
    if style=='jpeg': a=cv.imdecode(cv.imencode('.jpg',a,[cv.IMWRITE_JPEG_QUALITY,20])[1],1)
    return a

def detect(a):
    hsv=cv.cvtColor(a,cv.COLOR_BGR2HSV); h,s,v=cv.split(hsv)
    objs=[]
    for col,mask in [('red',((h<13)|(h>166))&(s>110)&(v>110)),('blue',(h>95)&(h<135)&(s>95)&(v>110))]:
        n,lab,stats,cent=cv.connectedComponentsWithStats(mask.astype(np.uint8),8)
        for i in range(1,n):
            x,y,w,hh,area=stats[i]
            if area<100:continue
            extent=area/(w*hh); shape='square' if extent>.88 else 'circle' if .60<extent<.85 else None
            objs.append({'color':col,'shape':shape,'x':float(cent[i,0]),'y':float(cent[i,1])})
    # Incompleteness flag based on observed pixels: background or colored shapes are not cover sentinel.
    missing=bool(np.sum((s<100)&(v>90)&(v<175))>150)
    return objs,missing

def evaluate(obs,q,mode,missing=False):
    def exists(col,shape):
        if mode=='bag': return col in {o['color'] for o in obs} and shape in {o['shape'] for o in obs}
        return any(o['color']==col and o['shape']==shape for o in obs)
    if q in Q[:4]:
        c,s=q.split('_'); yes=exists(c,s)
        return True if yes else None if mode=='open' and (missing or any(o['color']==c and o['shape'] is None for o in obs)) else False
    if q=='no_red_circle':
        e=evaluate(obs,'red_circle',mode,missing); return None if e is None else not e
    reds=[o for o in obs if o['color']=='red']; blues=[o for o in obs if o['color']=='blue']
    if q=='exactly_one_red':
        if mode=='open' and missing and len(reds)<=1:return None
        return len(reds)==1
    axis='x' if q=='red_left_blue' else 'y'
    if mode=='bag':yes=bool(reds and blues) # ignores binding/direction
    else:yes=any(r[axis]<b[axis]-5 for r in reds for b in blues)
    return True if yes else None if mode=='open' and missing else False

def truth(o,q):
    # independent declarative oracle, two known objects, no detector/evaluator calls.
    r,b=o
    return dict(red_square=r['shape']=='square',red_circle=r['shape']=='circle',blue_square=b['shape']=='square',blue_circle=b['shape']=='circle',red_left_blue=r['x']<b['x']-5,red_above_blue=r['y']<b['y']-5,no_red_circle=r['shape']!='circle',exactly_one_red=True)[q]

def run():
    rows=[]; sources=0; imgs=[]
    for swap,reverse,axis,k in itertools.product(range(2),range(2),range(2),range(3)):
        sources+=1; p=[(40,80),(120,80)] if axis==0 else [(80,40),(80,120)]
        if reverse:p=p[::-1]
        objs=[dict(color='red',shape='circle' if swap else 'square',x=p[0][0],y=p[0][1],r=16+k*3),dict(color='blue',shape='square' if swap else 'circle',x=p[1][0],y=p[1][1],r=18+k*3)]
        for style in STYLES:
            image=render(objs,style); obs,missing=detect(image); sha=hashlib.sha256(image.tobytes()).hexdigest(); imgs.append((sources,style,sha))
            for q in Q:
                rows.append(dict(scene=sources,style=style,query=q,truth=truth(objs,q),missing=missing,obs=obs,answers={m:evaluate(obs,q,m,missing) for m in ('bag','closed','open')}))
    # identical visible pixels: one hidden shape changed, all visible geometry identical.
    a=[dict(color='red',shape='square',x=40,y=80,r=20),dict(color='blue',shape='circle',x=120,y=80,r=20)]
    b=[dict(a[0],shape='circle'),a[1]]
    ia,ib=render(a,'occluded'),render(b,'occluded');assert np.array_equal(ia,ib)
    obs,missing=detect(ia);collision={'identical_pixels':True,'truths':[truth(a,'red_square'),truth(b,'red_square')],'answers':{m:evaluate(obs,'red_square',m,missing) for m in ('bag','closed','open')}}
    def stat(rs,m):
        c=Counter('unknown' if r['answers'][m] is None else 'correct' if r['answers'][m]==r['truth'] else 'wrong' for r in rs)
        return {k:c[k] for k in ('correct','wrong','unknown')}
    summary={s:{m:stat([r for r in rows if r['style']==s],m) for m in ('bag','closed','open')} for s in ('all',*STYLES)}
    summary['all']={m:stat(rows,m) for m in ('bag','closed','open')}
    data=dict(source_scenes=sources,images=len(imgs),queries=len(rows),summary=summary,collision=collision,image_hashes=imgs,rows=rows,versions={'opencv':cv.__version__,'numpy':np.__version__})
    Path(sys.argv[1]).write_text(json.dumps(data,indent=2)); print(json.dumps({k:v for k,v in data.items() if k not in ('rows','image_hashes')},indent=2))
if __name__=='__main__':run()
