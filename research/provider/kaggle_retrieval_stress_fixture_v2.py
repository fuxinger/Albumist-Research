# Deterministic generated near-duplicate retrieval stress panel. No real media.
import hashlib, io, random
import numpy as np
from PIL import Image, ImageDraw, ImageOps, ImageEnhance, ImageFilter
N=32
SLICES=('rotate_exposure','crop_gray','jpeg_blur','occlusion_shift')
Q=N*len(SLICES)
NONCE='r2stress1612'

def fixtures():
    gallery=[];queries=[];labels=[]
    hues=['#b92230','#2689c8','#319a45','#e1a823']
    for i in range(N):
        s=i//8;c=(i//2)%4;rng=random.Random(2026121607+i)
        bg=Image.new('RGB',(224,224),(226,225,222));d=ImageDraw.Draw(bg)
        for _ in range(45):
            x,y=rng.randrange(224),rng.randrange(224)
            col=tuple(rng.randrange(140,245) for _ in range(3))
            d.rectangle((x,y,x+rng.randrange(4,17),y+rng.randrange(4,13)),fill=col)
        if s==0:d.rectangle((56,56,168,168),fill=hues[c])
        elif s==1:d.ellipse((48,48,176,176),fill=hues[c])
        elif s==2:d.polygon([(112,42),(40,175),(184,175)],fill=hues[c])
        else:d.polygon([(112,42),(182,112),(112,182),(42,112)],fill=hues[c])
        # Same shape/hue has two independent texture identities. No explicit ID glyph.
        for _ in range(8):
            x,y=rng.randrange(72,152),rng.randrange(86,138)
            d.ellipse((x,y,x+7,y+7),fill=tuple(rng.randrange(20,220) for _ in range(3)))
        gallery.append(bg)
        rot=ImageEnhance.Brightness(bg.rotate(17 if i%2 else -17,resample=Image.Resampling.BICUBIC,fillcolor=(226,225,222))).enhance(.66 if i%2 else 1.24)
        crop=ImageOps.grayscale(bg.crop((24,16,203,205)).resize((224,224),Image.Resampling.BICUBIC)).convert('RGB')
        with io.BytesIO() as buf:
            bg.filter(ImageFilter.GaussianBlur(1.7)).save(buf,format='JPEG',quality=20)
            buf.seek(0);jpeg=Image.open(buf).convert('RGB').copy()
        shift=Image.new('RGB',bg.size,(226,225,222));shift.paste(bg,(13,-9));ImageDraw.Draw(shift).rectangle((90,90,144,142),fill=(188,188,188))
        queries.extend((rot,crop,jpeg,shift));labels.extend([i]*len(SLICES))
    images=gallery+queries
    assert len(images)==N+Q and len({hashlib.sha256(im.tobytes()).hexdigest() for im in images})==N+Q
    return images,labels

def rank_metrics(scores,labels):
    assert scores.shape==(Q,N) and np.isfinite(scores).all()
    ranks=np.argsort(-scores,axis=1,kind='stable');expected=np.asarray(labels)
    pos=np.argmax(ranks==expected[:,None],axis=1)+1
    return dict(identity_top1=int(np.sum(pos==1)),identity_top5=int(np.sum(pos<=5)),
        shape_top1=int(np.sum(ranks[:,0]//8==expected//8)),mrr=float(np.mean(1/pos)),
        ranks=ranks.tolist(),slice_top1=[int(np.sum(pos[k::len(SLICES)]==1)) for k in range(len(SLICES))])

def fuse(mats):
    s=np.zeros((Q,N))
    for a in mats:s+=1/(np.argsort(np.argsort(-a,axis=1,kind='stable'),axis=1)+1)
    return s/len(mats)

def classical(images):
    dh=[];ph=[];hist=[];hog=[];pix=[]
    k=np.arange(32);D=np.cos(np.pi*(k[None,:]+.5)*k[:,None]/32);D[0]/=np.sqrt(2)
    for im in images:
        a=np.asarray(im.convert('L').resize((9,8),Image.Resampling.LANCZOS));dh.append((a[:,1:]>a[:,:-1]).ravel())
        a=np.asarray(im.convert('L').resize((32,32),Image.Resampling.LANCZOS),dtype=float)
        p=(D@a@D.T)[:8,:8].ravel()[1:];ph.append(p>np.median(p))
        a=a.ravel()-a.mean();pix.append(a/max(np.linalg.norm(a),1e-12))
        v=np.asarray(im.resize((56,56)),dtype=np.int32)//32
        h=np.bincount((v[:,:,0]*64+v[:,:,1]*8+v[:,:,2]).ravel(),minlength=512).astype(float);hist.append(np.sqrt(h/max(h.sum(),1)))
        a=np.asarray(im.convert('L').resize((64,64),Image.Resampling.LANCZOS),dtype=float)
        gy,gx=np.gradient(a);mag=np.hypot(gx,gy);bins=np.floor((np.arctan2(gy,gx)%np.pi)*(8/np.pi)).astype(int)%8
        cells=np.array([[np.bincount(bins[y:y+8,x:x+8].ravel(),weights=mag[y:y+8,x:x+8].ravel(),minlength=8) for x in range(0,64,8)] for y in range(0,64,8)])
        blocks=[]
        for y in range(7):
            for x in range(7):
                b=cells[y:y+2,x:x+2].ravel();b=b/max(np.linalg.norm(b),1e-12);b=np.minimum(b,.2);blocks.extend(b/max(np.linalg.norm(b),1e-12))
        b=np.asarray(blocks);hog.append(b/max(np.linalg.norm(b),1e-12))
    def ham(v):
        v=np.asarray(v);return 1-np.mean(v[N:,None,:]!=v[None,:N,:],axis=-1)
    def dot(v):
        v=np.asarray(v);return v[N:]@v[:N].T
    s=dict(dhash=ham(dh),phash=ham(ph),histogram=dot(hist),hog=dot(hog),pixel_corr=dot(pix))
    s['classical_fusion']=fuse(list(s.values()))
    return s

def fixture_test():
    images,labels=fixtures();s=classical(images);perfect=np.eye(N)[labels]
    assert rank_metrics(perfect,labels)['identity_top1']==Q
    assert rank_metrics(perfect,labels)['slice_top1']==[N]*len(SLICES)
    assert np.array_equal(fuse([perfect]),fuse([perfect,perfect]))
    assert all(a.shape==(Q,N) and np.isfinite(a).all() for a in s.values())
    images2,labels2=fixtures();assert labels==labels2 and all(a.tobytes()==b.tobytes() for a,b in zip(images,images2))
    return images,labels,s
