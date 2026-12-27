# Port des App-Codes TravelBookRelief.swift / TravelBookSheet.swift nach numpy (nur fuer den Entwurf).
import numpy as np, io, math, sys, json
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
R='/home/user/albumist-ios/App/Albumist/Map/Resources/'
data=open(R+'TravelBookHeights.bin','rb').read()
assert data[:4]==b'TBH1'
num=lambda a:int.from_bytes(data[a:a+4],'little')
lists={}; at=8
for _ in range(num(4)):
    lv=num(at); lists[lv]=at+4; at+=4+(8<<(2*lv))
PW,PH=1240.,900.; COL,ROW,STEP=621,451,2.
EARTH=6371008.8
def world(lat,lon):
    la=math.radians(max(-85,min(85,lat))); return lon/360+.5, .5-math.log(math.tan(math.pi/4+la/2))/(2*math.pi)
def metres_at(y):
    la=2*math.atan(math.exp((.5-y)*2*math.pi))-math.pi/2; return 2*math.pi*EARTH*math.cos(la)
class Sheet:
    # room: Bereich der Seite, in dem die Orte liegen (breit, hoch, Mitte so weit ueber der Seitenmitte)
    def __init__(s,places,room=(322.,349.,88.)):
        p=[world(*q) for q in places]; x=[q[0] for q in p]; y=[q[1] for q in p]
        w,e,n,so=min(x),max(x),min(y),max(y); m=metres_at((n+so)/2); one=max(e-w,so-n)*m<800
        least=(14000 if one else 6000)/m
        s.scale=max(min(room[0]/max(e-w,least),room[1]/max(so-n,least)),PW)
        s.mx=(w+e)/2; yy=(n+so)/2+room[2]/s.scale; h=PH/2/s.scale; s.my=min(max(yy,h),1-h)
    def point(s,lat,lon):
        a=world(lat,lon); return (a[0]-s.mx)*s.scale,(a[1]-s.my)*s.scale
    def mpp(s): return metres_at(s.my)/s.scale
def picture(lv,x,y):
    w=1<<lv; x%=w
    if lv not in lists or not 0<=y<w: return None
    e=lists[lv]+8*(y*w+x); fr,le=num(e),num(e+4)
    if le<=0: return None
    return np.asarray(Image.open(io.BytesIO(data[fr:fr+le])).convert('L'))
def level(sh):
    share=PW/sh.scale; ok=[l for l in lists if share*(1<<l)<=8]; return max(ok) if ok else min(lists)
def bw(at):
    f=np.floor(at); s=at-f; r=1-s; two=s*s; three=two*s
    return f.astype(int)-1, np.stack([r**3,3*three-6*two+4,-3*three+3*two+3*s+1,three],-1)/6
def metres(sh,lv):
    across=256<<lv
    px=(sh.mx+(np.arange(COL)-(COL-1)/2)*STEP/sh.scale)*across-.5; py=(sh.my+(np.arange(ROW)-(ROW-1)/2)*STEP/sh.scale)*across-.5
    left=int(math.floor(px[0]))-1; top=int(math.floor(py[0]))-1; wide=int(math.floor(px[-1]))+3-left; tall=int(math.floor(py[-1]))+3-top
    land=np.zeros((tall,wide),np.float32)
    for ty in range(top>>8,((top+tall-1)>>8)+1):
        for tx in range(left>>8,((left+wide-1)>>8)+1):
            p=picture(lv,tx,ty)
            if p is None: continue
            r0,r1=max(ty*256,top),min((ty+1)*256,top+tall); c0,c1=max(tx*256,left),min((tx+1)*256,left+wide)
            v=p[r0-ty*256:r1-ty*256,c0-tx*256:c1-tx*256].astype(np.float32)/255; land[r0-top:r1-top,c0-left:c1-left]=v*v*8500
    cx,wx=bw(px); cy,wy=bw(py); cx-=left; cy-=top
    a=sum(land[:,np.clip(cx+k,0,wide-1)]*wx[:,k] for k in range(4)); return sum(a[np.clip(cy+k,0,tall-1)]*wy[:,k][:,None] for k in range(4)).astype(np.float32)
def chance(x,y,seed):
    v=(x.astype(np.int64)*374761393+y.astype(np.int64)*668265263+seed*1274126177)&0xFFFFFFFF
    v=((v^(v>>13))*1274126177)&0xFFFFFFFF; v^=v>>16
    return (v&0xFFFF)/65535.,(v>>16)/65535.
def waves(ax,ay,sx,sy,seed):
    l=np.maximum(np.hypot(sx,sy),1e-4); q=np.minimum(l*6+.35,1)*2*np.pi; ox,oy=-sy/l*q,sx/l*q
    cx,cy=np.floor(ax),np.floor(ay); px,py=ax-cx,ay-cy; s0=s1=s2=al=0
    for j in(-1,0,1):
        for i in(-1,0,1):
            mx,my=chance(cx.astype(int)+i,cy.astype(int)+j,seed); dx,dy=px-i-mx,py-j-my
            w=np.exp(-(dx*dx+dy*dy)*2.4); wv=dx*ox+dy*oy
            s0=s0+np.cos(wv)*w; s1=s1-np.sin(wv)*ox*w; s2=s2-np.sin(wv)*oy*w; al=al+w
    return s0/al,s1/al,s2/al
def carved(h,seed,tief=1.):
    g=lambda i,j:h[np.clip(np.arange(ROW)+j,0,ROW-1)][:,np.clip(np.arange(COL)+i,0,COL-1)]
    sx=(g(3,0)-g(-3,0))/12; sy=(g(0,3)-g(0,-3))/12; st=np.hypot(sx,sy); hi=np.minimum(np.minimum(st*10,h*.55),10)*tief
    X,Y=np.meshgrid(np.arange(COL)*STEP,np.arange(ROW)*STEP); su=0; size=30.
    for t in range(3):
        a,b,c=waves(X/size,Y/size,sx,sy,seed+t*31); su=su+a*hi; sx=sx+b*hi/size; sy=sy+c*hi/size; size*=.5; hi=hi*.5
    return np.where(h>.05,np.maximum(h+su,.02),np.maximum(h,0)).astype(np.float32)
def relief(sh,high=56.,tief=1.):
    lv=level(sh); m=metres(sh,lv); s=np.sort(m.ravel()[::7][m.ravel()[::7]>1]); al=m.size//7
    if len(s)<=al/1700: return np.zeros((ROW,COL),np.float32),1.,m
    sea=len(s)<al*97//100; ground=0 if sea else s[len(s)//50]; top=s[len(s)*98//100]
    scale=1/sh.mpp(); rng=max(top-ground,1); high=high if high<70 else 54+34*min(max((rng-900)/1700,0),1); times=min(high/rng,17*min(scale,322/14000))
    return carved(np.maximum(m-ground,0)*times,int((sh.mx+sh.my)*7919)&1023,tief),min(scale/times,1),m
_e=None
def farbe(sh,w=1240,h=900):
    """NASA-Bild der App (EarthBlueMarble-5400.jpg), auf die Seite gelegt, plus Wassermaske."""
    global _e
    if _e is None: _e=np.asarray(Image.open(R+'EarthBlueMarble-5400.jpg').convert('RGB')).astype(np.float32),np.asarray(Image.open(R+'EarthMask.png').convert('RGB')).astype(np.float32)
    x=sh.mx+((np.arange(w)+.5)/w-.5)*PW/sh.scale; y=sh.my+((np.arange(h)+.5)/h-.5)*PH/sh.scale
    lat=(2*np.arctan(np.exp((.5-y)*2*np.pi))-np.pi/2)
    def probe(im,x,lat):
        H,W=im.shape[:2]; u=(x%1)*W-.5; v=(.5-lat/np.pi)*H-.5
        cx,wx=bw(u); cy,wy=bw(v)
        a=sum(im[np.clip(cy+k,0,H-1)]*wy[:,k][:,None,None] for k in range(4)); return sum(a[:,(cx+k)%W]*wx[:,k][None,:,None] for k in range(4))
    return probe(_e[0],x,lat),probe(_e[1],x,lat)
