import cv2 as cv, numpy as np, json, hashlib, sys, time
from pathlib import Path
import skimage, sklearn, importlib.util, scipy
from skimage.metrics import structural_similarity
cv.setNumThreads(1)
base=Path(__file__).resolve().parent
ann=json.loads((base/'annotations.json').read_text())
paths={'sk':Path(sklearn.__file__).parent/'datasets/images','gr':Path(importlib.util.find_spec('gradio').origin).parent/'media_assets/images','mp':Path(importlib.util.find_spec('matplotlib').origin).parent/'mpl-data/sample_data','':Path(skimage.__file__).parent/'data'}
def load(name):
    key,n=name.split(':',1) if ':' in name else ('',name)
    raw=(paths[key]/n).read_bytes(); im=cv.imdecode(np.frombuffer(raw,np.uint8),cv.IMREAD_COLOR);assert im is not None
    return im,hashlib.sha256(raw).hexdigest()
def gray(a):return cv.cvtColor(a,cv.COLOR_BGR2GRAY).astype(np.float32)
def grad(a):
    g=gray(a); return cv.Sobel(g,cv.CV_32F,1,0)**2+cv.Sobel(g,cv.CV_32F,0,1)**2
def unit(a):
    a=np.maximum(a.astype(np.float64),0);return (a+1e-9)/(a.sum()+a.size*1e-9)
def sal(a):
    g=cv.resize(gray(a),(64,64),interpolation=cv.INTER_AREA);f=np.fft.fft2(g);L=np.log(np.abs(f)+1e-8);r=L-cv.blur(L,(3,3));s=np.abs(np.fft.ifft2(np.exp(r+1j*np.angle(f))))**2;s=cv.GaussianBlur(s,(7,7),2.5);return unit(cv.resize(s,(a.shape[1],a.shape[0]),interpolation=cv.INTER_LINEAR))
def center(h,w):
    y,x=np.mgrid[0:h,0:w];return unit(np.exp(-((x/w-.5)**2+(y/h-.5)**2)/(2*.22**2)))
def patch(c,n=320):
    w=round(n*.24);x=round(c[0]*n-w/2);y=round(c[1]*n-w/2);assert x>=0 and y>=0 and x+w<=n and y+w<=n
    m=np.zeros((n,n),np.float32);m[y:y+w,x:x+w]=1;return m,(x,y,x+w,y+w)
def change(a,box,kind,amount,noise):
    x,y,x1,y1=box; w=x1-x;v=a[y:y1,x:x1].astype(np.float32)
    if kind=='blur': z=cv.GaussianBlur(v,(0,0),amount)
    elif kind=='noise':z=v+noise*amount
    else:z=v+amount
    z=np.clip(z,0,255); yy,xx=np.mgrid[0:w,0:w]; edge=np.minimum.reduce([xx,yy,w-1-xx,w-1-yy]);alpha=np.clip(edge/6,0,1)[...,None];b=a.copy();b[y:y1,x:x1]=np.rint(v*(1-alpha)+z*alpha).astype(np.uint8);return b
NR=['laplacian','tenengrad','smoothed_gradient','candidate_saliency_gradient']
FR=['ssim_uniform','ssim_center','ssim_saliency','ssim_oracle']
METHODS=NR+FR
def measures(a,b,weights):
    g=gray(b);e=grad(b);sm=cv.GaussianBlur(b,(5,5),1.2);q={'laplacian':float(cv.Laplacian(g,cv.CV_32F).var()),'tenengrad':float(e.mean()),'smoothed_gradient':float(grad(sm).mean()),'candidate_saliency_gradient':float((sal(b)*grad(sm)).sum())}
    _,ss=structural_similarity(gray(a),g,data_range=255,full=True)
    for k,w in weights.items():q[k]=float((ss*w).sum())
    return q

def crop_boxes(w,h,aspect):
    cw=min(w,round(h*aspect));ch=min(h,round(w/aspect));assert cw>0 and ch>0
    return list(dict.fromkeys((int(round((w-cw)*i/20)),int(round((h-ch)*i/20))) for i in range(21))),cw,ch

def coverage(box,target):
    x,y,x1,y1=box;a,b,c,d=target;return max(0,min(x1,c)-max(x,a))*max(0,min(y1,d)-max(y,b))/((c-a)*(d-b))
def crop(a,target,aspect):
    h,w=a.shape[:2];xy,cw,ch=crop_boxes(w,h,aspect); s=sal(a);e=unit(grad(a));yy,xx=np.mgrid[0:h,0:w]; sx=float((xx*s).sum());sy=float((yy*s).sum());target=[target[0]*w,target[1]*h,target[2]*w,target[3]*h];cand=[]
    for x,y in xy:
        box=(x,y,x+cw,y+ch);rx=(sx-x)/cw;ry=(sy-y)/ch;third=min((rx-u)**2+(ry-v)**2 for u in (1/3,2/3) for v in (1/3,2/3));cand.append({'box':box,'coverage':coverage(box,target),'scores':{'center':-((x+cw/2-w/2)**2+(y+ch/2-h/2)**2),'gradient':float(e[y:y+ch,x:x+cw].sum()),'saliency':float(s[y:y+ch,x:x+cw].sum()),'thirds':-third}})
    choices={m:max(range(len(cand)),key=lambda i:cand[i]['scores'][m]) for m in cand[0]['scores']};return {'image_shape':[h,w],'target':target,'candidates':cand,'choices':choices,'max_coverage':max(c['coverage'] for c in cand)}

def run():
    rng=np.random.default_rng(241245);rows=[];crops=[];manifest=[];start=time.perf_counter()
    for a in ann:
        orig,sha=load(a['name']);manifest.append({'name':a['name'],'sha256':sha,'shape':list(orig.shape)});im=cv.resize(orig,(320,320),interpolation=cv.INTER_AREA);m,box=patch(a['detail']);_,bg=patch(a['context']);assert box[2]<=bg[0] or bg[2]<=box[0] or box[3]<=bg[1] or bg[3]<=box[1]
        weights={'ssim_uniform':unit(np.ones((320,320))),'ssim_center':center(320,320),'ssim_saliency':sal(im),'ssim_oracle':unit(m)}
        for kind,amount in [('blur',2),('blur',5),('noise',12),('noise',30),('exposure',60),('exposure',110)]:
            noise=rng.normal(size=(box[2]-box[0],box[3]-box[1],3)).astype(np.float32);pair=[]
            for label,p in [('detail',box),('context',bg)]:
                b=change(im,p,kind,amount,noise);pair.append({'region':label,'rmse':float(np.sqrt(np.mean((im.astype(np.float32)-b.astype(np.float32))**2))),'scores':measures(im,b,weights)})
            rows.append({'name':a['name'],'kind':kind,'amount':amount,'pair':pair})
        for ratio in [(9,16),(16,9)]:
            # Preserve aspect, cap longest side for compute; no squashing for crops.
            h,w=orig.shape[:2];f=min(1,640/max(h,w));image=cv.resize(orig,(round(w*f),round(h*f)),interpolation=cv.INTER_AREA);crops.append({'name':a['name'],'aspect':list(ratio),**crop(image,a['box'],ratio[0]/ratio[1])})
    def stats(rr,method):
        diff=np.array([r['pair'][1]['scores'][method]-r['pair'][0]['scores'][method] for r in rr]);tol=1e-8;return {'correct':int((diff>tol).sum()),'wrong':int((diff< -tol).sum()),'tie':int((abs(diff)<=tol).sum())}
    summary={k:{m:stats([r for r in rows if k=='all' or r['kind']==k],m) for m in METHODS} for k in ('all','blur','noise','exposure')}
    cropstats={m:{'mean_coverage':float(np.mean([r['candidates'][r['choices'][m]]['coverage'] for r in crops])),'mean_regret':float(np.mean([r['max_coverage']-r['candidates'][r['choices'][m]]['coverage'] for r in crops])),'worst_coverage':float(min(r['candidates'][r['choices'][m]]['coverage'] for r in crops)),'at_optimum':sum(abs(r['max_coverage']-r['candidates'][r['choices'][m]]['coverage'])<1e-8 for r in crops)} for m in crops[0]['choices']}
    out={'seed':241245,'versions':{'opencv':cv.__version__,'numpy':np.__version__,'skimage':skimage.__version__,'scipy':scipy.__version__},'manifest':manifest,'rows':rows,'crops':crops,'summary':summary,'cropstats':cropstats,'seconds':time.perf_counter()-start}
    Path(sys.argv[1]).write_text(json.dumps(out,indent=2));print(json.dumps({k:out[k] for k in ('summary','cropstats','seconds')},indent=2))
if __name__=='__main__':run()
