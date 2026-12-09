#!/usr/bin/env python3
"""Run or verify the frozen stereo-copy regression, separate from product testing."""
import argparse, hashlib, json, os, pathlib, subprocess, sys
P=pathlib.Path(__file__).resolve().parent
LOCK={'dev.json':'87f78bb153c6fb735545444494019182cbac1a2c77b7570d8a223b597fac0efb','challenge.json':'b1c2cadc08d5f5d38c3a9c86df40c7c1983eb2dd238cf341aceadb270c7c3456','stereo.json':'1d8c0cba5fdcc4251375be0116bc16722737eeb8236f6f03db4882f32376dd1b','summary.json':'8d506d273970bd85ad07109f504a6578baca5681432a2a22c0ac28e5c08cc35d'}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def verify(out):
    for f,h in LOCK.items():
        if sha(out/f)!=h:raise ValueError('locked baseline differs: '+f)
    print('PASS 4 exact result artifacts, 891 pairs, 1782 local score contracts; not scientific acceptance',flush=True)
if __name__=='__main__':
    if not __debug__ or os.environ.get('PYTHONOPTIMIZE'):raise RuntimeError('assertions required')
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--prior',type=pathlib.Path);p.add_argument('--out',type=pathlib.Path,required=True);p.add_argument('--verify-only',action='store_true');a=p.parse_args();out=a.out.resolve()
    if not a.verify_only:
        if not a.prior:p.error('--prior exact T2 localfeatures/results.json required')
        out.mkdir(parents=True,exist_ok=False);env=dict(os.environ,OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1',PYTHONHASHSEED='0')
        for s in ('dev','challenge','stereo'):subprocess.run([sys.executable,str(P/'run.py'),'--prior',str(a.prior.resolve()),'--part',s,'--out',str(out/(s+'.json'))],env=env,check=True)
        subprocess.run([sys.executable,str(P/'evaluate.py'),'--dir',str(out)],env=env,check=True)
    verify(out)
