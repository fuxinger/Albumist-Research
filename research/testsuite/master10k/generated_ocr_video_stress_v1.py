"""Albumist T07/T12 generated stress, no natural photos or native/device claims."""
import collections, concurrent.futures, hashlib, io, json, os, pathlib, shutil, subprocess, tempfile, time, unicodedata
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

def sha(p):
    with open(p,'rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()
def exe(n):
    p=shutil.which(n)
    if not p: raise RuntimeError(n+' unavailable')
    return pathlib.Path(p).resolve()
def version(p):
    return subprocess.check_output([str(p),'-version' if p.name=='ffmpeg' else '--version'],text=True,stderr=subprocess.STDOUT).splitlines()[0]
def edit(a,b):
    d=list(range(len(b)+1))
    for i,x in enumerate(a,1):
        n=[i]
        for j,y in enumerate(b,1): n.append(min(n[-1]+1,d[j]+1,d[j-1]+(x!=y)))
        d=n
    return d[-1]
def norm(s): return ' '.join(unicodedata.normalize('NFC',s).split())
def run():
    te,ff=exe('tesseract'),exe('ffmpeg')
    lang='deu+eng+fra+spa';td=pathlib.Path('/usr/share/tesseract-ocr/5/tessdata')
    font=pathlib.Path('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf')
    pins={str(p.name):sha(p) for p in (te,ff,font,*[td/(x+'.traineddata') for x in lang.split('+')])}
    texts=['München – Größe 42\nBahnsteig 7, 18:25','Café à Paris\nDépart 15:10, étage 2','Receipt 0042\nTotal EUR 18.75','Estación de Málaga\nSeñal número 12']
    variants=('clean','low_contrast','rotated_90','blurred')
    methods={'psm6':'6','psm3':'3','psm11':'11'}
    raw=[];ocr=collections.defaultdict(collections.Counter);ocr_slices=collections.defaultdict(collections.Counter)
    with tempfile.TemporaryDirectory(prefix='albumist-generated-') as tmp:
        d=pathlib.Path(tmp);jobs=[];f=ImageFont.truetype(str(font),34)
        for i,truth in enumerate(texts):
            for k in variants:
                bg,ink=(205,145) if k=='low_contrast' else (255,0)
                im=Image.new('L',(820,260),bg);ImageDraw.Draw(im).multiline_text((32,45),truth,font=f,fill=ink,spacing=15)
                if k=='rotated_90': im=im.transpose(Image.Transpose.ROTATE_90)
                if k=='blurred': im=im.filter(ImageFilter.GaussianBlur(2.0))
                p=d/f'{i}-{k}.png';im.save(p)
                for name,psm in methods.items(): jobs.append((i,k,p,truth,name,psm))
        def ocr_one(j):
            i,k,p,truth,name,psm=j;t=time.perf_counter()
            q=subprocess.run([str(te),str(p),'stdout','--tessdata-dir',str(td),'-l',lang,'--psm',psm],capture_output=True,timeout=25,env={**os.environ,'OMP_THREAD_LIMIT':'1'})
            pred=norm(q.stdout.decode('utf-8',errors='replace')) if q.returncode==0 else ''
            ref=norm(truth)
            return {'case':i,'variant':k,'method':name,'char_errors':edit(ref,pred),'chars':len(ref),'word_errors':edit(ref.split(),pred.split()),'words':len(ref.split()),'exact':int(ref==pred),'runtime_failures':int(q.returncode!=0),'elapsed_ms':round((time.perf_counter()-t)*1000,3),'output':pred}
        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
            for r in pool.map(ocr_one,jobs):
                raw.append({'suite':'T07',**r})
                for target in (ocr[r['method']],ocr_slices[r['method']+'_'+r['variant']]):
                    for key in ('char_errors','chars','word_errors','words','exact','runtime_failures'): target[key]+=r[key]
                    target['cases']+=1
        fps=4;N=32;w=h=64
        a=np.zeros((h,w,3),np.uint8);a[:]=[35,45,190]
        b=np.zeros_like(a);b[:]=[190,40,35]
        checker=np.repeat((((np.indices((h,w)).sum(0)//8)%2)*255).astype(np.uint8)[:,:,None],3,2)
        seqs={
            'hard_cut':([a.copy() if i<16 else b.copy() for i in range(N)],[4.0]),
            'single_flash':([np.full_like(a,255) if i==12 else a.copy() for i in range(N)],[]),
            'same_histogram_cut':([checker.copy() if i<16 else 255-checker for i in range(N)],[4.0]),
            'gradual_fade':([(a.astype(float)*(1-i/(N-1))+b.astype(float)*i/(N-1)).astype(np.uint8) for i in range(N)],[]),
        }
        moving=[]
        for i in range(N):
            z=a.copy();x=(i*2)%48;z[20:40,x:x+12]=[230,230,30];moving.append(z)
        seqs['moving_object']=(moving,[])
        seqs['two_cuts']=([a.copy() if i<10 else b.copy() if i<22 else checker.copy() for i in range(N)],[2.5,5.5])
        vm=collections.defaultdict(collections.Counter);video_slices={}
        for name,(frames,truth) in seqs.items():
            p=d/(name+'.mp4')
            q=subprocess.run([str(ff),'-nostdin','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s','64x64','-r',str(fps),'-i','pipe:0','-c:v','libx264','-pix_fmt','yuv420p','-crf','18','-y',str(p)],input=np.stack(frames).tobytes(),capture_output=True,timeout=25)
            if q.returncode: raise RuntimeError('video encode')
            q=subprocess.run([str(ff),'-nostdin','-v','error','-i',str(p),'-an','-vf','fps=4,scale=64:64,format=rgb24','-f','rawvideo','pipe:1'],capture_output=True,timeout=25)
            if q.returncode or len(q.stdout)!=N*w*h*3: raise RuntimeError('video decode')
            v=np.frombuffer(q.stdout,np.uint8).reshape(N,h,w,3).astype(np.float32)/255
            pix=np.mean(np.abs(np.diff(v,axis=0)),axis=(1,2,3));hist=np.stack([np.concatenate([np.histogram(z[:,:,k],bins=16,range=(0,1))[0]/4096 for k in range(3)]) for z in v]);hd=np.sum(abs(np.diff(hist,axis=0)),axis=1)/6
            # Fixed thresholds, no tuning. Persistence rejects isolated return-to-prior flashes.
            pred={'pixel_diff':[float((i+1)/fps) for i in np.flatnonzero(pix>=.18)],'hist_diff':[float((i+1)/fps) for i in np.flatnonzero(hd>=.30)],'persistent_pixel':[float((i+1)/fps) for i in np.flatnonzero(pix>=.18) if i+2<N and np.mean(abs(v[i+2]-v[i]))>=.18]}
            for arm,pp in pred.items():
                left=list(truth);tp=0
                for z in pp:
                    hits=[(abs(t-z),t) for t in left if abs(t-z)<=.25]
                    if hits: left.remove(min(hits)[1]);tp+=1
                row={'case':name,'method':arm,'tp':tp,'fp':len(pp)-tp,'fn':len(left),'exact':int(sorted(pp)==truth),'encoded_sha256':sha(p),'boundaries':pp,'truth':truth}
                raw.append({'suite':'T12',**row});video_slices[name+'_'+arm]={k:row[k] for k in ('tp','fp','fn','exact')}
                vm[arm].update({k:row[k] for k in ('tp','fp','fn','exact')});vm[arm]['cases']+=1
    o={}
    for k,v in ocr.items(): o[k]={**v,'cer':v['char_errors']/v['chars'],'wer':v['word_errors']/v['words']}
    v={k:{**z,'f1':2*z['tp']/max(1,2*z['tp']+z['fp']+z['fn'])} for k,z in vm.items()}
    payload=json.dumps(raw,sort_keys=True,ensure_ascii=False,allow_nan=False).encode()
    return {'schema':'albumist-local-generated-ocr-video-v1','status':'GENERATED_STRESS_COMPLETE','scope':'T07 generated multilingual print and T12 encoded synthetic sequences; not real document or film accuracy, not iPhone','runtime':{'tesseract':version(te),'ffmpeg':version(ff),'numpy':np.__version__,'pins':pins},'ocr':o,'ocr_slices':{k:dict(z) for k,z in ocr_slices.items()},'video':v,'video_slices':video_slices,'ocr_inputs':len(texts)*len(variants),'video_inputs':len(seqs),'raw_result_sha256':hashlib.sha256(payload).hexdigest(),'source_sha256':sha(__file__),'holdout_used':False,'scientific_admission':False,'raw':raw}
if __name__=='__main__': print(json.dumps(run(),sort_keys=True,ensure_ascii=False,allow_nan=False))
