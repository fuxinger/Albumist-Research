#!/usr/bin/env python3
"""Ton mischen und unter ein Video legen.   python3 ton.py <liste.py> <dauer s> <ziel.wav> [<bild.mp4> <fertig.mp4>]
liste.py enthält  ton=[dict(t=0.4,n='coverOpens'), dict(t=1,n='summerHills',db=-3,bis=9,ein=1.5,aus=2), dict(t=2,n='music',ab=18.6,bis=28,db=-4,ein=.4,aus=2)]
 t = Beginn (s im Film), n = Datei in kit/ton (ohne .wav) oder Pfad, db = lauter/leiser gegenüber dem Grundpegel, bis = Ende (Flächen laufen sonst nur einmal; mit bis werden sie nahtlos wiederholt),
 ab = Stelle in der Datei, ein/aus = Ein- und Ausblenden (s), lr = -1 links … 1 rechts, tempo = Tonhöhe/Tempo (1 = original), huelle=[[t,db],…] = Lautstärke über die Zeit.
Grundpegel: Flächen leise (-33 dB), Musik -23 dB, kurze Geräusche mit Spitze -13 dB. Am Ende weiche Begrenzung bei -1 dB."""
import sys,wave,os,subprocess as sp,numpy as np,runpy
K=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../ton/'); R=48000; FL={'brook','cabin','cicadas','cityBells','crickets','evening','garden','gulls','leaves','park','songbirds','square','summerHills','waterfall','waves','wind'}
def lies(n):
    w=wave.open(n if os.path.exists(n) else K+n+'.wav'); return np.frombuffer(w.readframes(w.getnframes()),np.int16).reshape(-1,2).astype(np.float32)/32768
def grund(n,a):
    rms=20*np.log10(np.sqrt((a**2).mean())+1e-9); pk=20*np.log10(abs(a).max()+1e-9); return -33-rms if n in FL else -23-rms if n=='music' else -13-pk
def mische(ton,dauer):
    N=int(dauer*R); aus=np.zeros((N,2),np.float32)
    for c in ton:
        n=c['n']; a=lies(n); g=grund(n,a)+c.get('db',0); q=c.get('tempo',1)
        if q!=1: x=np.arange(0,len(a)-1,q); a=np.stack([np.interp(x,np.arange(len(a)),a[:,k]) for k in(0,1)],1).astype(np.float32)
        a=a[int(c.get('ab',0)*R):]
        if 'bis' in c:
            L=int((c['bis']-c['t'])*R)
            if len(a)<L and n!='music':
                u=int(.1*R); f=np.linspace(0,1,u,dtype=np.float32)[:,None]; b=a.copy()
                while len(b)<L: b[-u:]=b[-u:]*(1-f)+a[:u]*f; b=np.concatenate([b,a[u:]])
                a=b
            a=a[:L]
        a=a.copy(); e=int(c.get('ein',.004)*R); z=int(c.get('aus',.02 if 'bis' not in c else .4)*R); e=min(e,len(a)); z=min(z,len(a))
        if e: a[:e]*=np.sin(np.linspace(0,np.pi/2,e,dtype=np.float32))[:,None]
        if z: a[len(a)-z:]*=np.cos(np.linspace(0,np.pi/2,z,dtype=np.float32))[:,None]
        if 'huelle' in c: h=np.array(c['huelle'],float); a*=10**(np.interp(c['t']+np.arange(len(a))/R,h[:,0],h[:,1])[:,None].astype(np.float32)/20)
        p=c.get('lr',0); a*=10**(g/20); a[:,0]*=min(1,1-p); a[:,1]*=min(1,1+p); s=int(round(c['t']*R)); s0=max(0,-s); s=max(0,s); m=min(N-s,len(a)-s0)
        if m>0: aus[s:s+m]+=a[s0:s0+m]
    t=.89; x=abs(aus); return np.sign(aus)*np.where(x<.6,x,.6+(t-.6)*np.tanh((x-.6)/(t-.6)))
if __name__=='__main__':
    d=runpy.run_path(sys.argv[1]); D=float(sys.argv[2]); a=mische(d['ton'],D); w=wave.open(sys.argv[3],'wb'); w.setparams((2,2,R,0,'NONE','')); w.writeframes((a*32767).astype(np.int16).tobytes()); w.close()
    s=[20*np.log10(np.sqrt((a[i*R:(i+1)*R]**2).mean())+1e-6) for i in range(int(D))]; print('Pegel je Sekunde (dB):',' '.join(f'{x:.0f}' for x in s))
    if len(sys.argv)>5: sp.run(['ffmpeg','-v','error','-y','-i',sys.argv[4],'-i',sys.argv[3],'-map','0:v','-map','1:a','-c:v','libx264','-crf','19','-preset','medium','-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-c:a','aac','-b:a','192k','-movflags','+faststart','-shortest',sys.argv[5]],check=True); print(sys.argv[5],os.path.getsize(sys.argv[5])//1024,'KB')
