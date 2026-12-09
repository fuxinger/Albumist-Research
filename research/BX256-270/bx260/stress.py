import json,sys,itertools,hashlib
from collections import Counter
from pathlib import Path
import numpy as np,cv2 as cv
from PIL import Image,ImageDraw,ImageFont
from concurrent.futures import ThreadPoolExecutor
from probe import LABELS,ROLES,CITIES,FONT,ocr,bind,status

def fixture(lang,case,style,seed):
 rng=np.random.default_rng(seed);v=list(rng.choice(CITIES,4,replace=False));keys=list(LABELS[lang]);truth=dict(zip(ROLES,v));entries=list(zip(keys,v))
 if case=='repeat':entries[2]=(keys[2],v[0]);truth['via']=v[0]
 if case=='duplicate':entries.append((keys[0],str(rng.choice([c for c in CITIES if c not in v]))));truth['origin']=None
 if case=='unknown':entries[1]=(keys[1],'Reykjavik');truth['destination']='Reykjavik'
 im=Image.new('RGB',(1000,560),'white');d=ImageDraw.Draw(im);f=ImageFont.truetype(FONT,30);g=ImageFont.truetype(FONT,37)
 for j,i in enumerate(rng.permutation(len(entries))):
  k,c=entries[i];d.text((70,45+90*j),k,fill='black',font=f);d.text((420,45+90*j),c,fill='black',font=g)
 a=np.array(im)
 if case=='rotation':a=cv.warpAffine(a,cv.getRotationMatrix2D((500,280),12,1),(1000,560),borderValue=(255,255,255))
 if style=='small':a=cv.resize(a,(500,280),interpolation=cv.INTER_AREA)
 return a,truth

def run():
 jobs=[]
 for i,(lang,case) in enumerate(itertools.product(LABELS,('repeat','duplicate','unknown','rotation'))):
  for style in ('clean','small'):jobs.append((lang,case,style,257000+i))
 def one(job):
  lang,case,style,seed=job;a,t=fixture(*job);words=ocr(a,lang,11);pred={m:bind(words,lang,m) for m in ('flat','geometry')};return dict(lang=lang,case=case,style=style,seed=seed,sha256=hashlib.sha256(a.tobytes()).hexdigest(),truth=t,words=words,pred=pred,decisions={m:{r:status(t[r],p[r]) for r in ROLES} for m,p in pred.items()})
 with ThreadPoolExecutor(max_workers=4) as pool:rows=list(pool.map(one,jobs))
 summary={m:{c:dict(Counter(s for row in rows if c=='all' or row['case']==c for s in row['decisions'][m].values())) for c in ('all','repeat','duplicate','unknown','rotation')} for m in ('flat','geometry')}
 out=dict(rows=rows,summary=summary);Path(sys.argv[1]).write_text(json.dumps(out,indent=2,ensure_ascii=False));print(json.dumps(summary,indent=2))
if __name__=='__main__':run()
