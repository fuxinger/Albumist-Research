# Freie Fotos groß rechnen (Real-ESRGAN general x4v3, BSD-3), Tiefe (Depth Anything V2 Small, Apache 2.0) und Ebenen:
#   <n>.jpg   Foto, 1800 lang      <n>-t.png  Tiefe 8 bit (weiß = nah)
#   <n>-h.jpg Hintergrund ohne das Vordere (aufgefüllt, halbe Größe)   <n>-v.webp Vorderes mit Transparenz (1200 lang)
import cv2,numpy as np,onnxruntime as ort,sys,time,os
P='/tmp/h/fotos/'; Z='/tmp/h/kit/foto/'
o=ort.SessionOptions(); o.intra_op_num_threads=int(os.environ.get('F','2'))
SR=ort.InferenceSession('/tmp/h/modell/sr.onnx',o); DA=ort.InferenceSession('/tmp/h/modell/da2s.onnx',o); i0=SR.get_inputs()[0].name
M=np.array([.485,.456,.406],np.float32); S=np.array([.229,.224,.225],np.float32)
def hoch(im):
    h,w=im.shape[:2]; T=128; Q=8; out=np.zeros((h*4,w*4,3),np.uint8); pad=cv2.copyMakeBorder(im,Q,T,Q,T,cv2.BORDER_REFLECT)
    for y in range(0,h,T-2*Q):
        for x in range(0,w,T-2*Q):
            a=pad[y:y+T,x:x+T].astype(np.float32).transpose(2,0,1)[None]/255; r=SR.run(None,{i0:a})[0][0].transpose(1,2,0); r=(r.clip(0,1)*255+.5).astype(np.uint8)[Q*4:-Q*4,Q*4:-Q*4]
            e=out[y*4:y*4+r.shape[0],x*4:x*4+r.shape[1]]; e[:]=r[:e.shape[0],:e.shape[1]]
    return out
def guided(I,p,r,e):
    b=lambda x:cv2.boxFilter(x,-1,(r*2+1,)*2); m,q=b(I),b(p); a=(b(I*p)-m*q)/(b(I*I)-m*m+e); c=q-a*m; return b(a)*I+b(c)
el=lambda r:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(r,r))
def eins(n):
    t=time.time(); f=P+('l/' if os.path.exists(P+'l/'+n+'.jpg') else 'm/')+n+'.jpg'; im=cv2.cvtColor(cv2.imread(f),cv2.COLOR_BGR2RGB); h,w=im.shape[:2]
    k=1800/max(w,h); W,H=round(w*k),round(h*k); g=cv2.resize(hoch(im),(W,H),interpolation=cv2.INTER_AREA); p=cv2.resize(im,(W,H),interpolation=cv2.INTER_LANCZOS4)
    g=cv2.addWeighted(g,.74,p,.26,0); cv2.imwrite(Z+n+'.jpg',cv2.cvtColor(g,cv2.COLOR_RGB2BGR),[1,92])
    tw,th=[int(round(v*770/max(w,h)/14))*14 for v in(w,h)]; a=(cv2.resize(im,(tw,th),interpolation=cv2.INTER_AREA).astype(np.float32)/255-M)/S
    d=DA.run(None,{'pixel_values':a.transpose(2,0,1)[None]})[0][0]; w2,h2=round(w*1200/max(w,h)),round(h*1200/max(w,h)); sm=cv2.resize(g,(w2,h2),interpolation=cv2.INTER_AREA); gr=cv2.cvtColor(sm,cv2.COLOR_RGB2GRAY).astype(np.float32)/255
    d=cv2.resize(d,(w2,h2),interpolation=cv2.INTER_CUBIC); lo,hi=np.percentile(d,1),np.percentile(d,99); d=np.clip((d-lo)/(hi-lo),0,1).astype(np.float32)
    d=np.clip(guided(gr,d,6,.004),0,1).astype(np.float32)
    for r in(19,11,7):
        lo,hi=cv2.erode(d,el(r)),cv2.dilate(d,el(r)); step=hi-lo; d=np.where(step>.13,np.where(d-lo>.45*step,hi,lo),d).astype(np.float32); d=cv2.medianBlur((d*255).astype(np.uint8),5).astype(np.float32)/255
    d=cv2.GaussianBlur(cv2.bilateralFilter(d,9,.06,4),(0,0),.7); cv2.imwrite(Z+n+'-t.png',(d*255+.5).astype(np.uint8))
    # Ebenen: vorn = Otsu auf der Tiefe, mit weicher Kante; dahinter aufgefuellt
    q=(d*255).astype(np.uint8); s,_=cv2.threshold(q,0,255,cv2.THRESH_BINARY|cv2.THRESH_OTSU); v=(q>s).astype(np.uint8); v=cv2.morphologyEx(v,cv2.MORPH_OPEN,el(5)); al=cv2.GaussianBlur(v.astype(np.float32),(0,0),1.1)
    al=np.clip(guided(gr,al,4,.0008),0,1); __import__('PIL.Image').Image.fromarray(np.dstack([sm,(al*255).astype(np.uint8)])).save(Z+n+'-v.webp',quality=88,alpha_quality=95,method=3)
    hw,hh=w2//2,h2//2; mk=cv2.dilate(cv2.resize(v,(hw,hh),interpolation=cv2.INTER_NEAREST),el(13)); kl=cv2.resize(sm,(hw,hh),interpolation=cv2.INTER_AREA); hg=cv2.inpaint(kl,mk,7,cv2.INPAINT_TELEA) if mk.mean()<.93 else kl
    cv2.imwrite(Z+n+'-h.jpg',cv2.cvtColor(hg,cv2.COLOR_RGB2BGR),[1,90]); print(n,(W,H),'vorn',round(float(v.mean()),2),round(time.time()-t,1),flush=True)
if __name__=='__main__':
    for n in sys.argv[1:]: 
        if not os.path.exists(Z+n+'-h.jpg'): eins(n)
