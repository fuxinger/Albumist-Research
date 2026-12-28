#!/usr/bin/env python3
"""Kontaktabzug und Sprungsucher.  python3 blatt.py <video> <ziel.jpg> [Bilder=20] [von] [bis]
Schreibt die Bilder mit Zeit auf ein Blatt (höchstens 2000 breit) und nennt die Stellen, an denen sich zwei Nachbarbilder viel stärker unterscheiden als davor und danach (Sprung, Aufblitzen, Ruckeln)."""
import sys,subprocess as sp,numpy as np
from PIL import Image,ImageDraw
v,z=sys.argv[1:3]; n=int(sys.argv[3]) if len(sys.argv)>3 else 20; q=sp.run(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=width,height,r_frame_rate:format=duration','-of','csv=p=0',v],capture_output=True,text=True).stdout.split(); w,h,f=q[0].split(',')[:3]; w,h=int(w),int(h); f=eval(f); D=float(q[1]); a=float(sys.argv[4]) if len(sys.argv)>4 else 0; b=float(sys.argv[5]) if len(sys.argv)>5 else D
r=sp.run(['ffmpeg','-v','error','-ss',str(a),'-t',str(b-a),'-i',v,'-vf','scale=120:-2:flags=area','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout; H=round(120*h/w/2)*2; x=np.frombuffer(r,np.uint8).reshape(-1,H,120,3).astype(np.int16); d=np.abs(np.diff(x,axis=0)).mean((1,2,3)); N=len(d)
u=np.array([max(d[i]-max(np.median(np.r_[d[max(0,i-6):i],d[i+1:i+7]]),.25)*2.2,0) for i in range(N)]); s=[i for i in np.argsort(-u)[:8] if u[i]>.6]; print(f'{D:.2f} s, {len(x)} Bilder; Sprünge bei:',', '.join(f'{a+(i+1)/f:.2f}s ({d[i]:.1f} statt {np.median(np.r_[d[max(0,i-6):i],d[i+1:i+7]]):.1f})' for i in sorted(s)) or 'keine'); st=[i for i in range(1,N-8) if d[i:i+8].max()<.02]; print('Stillstand ab:',f'{a+st[0]/f:.2f}s' if st else 'nirgends')
sp_=min(n,10); ze=(n+sp_-1)//sp_; bw=min(200,2000//sp_); bh=round(bw*h/w); o=Image.new('RGB',(bw*sp_,bh*ze))
for k in range(n):
    t=a+(b-a)*(k+.5)/n; p=sp.run(['ffmpeg','-v','error','-ss',f'{t:.3f}','-i',v,'-frames:v','1','-vf',f'scale={bw}:{bh}:flags=area','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
    if len(p)<bw*bh*3: continue
    im=Image.frombytes('RGB',(bw,bh),p[:bw*bh*3]); o.paste(im,(bw*(k%sp_),bh*(k//sp_))); ImageDraw.Draw(o).text((bw*(k%sp_)+4,bh*(k//sp_)+bh-14),f'{t:.1f}s',fill=(255,60,40))
o.save(z,quality=90)
