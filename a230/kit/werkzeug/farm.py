#!/usr/bin/env python3
"""Film auf freien GitHub-Rechnern rendern (8 Rechner zugleich, rund 4 Minuten statt 25).
  python3 farm.py <dein-ordner> <seite.html[?…]> <von s> <bis s> <ziel.mp4> [--fps 30] [--proben 4] [--dpr 2] [--b 402] [--h 874] [--jobs 8]
Der Ordner liegt neben kit/ (also ../kit/buch.js). Er wird samt kit/ in das öffentliche Repo gelegt: nur eigene Zeichnungen, freie Daten, CC0-Fotos.
Es läuft immer nur ein Auftrag; weitere warten hier in der Schlange. Ergebnis: Bilder ohne Ton, fast verlustfrei."""
import sys,os,json,subprocess as sp,time,fcntl,io,zipfile,argparse,shutil
a=argparse.ArgumentParser(); [a.add_argument(x) for x in('ordner','seite')]; a.add_argument('von',type=float); a.add_argument('bis',type=float); a.add_argument('ziel'); a.add_argument('--fps',type=float,default=30); a.add_argument('--proben',type=int,default=4); a.add_argument('--dpr',type=float,default=1.5); a.add_argument('--b',type=int,default=402); a.add_argument('--h',type=int,default=874); a.add_argument('--jobs',type=int,default=8); A=a.parse_args()
REPO='/home/user/albumist-research'; Z='claude/project-thread-ymmeb7'; API='repos/fuxinger/albumist-research'; n=os.path.basename(os.path.abspath(A.ordner)); lauf=lambda c,**k:sp.run(c,shell=isinstance(c,str),capture_output=True,text=True,**k)
def gh(p,roh=False):
    for i in range(5):
        r=sp.run(['gh','api',p],capture_output=True)
        if r.returncode==0: return r.stdout if roh else json.loads(r.stdout)
        time.sleep(4*(i+1))
    sys.exit('GitHub antwortet nicht: '+r.stderr.decode()[:300])
t0=time.time(); L=open('/tmp/h/farm.lock','w'); fcntl.flock(L,fcntl.LOCK_EX); w=time.time()-t0
if w>2: print(f'{w:.0f} s in der Schlange gewartet',flush=True)
t0=time.time(); d=REPO+'/a230'; os.makedirs(d,exist_ok=True)
AUS=('.onnx','.mp4','.wav','.m4a','.log','.pyc','.zip','.tar'); WEG={'bilder','stills','tmp','b','ablauf-quelle','__pycache__','node_modules','.git'}
def spiegel(q,z):
    da=set()
    for o,ds,fs in os.walk(q):
        ds[:]=[x for x in ds if x not in WEG]
        for f in fs:
            if f.endswith(AUS) or f.startswith(('ablauf.jpg','ablauf.html','ablauf.py','seite.md')): continue
            v=os.path.join(o,f); r=os.path.relpath(v,q); w=os.path.join(z,r); da.add(r); os.makedirs(os.path.dirname(w),exist_ok=True)
            if not os.path.exists(w) or os.path.getsize(w)!=os.path.getsize(v) or os.path.getmtime(v)>os.path.getmtime(w): shutil.copy(v,w)
    for o,ds,fs in os.walk(z):
        for f in fs:
            r=os.path.relpath(os.path.join(o,f),z)
            if r not in da: os.remove(os.path.join(z,r))
for q in('/tmp/h/kit',os.path.abspath(A.ordner)): spiegel(q,f'{d}/{os.path.basename(q)}')
# Bilder nur, wenn ihre Herkunft geprüft ist (kit/herkunft.json); eigene Zeichnungen des Ordners nennt er selbst in bilder.json {"datei":"woher"}
H=json.load(open('/tmp/h/kit/herkunft.json')); ok={'kit/foto/'+f for x in H['fotos'] for f in x['dateien']}|{'kit/'+f for f in H['eigene']}|{'kit/'+f for f in H['titelfotos']}; e=os.path.abspath(A.ordner)+'/bilder.json'; ok|={n+'/'+f for f in(json.load(open(e)) if os.path.exists(e) else {})}
fremd=[os.path.relpath(os.path.join(o,f),d) for o,_,fs in os.walk(d) for f in fs if f.lower().endswith(('.jpg','.jpeg','.png','.webp','.heic','.gif'))]; fremd=[f for f in fremd if f.split('/')[0] in('kit',n) and f not in ok and '/lib/' not in f]
if fremd: sys.exit('Diese Bilder haben keinen Herkunftsnachweis (in '+n+'/bilder.json eintragen, nur eigene Zeichnungen oder Ableitungen der Kit-Fotos): '+', '.join(fremd[:12]))
json.dump(dict(id=time.time(),seite=n+'/'+A.seite,von=A.von,bis=A.bis,fps=A.fps,proben=A.proben,b=A.b,h=A.h,dpr=A.dpr,jobs=min(8,A.jobs)),open(d+'/auftrag.json','w'))
msg='Entwurf A230: Bilder rechnen\n\nCo-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_011EX7CxftWxyUBZouSQp927'
r=lauf(['git','-C',REPO,'add','-A','-f','a230']); r.returncode and sys.exit(r.stderr); lauf(['git','-C',REPO,'add','.github/workflows/a230-render.yml']); r=lauf(['git','-C',REPO,'commit','-q','-m',msg]); r.returncode and sys.exit('commit: '+r.stdout+r.stderr)
for i in range(4):
    r=lauf(['git','-C',REPO,'push','-q','-u','origin',Z])
    if r.returncode==0: break
    time.sleep(2**(i+1))
else: sys.exit('push: '+r.stderr)
sha=lauf(['git','-C',REPO,'rev-parse','HEAD']).stdout.strip(); print('gepusht nach',round(time.time()-t0),'s',flush=True); id=None
while time.time()-t0<3300:
    time.sleep(8)
    if not id:
        q=[x for x in gh(f'{API}/actions/runs?head_sha={sha}&per_page=5')['workflow_runs'] if 'A230' in x['name']]; id=q[0]['id'] if q else None; continue
    x=gh(f'{API}/actions/runs/{id}')
    if x['status']=='completed': break
else: sys.exit('Zeit abgelaufen')
if x['conclusion']!='success':
    for j in gh(f'{API}/actions/runs/{id}/jobs?per_page=20')['jobs']:
        if j['conclusion']=='failure': print(j['name'],gh(f"{API}/actions/jobs/{j['id']}/logs",True).decode(errors='ignore')[-2500:]); break
    sys.exit('Lauf '+str(x['conclusion']))
T=f'/tmp/h/w/farm-{id}'; os.makedirs(T,exist_ok=True); st=[]
for q in gh(f'{API}/actions/runs/{id}/artifacts?per_page=30')['artifacts']: zipfile.ZipFile(io.BytesIO(gh(f"{API}/actions/artifacts/{q['id']}/zip",True))).extractall(T)
st=sorted(f for f in os.listdir(T) if f.endswith('.mp4')); open(T+'/l.txt','w').write(''.join(f"file '{T}/{f}'\n" for f in st)); r=lauf(f'ffmpeg -v error -y -f concat -safe 0 -i {T}/l.txt -c copy {A.ziel}'); r.returncode and sys.exit(r.stderr)
print(A.ziel,lauf(f'ffprobe -v error -count_packets -show_entries stream=nb_read_packets,width,height -of csv=p=0 {A.ziel}').stdout.strip(),'fertig nach',round(time.time()-t0),'s'); shutil.rmtree(T)
