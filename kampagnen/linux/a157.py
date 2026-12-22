"""Synthetic locations only. python3 a157.py cities.zip [orte-v1.json]"""
import hashlib, json, random, sys, zipfile
from pathlib import Path
import numpy as np

def catalog(path,archive):
    small={}
    for d in json.loads(path.read_text(encoding='utf8'))['destinations']:
        for c in [d['city'],*d['neighbors']]:
            small[c['id']]=(c['lat'],c['lon'])
    with zipfile.ZipFile(archive) as z:
        data=[r.split('\t') for r in z.read('cities15000.txt').decode().splitlines()]
    big=dict(small)
    for r in sorted(data,key=lambda r:(-int(r[14]),int(r[0])))[:1500]:
        big.setdefault(int(r[0]),(float(r[4]),float(r[5])))
    return list(small.values()),list(big.values())

def distances(points):
    a,b=np.radians(np.array(points)).T
    h=np.sin((a[:,None]-a)/2)**2+np.outer(np.cos(a),np.cos(a))*np.sin((b[:,None]-b)/2)**2
    return 12742000*np.arcsin(np.sqrt(np.clip(h,0,1)))

def groups(matrix,edges,order,signature,full):
    # Only two different groups are needed to disprove uniqueness.
    found=set()
    n=len(signature)
    def extend(path):
        i=len(path)
        if i==n:
            found.add(tuple(sorted(path)))
            return
        for v in np.flatnonzero(matrix[path[-1]]==signature[i-1,i]):
            if v in path: continue
            if full and any(matrix[u,v]!=signature[j,i] for j,u in enumerate(path[:-1])): continue
            extend(path+[int(v)])
            if len(found)>1: return
    lo,hi=np.searchsorted(edges,[signature[0,1],signature[0,1]+1])
    for index in order[lo:hi]:
        u,v=divmod(int(index),len(matrix))
        if u!=v: extend([u,v])
        if len(found)>1: break
    return found

def verify(found,route):
    if not found or (len(found)==1 and tuple(sorted(route)) not in found):
        raise ValueError('missing or wrong unique group')
    return len(found)==1

def run(points,trips):
    d=distances(points)
    print('cities',len(points))
    for scale in [1,100,1000,5000]:
        m=np.floor(d/scale+.5).astype(np.int32)
        order=m.ravel().argsort()
        edges=m.ravel()[order]
        for n in (3,5,10,20):
            totals=[0,0]
            for t in trips:
                route=t[:n]
                sig=m[np.ix_(route,route)]
                for full in (False,True):
                    totals[full]+=verify(groups(m,edges,order,sig,full),route)
            print(scale,n,*totals,flush=True)

if __name__=='__main__':
    archive=Path(sys.argv[1])
    path=Path(sys.argv[2]) if len(sys.argv)>2 else Path(__file__).parent/'orte/orte-v1.json'
    print('SHA256',*[hashlib.sha256(p.read_bytes()).hexdigest() for p in (archive,path)])
    small,big=catalog(path,archive)
    rng=random.Random(157)
    trips=[rng.sample(range(len(small)),20) for _ in range(100)]
    for points in (small,big): run(points,trips)

def replay():
    # Three single-day visits to a named destination within 5 km.
    # A mutant checks only the last gap, instead of the full span.
    def result(gaps):
        return sum(gaps)<=365, max(gaps)<=365
    bad=[(a,b) for a in range(120,250,10) for b in range(120,250,10)
         if result((a,b))==(False,True)]
    templates={(200,200) for gaps in bad if result(gaps)==result((200,200))}
    if len(templates)!=1 or not bad or result((100,100))!=(True,True):
        raise ValueError('replay failed')
    print('Replay',len(bad),'->',len(templates),'template')

if __name__=='__main__':
    replay()
