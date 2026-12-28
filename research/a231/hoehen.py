# Beste freie Hoehen je Gegend aus Mapterhorn (Landesdaten, sonst Copernicus GLO-30), terrarium-kodiert
import requests,sys,math,io,json,numpy as np,concurrent.futures as cf,os
from PIL import Image
S=requests.Session(); S.headers['User-Agent']='landscape-research/1.0 (automated; generic client)'
name,lat,lon=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]); stufen=[tuple(map(float,a.split(':'))) for a in sys.argv[4:]] # z:km
for u in ('https://tiles.mapterhorn.com/tilejson.json','https://mapterhorn.com/attribution'):
    try: r=S.get(u,timeout=30); print(u,r.status_code,r.text[:1500],flush=True)
    except Exception as e: print(u,e)
def t(la,lo,z): n=2**z; return (lo+180)/360*n,(1-math.asinh(math.tan(math.radians(la)))/math.pi)/2*n
for z,km in stufen:
    z=int(z); x,y=t(lat,lon,z); mb=40075016.686*math.cos(math.radians(lat))/2**z; r=km*500/mb; x0,x1,y0,y1=int(x-r),int(x+r),int(y-r),int(y+r); print(name,z,'Kacheln',(x1-x0+1)*(y1-y0+1),'m je Punkt',mb/512,flush=True)
    H=np.full(((y1-y0+1)*512,(x1-x0+1)*512),np.nan,np.float32); F=[0,0]
    def hol(a):
        i,j=a
        for v in range(4):
            try:
                q=S.get(f'https://tiles.mapterhorn.com/{z}/{i}/{j}.webp',timeout=60)
                if q.status_code in(404,204): F[1]+=1; return
                q.raise_for_status(); b=np.asarray(Image.open(io.BytesIO(q.content)).convert('RGB')).astype(np.float32); h=b[...,0]*256+b[...,1]+b[...,2]/256-32768; H[(j-y0)*512:(j-y0+1)*512,(i-x0)*512:(i-x0+1)*512]=h; F[0]+=1; return
            except Exception as e: f=e
        print('FEHLER',i,j,str(f)[:120])
    with cf.ThreadPoolExecutor(12) as ex: list(ex.map(hol,[(i,j) for i in range(x0,x1+1) for j in range(y0,y1+1)]))
    ok=np.isfinite(H); print('geladen',F,'gueltig',float(ok.mean()),flush=True)
    if not ok.any(): continue
    lo=math.floor(np.nanmin(H)); q=np.where(ok,np.clip(np.round((np.nan_to_num(H)-lo)*10)+1,1,65535),0).astype(np.uint16); np.savez_compressed(f'aus/{name}_z{z}.npz',h=q,lo=lo,z=z,x0=x0,y0=y0); print('min max',np.nanmin(H),np.nanmax(H),os.path.getsize(f'aus/{name}_z{z}.npz')//1000000,'MB',flush=True)
