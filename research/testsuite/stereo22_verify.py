#!/usr/bin/env python3
"""Fresh local replay of pinned Stereo22; no downloads, not scientific acceptance."""
import argparse, hashlib, itertools, json, subprocess, sys
from pathlib import Path

PINS = {
    'motorcycle_left.png': 'db18e9c4157617403c3537a6ba355dfeafe9a7eabb6b9b94cb33f6525dd49179',
    'motorcycle_right.png': '5fc913ae870e42a4b662314bc904d1786bcad8e2f0b9b67dba5a229406357797',
    'brick.png': '7966caf324f6ba843118d98f7a07746d22f6a343430add0233eca5f6eaaa8fcf',
    'grass.png': 'b6b6022426b38936c43a4ac09635cd78af074e90f42ffa8227ac8b7452d39f89',
    'gravel.png': 'c48615b451bf1e606fbd72c0aa9f8cc0f068ab7111ef7d93bb9b0f2586440c12',
    'rocket.jpg': 'c2dd0de7c538df8d111e479619b129464d0269d0ae5fd18ca91d33a7fdfea95c',
    'motorcycle_disp.npz': '2e49c8cebff3fa20359a0cc6880c82e1c03bbb106da81a177218281bc2f113d7',
}
RAW = 'f222e5d34209c202b5fc2ef5d1790bb4f0cfd6422e9e182c0f1ca8d508efa3a2'

def require(ok, why):
    if not ok: raise ValueError(why)

def check(z, raw):
    require(hashlib.sha256(raw).hexdigest() == RAW == z['raw_sha256'], 'raw evidence differs')
    rows=z['rows']; r=json.loads(raw)
    require(len(rows)==270 and len(r)==z['raw_count']==20938 and z['repeat'] and z['arithmetic'], 'inventory/repeat differs')
    expected={(cap,k,i,j,rule) for cap,k,(i,j),rule in itertools.product([10000,320],['SIFT','ORB','AKAZE'],itertools.combinations(range(6),2),['MNN','ratio','both'])}
    actual={(a['cap'],a['kind'],*a['pair'],a['rule']) for a in rows}
    require(actual==expected, 'configuration inventory differs')
    positives=[a for a in rows if a['pair']==[0,1]]
    negatives=[a for a in rows if a['pair']!=[0,1]]
    require(len(positives)==18 and all(a[g]['accept'] for a in positives for g in ('H','F')), 'positive gate differs')
    require(sum(a['H']['accept'] for a in negatives)==0 and sum(a['F']['accept'] for a in negatives)==1, 'negative gate differs')
    return {'match_sets':len(rows),'geometry_evaluations':2*len(rows),'raw_rows':len(r),'positive_configs':len(positives),'negative_configs':len(negatives),'false_accept_H':0,'false_accept_F':1,'raw_sha256':RAW}

def main():
    p=argparse.ArgumentParser();p.add_argument('--study',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    if not __debug__: raise RuntimeError('assertions required')
    study=a.study.resolve(); b=study.read_bytes()
    require(hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()=='40bd6c4d8b2dda4c7f0046031a8583699b8d7823','study pin mismatch')
    try:
        import cv2, numpy, skimage
        from skimage import data
    except ImportError as e:
        print('Missing local prerequisites:',e);return 127
    if (cv2.__version__,skimage.__version__,numpy.__version__)!=('4.13.0','0.26.0','2.3.5'):
        print('Pinned dependency versions unavailable');return 127
    path=Path(data.__file__).parent
    for name,digest in PINS.items():
        f=path/name
        if not f.is_file(): print('Missing pinned input:',name);return 127
        require(hashlib.sha256(f.read_bytes()).hexdigest()==digest,'source pin mismatch: '+name)
    out=a.out.resolve();out.mkdir(parents=True,exist_ok=False)
    subprocess.run([sys.executable,str(study)],cwd=out,check=True)
    z=json.loads((out/'results.json').read_text());raw=(out/'raw.json').read_bytes();res=check(z,raw)
    controls=0
    for zz,rr in [(z,raw[:-1]+b'!'),({**z,'rows':z['rows'][:-1]},raw)]:
        try: check(zz,rr)
        except ValueError: controls+=1
        else: raise RuntimeError('negative control accepted')
    res.update(negative_controls=controls,source_pins=len(PINS),scope='fresh CPU regression; not a new independent scientific test')
    (out/'verification.json').write_text(json.dumps(res,indent=2)+'\n');print(json.dumps(res))
    return 0
if __name__=='__main__':sys.exit(main())
