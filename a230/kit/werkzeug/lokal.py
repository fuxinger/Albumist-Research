#!/usr/bin/env python3
"""Stück hier rechnen, ohne GitHub.  python3 lokal.py <url> <von> <bis> <ziel.mp4> [--fps 15] [--proben 2] [--dpr 0.75] [--prozesse 2] [--b 402] [--h 874]
Richtwert (2 Prozesse, Rechner frei): 0,75-fach mit 2 Proben rund 0,4 s je Bild; 1,5-fach mit 4 Proben rund 2,6 s je Bild."""
import argparse,subprocess as sp,os,shutil,sys,time
a=argparse.ArgumentParser(); a.add_argument('url'); a.add_argument('von',type=float); a.add_argument('bis',type=float); a.add_argument('ziel'); a.add_argument('--fps',type=float,default=15); a.add_argument('--proben',default='2'); a.add_argument('--dpr',default='0.75'); a.add_argument('--prozesse',default='2'); a.add_argument('--b',default='402'); a.add_argument('--h',default='874'); A=a.parse_args()
d=os.path.abspath(A.ziel)+'.bilder'; shutil.rmtree(d,ignore_errors=True); os.makedirs(d); n=round((A.bis-A.von)*A.fps); open(d+'.zeiten','w').write(' '.join(f'{A.von+i/A.fps:.5f}:{i:05d}' for i in range(n))); t=time.time(); hier=os.path.dirname(os.path.abspath(__file__))
r=sp.run(['node',hier+'/render.js',A.url,A.b,A.h,A.dpr,A.proben,d,A.prozesse,'@'+d+'.zeiten'],capture_output=True,text=True); f=[x for x in (r.stdout+r.stderr).split('\n') if 'FEHLER' in x or 'ABBRUCH' in x]
if f: print('\n'.join(f[:6]))
r=sp.run(['ffmpeg','-v','error','-y','-framerate',str(A.fps),'-i',d+'/%05d.jpg','-vf','crop=trunc(iw/2)*2:trunc(ih/2)*2:0:0','-c:v','libx264','-crf','14','-preset','fast','-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709',A.ziel],capture_output=True,text=True); print(r.stderr[-300:],A.ziel,n,'Bilder in',round(time.time()-t),'s'); shutil.rmtree(d); os.remove(d+'.zeiten')
