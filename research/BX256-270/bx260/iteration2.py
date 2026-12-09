import json,sys,itertools,hashlib
from pathlib import Path
from collections import Counter,defaultdict
import numpy as np,cv2 as cv
from PIL import Image,ImageDraw,ImageFont
from concurrent.futures import ThreadPoolExecutor
from probe import LABELS,ROLES,CITIES,FONT,norm,ocr,bind,status
CASES=('repeat','conflict','same','rotation','decoy')
def fixture(lang,case,style,seed):
 rng=np.random.default_rng(seed);v=list(rng.choice(CITIES,5,replace=False));k=LABELS[lang];entries=list(zip(k,v[:4]));truth=dict(zip(ROLES,v[:4]))
 if case=='repeat':entries[1]=(k[1],v[0]);truth['destination']=v[0]
 if case=='conflict':entries.append((k[1],v[4]));truth['destination']=None
 if case=='same':entries.append((k[1],v[1]))
 if case=='decoy':entries.append(('INFO',v[4]))
 im=Image.new('RGB',(1080,600),'white');d=ImageDraw.Draw(im);f=ImageFont.truetype(FONT,32);g=ImageFont.truetype(FONT,38)
 for j,i in enumerate(rng.permutation(len(entries))):
  a,b=entries[i];y=45+104*j;x=int(rng.integers(50,80));d.text((x,y),a,fill='black',font=f);d.text((480,y),b,fill='black',font=g)
 a=np.array(im)
 if case=='rotation':a=cv.warpAffine(a,cv.getRotationMatrix2D((540,300),-10,1),(1080,600),borderValue=(255,255,255))
 if style=='small':a=cv.resize(a,(540,300),interpolation=cv.INTER_AREA)
 return a,truth

def occurrence(words,lang):
 keys={norm(k):r for k,r in zip(LABELS[lang],ROLES)};vals={norm(k):k for k in CITIES};h=float(np.median([w['h'] for w in words if w['h']>0])) if words else 1;groups=defaultdict(list)
 for k in words:
  role=keys.get(norm(k['text']))
  if role is None:continue
  c={}
  for j,v in enumerate(words):
   s=norm(v['text'])
   if s not in vals:continue
   dx=v['x']-k['x'];dy=(v['y']+v['h']/2)-(k['y']+k['h']/2);gap=v['x']-(k['x']+k['w']);cost=[]
   if abs(dy)<=1.1*h and gap>=-.3*h and gap<=18*h:cost.append(gap/h+2*abs(dy)/h)
   if dy>.7*h and dy<=5*h and abs(dx)<=2*h:cost.append(dy/h+2*abs(dx)/h)
   if cost:c[j]=(min(cost),vals[s],j)
  c=sorted(c.values());groups[role].append(c[0] if c and (len(c)==1 or c[1][0]-c[0][0]>.35) else None)
 out=dict.fromkeys(ROLES);used={}
 for r,p in groups.items():
  if all(x is not None for x in p) and len({x[1] for x in p})==1:
   out[r]=p[0][1];used[r]={x[2] for x in p}
 for a,b in itertools.combinations(used,2):
  if used[a]&used[b]:out[a]=out[b]=None
 return out

def run():
 jobs=[(l,c,s,259000+i) for i,(l,c) in enumerate(itertools.product(LABELS,CASES)) for s in ('clean','small')]
 def one(j):
  l,c,s,seed=j;a,t=fixture(*j);w=ocr(a,l,11);p={m:bind(w,l,m) for m in ('flat','geometry')};p['occurrence']=occurrence(w,l);return dict(lang=l,case=c,style=s,seed=seed,sha256=hashlib.sha256(a.tobytes()).hexdigest(),truth=t,words=w,pred=p,decisions={m:{r:status(t[r],v[r]) for r in ROLES} for m,v in p.items()})
 with ThreadPoolExecutor(max_workers=4) as pool:rows=list(pool.map(one,jobs))
 summary={m:{c:dict(Counter(s for r in rows if c=='all' or r['case']==c for s in r['decisions'][m].values())) for c in ('all',*CASES)} for m in ('flat','geometry','occurrence')};Path(sys.argv[1]).write_text(json.dumps(dict(rows=rows,summary=summary),indent=2,ensure_ascii=False));print(json.dumps(summary,indent=2))
if __name__=='__main__':run()
