import json,sys,hashlib,itertools
from collections import Counter
from pathlib import Path
import cv2 as cv, numpy as np
from probe import render,detect,evaluate,Q
p=Path(sys.argv[1]);d=json.loads(p.read_text());rows=d['rows'];assert len(rows)==960 and len({(r['scene'],r['style'],r['query']) for r in rows})==960
assert len(d['image_hashes'])==120
for style in ('all','clean','jpeg','tint','occluded','tint_occluded'):
    s=[r for r in rows if style=='all' or r['style']==style]
    for m in ('bag','closed','open'):
        a=[r['answers'][m] for r in s];t=[r['truth'] for r in s];n=sum(v is None for v in a);c=sum(v is not None and v==w for v,w in zip(a,t));assert d['summary'][style][m]==dict(correct=c,wrong=len(s)-n-c,unknown=n)
# Stress independent of initial gray sentinel: erase one object using background-colored cover.
# Latent truths are still generator truths; a pixel-only detector cannot distinguish removal from no object.
rows2=[]
for hidden_color,shape,cover in itertools.product(('red','blue'),('square','circle'),('background','gray','white')):
    a=[dict(color='red',shape=shape,x=40,y=80,r=20),dict(color='blue',shape='circle' if shape=='square' else 'square',x=120,y=80,r=20)]
    im=render(a,'clean');o=next(x for x in a if x['color']==hidden_color);x,y=o['x'],o['y'];c={'background':240,'gray':125,'white':255}[cover];cv.rectangle(im,(x-25,y-25),(x+25,y+25),(c,c,c),-1)
    obs,missing=detect(im);q=hidden_color+'_'+o['shape'];answers={m:evaluate(obs,q,m,missing) for m in ('bag','closed','open')}
    rows2.append(dict(hidden=hidden_color,shape=o['shape'],cover=cover,query=q,truth=True,missing=missing,answers=answers))
# Distinct captures in one album: combining labels across media does not prove co-presence.
# Two images separately contain one visible object. Same-image predicate must require common provenance.
media=[]
for c,s in [('red','circle'),('blue','square')]:
    a=render([dict(color=c,shape=s,x=80,y=80,r=20)],'clean');obs,_=detect(a);media.append(obs)
flat=[o for os in media for o in os];co={'flat_color_presence':all(any(o['color']==c for o in flat) for c in ('red','blue')),'same_image_co_presence':any(all(any(o['color']==c for o in os) for c in ('red','blue')) for os in media),'flattened_red_square_bag':evaluate(flat,'red_square','bag'),'same_object_red_square':evaluate(flat,'red_square','closed')}
assert co=={'flat_color_presence':True,'same_image_co_presence':False,'flattened_red_square_bag':True,'same_object_red_square':False}
out={'input_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'metric_check':'PASS 18 aggregate cells and unique query keys','stress':rows2,'stress_open_wrong':sum(r['answers']['open'] is False for r in rows2),'stress_open_unknown':sum(r['answers']['open'] is None for r in rows2),'cross_media':co}
Path(sys.argv[2]).write_text(json.dumps(out,indent=2)); print(json.dumps({k:v for k,v in out.items() if k!='stress'},indent=2))
