import csv,io,json,hashlib,itertools,os,subprocess,sys,unicodedata
from pathlib import Path
from collections import Counter
import numpy as np,cv2 as cv
from PIL import Image,ImageDraw,ImageFont
from concurrent.futures import ThreadPoolExecutor
ROLES=('origin','destination','via','issued')
LABELS={'eng':('FROM','TO','VIA','ISSUED'),'deu':('START','ZIEL','ÜBER','AUSGABE'),'fra':('DÉPART','ARRIVÉE','ÉTAPE','ÉMISSION'),'ita':('PARTENZA','ARRIVO','VIA','EMISSIONE'),'spa':('ORIGEN','DESTINO','ESCALA','EMISIÓN')}
CITIES='Berlin Paris Roma Madrid Wien Praha Bern Oslo Porto Lyon Pisa Graz Bonn Riga Nice Bari Lund Gent Linz Metz'.split()
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
def norm(s):return ''.join(c for c in unicodedata.normalize('NFKD',s).casefold() if c.isalnum() and not unicodedata.combining(c))
def fixture(lang,layout,style,seed):
 rng=np.random.default_rng(seed);values=list(rng.choice(CITIES,4,replace=False));order=rng.permutation(4);missing=int(order[1]) if layout=='missing' else -1
 im=Image.new('RGB',(1000,440),'white');d=ImageDraw.Draw(im);f=ImageFont.truetype(FONT,30);g=ImageFont.truetype(FONT,37)
 for j,i in enumerate(order):
  if layout=='columns':x,y=28+j*245,100;u,v=x,y+80
  elif layout=='grid':x,y=45+(j%2)*490,40+(j//2)*190;u,v=x,y+70
  else:x,y=70,30+j*100;u,v=420,y
  if i!=missing:d.text((x,y),LABELS[lang][i],fill='black',font=f)
  d.text((u,v),values[i],fill='black',font=g)
 a=np.array(im)
 if style=='small':a=cv.resize(a,(500,220),interpolation=cv.INTER_AREA)
 if style=='rotated':a=cv.warpAffine(a,cv.getRotationMatrix2D((500,220),5,1),(1000,440),borderValue=(255,255,255))
 return a,{r:(None if i==missing else values[i]) for i,r in enumerate(ROLES)}
def ocr(a,lang,psm):
 b=cv.imencode('.png',a)[1].tobytes();p=subprocess.run(['tesseract','stdin','stdout','-l',lang,'--psm',str(psm),'tsv'],input=b,capture_output=True,check=True,env={**os.environ,'OMP_THREAD_LIMIT':'1'})
 rows=[]
 for w in csv.DictReader(io.StringIO(p.stdout.decode()),delimiter='\t'):
  if w['level']=='5' and w['text'].strip():rows.append(dict(text=w['text'],x=int(w['left']),y=int(w['top']),w=int(w['width']),h=int(w['height']),conf=float(w['conf'])))
 return rows
def bind(words,lang,arm):
 keys={norm(k):r for k,r in zip(LABELS[lang],ROLES)};vals={norm(k):k for k in CITIES};out=dict.fromkeys(ROLES);heights=[w['h'] for w in words if w['h']>0];h=float(np.median(heights)) if heights else 1
 for i,k in enumerate(words):
  role=keys.get(norm(k['text']))
  if role is None:continue
  if arm=='flat':
   for v in words[i+1:]:
    s=norm(v['text'])
    if s in keys:break
    if s in vals:out[role]=vals[s];break
  else:
   c=[]
   for v in words:
    s=norm(v['text'])
    if s not in vals:continue
    dx=v['x']-k['x'];dy=(v['y']+v['h']/2)-(k['y']+k['h']/2);gap=v['x']-(k['x']+k['w'])
    if abs(dy)<=1.1*h and gap>=-0.3*h and gap<=18*h:c.append((gap/h+2*abs(dy)/h,vals[s]))
    if dy>0.7*h and dy<=5*h and abs(dx)<=2*h:c.append((dy/h+2*abs(dx)/h,vals[s]))
   c=sorted(c)
   if c and (len(c)==1 or c[1][1]==c[0][1] or c[1][0]-c[0][0]>.35):out[role]=c[0][1]
 if arm=='geometry':
  counts=Counter(v for v in out.values() if v is not None);out={r:v if v is None or counts[v]==1 else None for r,v in out.items()}
 return out
def status(t,p):return 'unknown_correct' if t is None and p is None else 'false_assertion' if t is None else 'abstain' if p is None else 'correct' if t==p else 'wrong'
def run():
 jobs=[]
 for i,(lang,layout) in enumerate(itertools.product(LABELS,('rows','columns','grid','missing'))):
  for style in ('clean','small','rotated'):
   a,t=fixture(lang,layout,style,256000+i);jobs.append((lang,layout,style,a,t))
 def one(job):
  lang,layout,style,a,t=job;obs=[]
  for psm in (6,11):
   words=ocr(a,lang,psm);pred={m:bind(words,lang,m) for m in ('flat','geometry')};obs.append(dict(psm=psm,words=words,pred=pred,decisions={m:{r:status(t[r],p[r]) for r in ROLES} for m,p in pred.items()}))
  return dict(lang=lang,layout=layout,style=style,sha256=hashlib.sha256(a.tobytes()).hexdigest(),truth=t,observations=obs)
 with ThreadPoolExecutor(max_workers=4) as pool:rows=list(pool.map(one,jobs))
 summary={}
 for psm in (6,11):
  for m in ('flat','geometry'):
   summary[f'{psm}/{m}']={l:dict(Counter(s for row in rows if l=='all' or row['layout']==l for o in row['observations'] if o['psm']==psm for s in o['decisions'][m].values())) for l in ('all','rows','columns','grid','missing')}
 models={l:hashlib.sha256(Path('/usr/share/tesseract-ocr/5/tessdata',l+'.traineddata').read_bytes()).hexdigest() for l in LABELS}
 out=dict(rows=rows,summary=summary,versions={'tesseract':subprocess.check_output(['tesseract','--version'],text=True).splitlines()[0],'opencv':cv.__version__,'numpy':np.__version__},traineddata_sha256=models,font_sha256=hashlib.sha256(Path(FONT).read_bytes()).hexdigest())
 Path(sys.argv[1]).write_text(json.dumps(out,indent=2,ensure_ascii=False));print(json.dumps(summary,indent=2))
if __name__=='__main__':run()
