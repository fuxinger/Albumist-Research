#!/usr/bin/env python3
"""One offline entry point for registered Albumist research tests; not release approval."""
import argparse, fcntl, hashlib, json, os, shutil, signal, subprocess, sys, time
from pathlib import Path

STAGES = {
    'archive-replay': ('archive', 'Check stored results of 21 historical groups'),
    'archive-fresh': ('archive', 'Reexecute all 21 historical groups'),
    'archive-compare': ('archive', 'Compare 86 regenerated outputs with frozen baseline'),
    'media-integrity': ('media', 'Verify actual committed media bytes and manifests'),
    'photo-replay': ('media', 'Independent replay of copy and listing scores'),
    'crop-replay': ('media', 'Independent replay of both crop challenges'),
    'photo-fresh': ('media', 'Decode original JPEGs and repeat copy and listing experiments'),
    'crop-fresh': ('media', 'Decode 37 JPEGs and repeat crop experiments'),
    'localfeatures': ('media', 'Rerun SIFT/ORB/DCT on 10 pinned packaged images'),
    'stereo-copy': ('media', 'Reexecute natural stereo hard-negative copy regression'),
    'typed-affinity-replay': ('media', 'Verify multigranular affinity and corrupted-context results'),
    'typed-affinity-fresh': ('media', 'Decode and reexecute 31-photo typed-affinity study'),
    'mobilenet-replay': ('media', 'Verify pinned neural embedding comparisons and rankings'),
    'mobilenet-fresh': ('media', 'Reexecute actual MobileNet reference inference on 41 photographs'),
    'relation-fusion-replay': ('media', 'Verify relation-specific fusion and graph closure regression'),
    'relation-fusion-fresh': ('media', 'Redo 10 new neural photo inferences and fusion study'),
    'overlap-seeded-replay': ('media', 'Verify natural-photo multi-membership and abstention'),
    'overlap-seeded-fresh': ('media', 'Reexecute 27 natural photo neural inferences and overlap test'),
    'class-evidence-replay': ('media', 'Verify natural album class ranks and hierarchical membership decisions'),
    'class-evidence-fresh': ('media', 'Redo 35 natural-photo neural inferences with full class outputs'),
    'capacity-replay': ('media', 'Verify paired larger-model natural-photo comparison'),
    'capacity-fresh': ('media', 'Redo 35 natural-photo larger-model inferences'),
    'external-tiny-replay': ('media', 'Verify frozen external low-resolution model comparison'),
    'bird-resolution-replay': ('media', 'Verify frozen CUB paired resolution and oracle crop diagnostic'),
    'auto-crop-replay': ('media', 'Verify actual automatic crop localization and multilabel diagnostic'),
    'coco-multilabel-replay': ('media', 'Verify independent-source COCO multi-object crop and membership diagnostic'),
    'full-capacity-replay': ('media', 'Verify full-width MobileNet paired comparison and numeric evidence'),
    'geometry-orb-xfeat-replay': ('media', 'Audit saved ORB/XFeat match and fusion evidence, corruption controls'),
    'geometry-multiview-replay': ('media', 'Audit saved multiview geometry and fusion evidence, corruption controls'),
    'stereo22-fresh': ('media', 'Reexecute pinned real stereo SIFT/ORB/AKAZE and verify raw evidence'),
    'corpus2000-integrity': ('media', 'Verify and strictly decode every materialized public photo'),
    'plantvillage-verify': ('media', 'Verify grouped original RGB corpus, provenance, and frozen pixel-pair replay'),
    'corpus2000-target': ('media', 'Check minimum 2000 physical verified photos across CC0 and grouped corpora, not scientific admission'),
    'importer': ('tools', 'Offline staging controls; no download'),
}
PROFILES = {
    'all': list(STAGES),
    'corpus': ['corpus2000-integrity', 'plantvillage-verify', 'corpus2000-target'],
    'replay': ['archive-replay', 'media-integrity', 'photo-replay', 'crop-replay', 'localfeatures', 'typed-affinity-replay', 'mobilenet-replay', 'relation-fusion-replay', 'overlap-seeded-replay', 'class-evidence-replay', 'capacity-replay', 'external-tiny-replay', 'bird-resolution-replay', 'auto-crop-replay', 'coco-multilabel-replay', 'full-capacity-replay', 'geometry-orb-xfeat-replay', 'geometry-multiview-replay', 'importer'],
    'git': ['media-integrity', 'photo-replay', 'crop-replay', 'photo-fresh', 'crop-fresh', 'localfeatures', 'stereo-copy', 'typed-affinity-replay', 'typed-affinity-fresh', 'mobilenet-replay', 'mobilenet-fresh', 'relation-fusion-replay', 'relation-fusion-fresh', 'overlap-seeded-replay', 'overlap-seeded-fresh', 'class-evidence-replay', 'class-evidence-fresh', 'capacity-replay', 'capacity-fresh', 'stereo22-fresh', 'corpus2000-integrity', 'plantvillage-verify', 'corpus2000-target', 'external-tiny-replay', 'bird-resolution-replay', 'auto-crop-replay', 'coco-multilabel-replay', 'full-capacity-replay', 'geometry-orb-xfeat-replay', 'geometry-multiview-replay', 'importer'],
}
# Historical bytes, not a claim that these algorithms meet quality targets.
LOCAL_RESULT_SHA256 = 'e7e09ffe2a5dc6fecabe525fc94ef53c6b0d5ad7c1829c89557379c90f096057'


def main():
    if not __debug__ or os.environ.get('PYTHONOPTIMIZE'):
        raise RuntimeError('Run with assertions enabled')
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[2])
    p.add_argument('--out', type=Path)
    p.add_argument('--profile', choices=PROFILES, default='all')
    p.add_argument('--only', nargs='+', choices=STAGES)
    p.add_argument('--list', action='store_true')
    p.add_argument('--prepared', type=Path)
    p.add_argument('--resume', type=Path)
    p.add_argument('--delta', type=Path)
    p.add_argument('--source', type=Path)
    p.add_argument('--pin', type=Path)
    p.add_argument('--decoder', type=Path)
    p.add_argument('--model', type=Path, help='Exact externally supplied pinned MobileNet TFLite checkpoint')
    p.add_argument('--model-half', type=Path, help='Pinned MobileNetV1 0.5/160 checkpoint')
    p.add_argument('--jobs', type=int, choices=[1,2,3,4], default=3)
    p.add_argument('--timeout', type=int, default=1800, help='Outer timeout per stage in seconds')
    a = p.parse_args()
    if a.list:
        print(json.dumps({'profiles':PROFILES, 'stages':STAGES}, indent=2)); return 0
    if not a.out or a.timeout <= 0: p.error('--out and positive --timeout required')
    selected = set(a.only or PROFILES[a.profile])
    if 'archive-compare' in selected: selected.add('archive-fresh')
    if 'stereo-copy' in selected: selected.add('localfeatures')
    if 'corpus2000-target' in selected: selected.update(('corpus2000-integrity','plantvillage-verify'))
    root = a.root.resolve(); out = a.out.resolve(); out.mkdir(parents=True, exist_ok=False)
    suite = root/'research/testsuite'; ds = root/'research/datasets'; ex = ds/'experiments'
    py = sys.executable; node = shutil.which('node')
    env = dict(os.environ, OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1', MKL_NUM_THREADS='1', PYTHONHASHSEED='0')
    env.pop('PYTHONOPTIMIZE', None)
    records = []; by = {}
    def record(name,status,reason='',**extra):
        r = dict(id=name, status=status, reason=reason, **extra); records.append(r); by[name]=r
        print(name,status,reason,flush=True)
        (out/'pipeline.json').write_text(json.dumps({'scope':'Registered execution/regression only; not scientific acceptance', 'profile':a.profile, 'stages':records,'omitted':[s for s in STAGES if s not in selected]},indent=2)+'\n')
        return status=='PASS'
    def execute(name,commands,needs=(),cwd=root,post=None):
        missing=[str(x) for x in needs if x is None or not Path(x).exists()]
        if missing:return record(name,'BLOCKED','Missing prerequisites: '+', '.join(missing))
        start=time.monotonic(); codes=[]; log=out/(name+'.log')
        with log.open('w') as f:
            for cmd in commands:
                cmd=list(map(str,cmd)); f.write(json.dumps(cmd)+'\n');f.flush()
                try:
                    proc=subprocess.Popen(cmd,cwd=cwd,env=env,stdout=f,stderr=subprocess.STDOUT,start_new_session=True)
                    try:code=proc.wait(timeout=a.timeout)
                    except subprocess.TimeoutExpired:
                        os.killpg(proc.pid,signal.SIGKILL);proc.wait();code=124
                except OSError as exc:f.write(str(exc)+'\n');code=127
                codes.append(code)
                if code:break
            if not any(codes) and post:
                try:post()
                except Exception as exc:f.write('Postcondition: '+str(exc)+'\n');codes.append(1)
        status='PASS' if not any(codes) else 'BLOCKED' if codes[-1] in (124,127) else 'FAIL'
        return record(name,status,'' if status=='PASS' else 'See log',returncodes=codes,seconds=round(time.monotonic()-start,3),log=log.name)
    def path(x):return x.resolve() if x else None
    prepared=path(a.prepared); source=path(a.source); pin=path(a.pin); resume=path(a.resume); delta=path(a.delta); decoder=path(a.decoder); model=path(a.model); model_half=path(a.model_half)
    archive=any(s.startswith('archive-') for s in selected)
    # Legacy scripts use fixed temporary paths. Prevent concurrent pipeline invocations by this OS user.
    lock=Path('/tmp')/f'albumist-research-pipeline-{os.getuid()}.lock'
    with lock.open('a') as lf:
        try:fcntl.flock(lf,fcntl.LOCK_EX|fcntl.LOCK_NB)
        except BlockingIOError:
            record('pipeline-lock','BLOCKED','Another pipeline holds the lock');return 1
        if archive and prepared is None:
            candidate=out/'prepared'
            if execute('prepare',[[py,suite/'prepare.py','--resume',resume,'--delta',delta,'--out',candidate]],[resume,delta,suite/'prepare.py']):prepared=candidate
        if 'archive-fresh' in selected and (source is None or pin is None):
            src=out/'source'
            if execute('restore-source',[[py,suite/'restore_source.py','--resume',resume,'--prepared',prepared,'--out',src]],[resume,prepared,suite/'restore_source.py']):
                source=src/'albumist-ios-6b3646546a98bddc542591f2c8f9427b814389b4';pin=src/'PIN_VERIFIKATION.json'
        def archive_cmd(mode):
            cmd=[py,suite/'suite.py','--prepared',prepared,'--out',out/mode,'--mode',mode,'--jobs',a.jobs]
            if mode=='fresh':cmd+=['--source',source,'--pin',pin]
            return cmd
        for name in STAGES:
            if name not in selected:continue
            if name=='archive-replay':execute(name,[archive_cmd('replay')],[suite/'suite.py',prepared])
            elif name=='archive-fresh':execute(name,[archive_cmd('fresh')],[suite/'suite.py',prepared,source,pin])
            elif name=='archive-compare':
                if by['archive-fresh']['status']!='PASS':record(name,'BLOCKED','Fresh archive run did not pass');continue
                execute(name,[[py,suite/'compare.py','--prepared',prepared,'--fresh',out/'fresh','--out',out/'comparison.json']],[suite/'compare.py',prepared,out/'fresh/run.json'])
            elif name=='media-integrity':
                execute(name,[[py,ds/'verify.py',root]],[ds/'verify.py',ds/'libphash-cc0/manifest.json',ds/'abo/manifest.json',ds/'mdn-video/manifest.json'])
            elif name=='photo-replay':
                code="const fs=require('node:fs');const v=require(process.argv[1]);console.log(JSON.stringify(v(JSON.parse(fs.readFileSync(process.argv[2])),JSON.parse(fs.readFileSync(process.argv[3]))),null,2))"
                v=ex/'verify-results.cjs';c=ex/'copy-pilot-01/results.json';l=ex/'listing-pilot-01/results.json'
                execute(name,[[node,'-e',code,v,c,l]],[node,v,c,l])
            elif name=='crop-replay':
                q=ex/'crop-pilot-02/reproduce.cjs';execute(name,[[node,q]],[node,q])
            elif name in ('photo-fresh','crop-fresh'):
                q=ex/('reproduce.cjs' if name=='photo-fresh' else 'crop-pilot-02/reproduce.cjs')
                if 'media-integrity' in by and by['media-integrity']['status']!='PASS':record(name,'BLOCKED','Media integrity did not pass');continue
                execute(name,[[node,q]+(['--fresh'] if name=='crop-fresh' else [])+[decoder]],[node,q,decoder])
            elif name=='localfeatures':
                loc=suite/'localfeatures';w=out/'localfeatures';w.mkdir()
                if not all((loc/f).is_file() for f in ('run.py','check.py')):record(name,'BLOCKED','Missing local-feature scripts');continue
                for f in ('run.py','check.py'):shutil.copy2(loc/f,w/f)
                def local_check():
                    if hashlib.sha256((w/'results.json').read_bytes()).hexdigest()!=LOCAL_RESULT_SHA256:raise ValueError('Fresh local-feature result differs from pinned baseline; inspect, do not overwrite')
                execute(name,[[py,w/'run.py'],[py,w/'check.py']],cwd=w,post=local_check)
            elif name=='stereo-copy':
                if by.get('localfeatures',{}).get('status')!='PASS':record(name,'BLOCKED','Local-feature baseline did not pass');continue
                loc=suite/'stereo-copy';prior=out/'localfeatures/results.json'
                execute(name,[[py,loc/'run_all.py','--prior',prior,'--out',out/'stereo-copy']],[loc/'run_all.py',loc/'run.py',loc/'evaluate.py',prior])
            elif name in ('typed-affinity-replay','typed-affinity-fresh'):
                q=root/'research/BX311-315/typed-affinity-01/reproduce.cjs'
                if name=='typed-affinity-fresh' and 'media-integrity' in by and by['media-integrity']['status']!='PASS':record(name,'BLOCKED','Media integrity did not pass');continue
                execute(name,[[node,q]+(['--fresh',decoder] if name=='typed-affinity-fresh' else [])],[node,q]+([decoder] if name=='typed-affinity-fresh' else []))
            elif name in ('mobilenet-replay','mobilenet-fresh'):
                q=root/'research/BX311-315/mobilenet-pilot-02/reproduce.cjs'
                if name=='mobilenet-fresh' and 'media-integrity' in by and by['media-integrity']['status']!='PASS':record(name,'BLOCKED','Media integrity did not pass');continue
                execute(name,[[node,q]+(['--fresh',decoder,model] if name=='mobilenet-fresh' else [])],[node,q]+([decoder,model] if name=='mobilenet-fresh' else []))
            elif name in ('relation-fusion-replay','relation-fusion-fresh'):
                q=root/'research/BX311-315/relation-fusion-03/reproduce.cjs'
                if name=='relation-fusion-fresh' and 'media-integrity' in by and by['media-integrity']['status']!='PASS':record(name,'BLOCKED','Media integrity did not pass');continue
                execute(name,[[node,q]+(['--fresh',decoder,model] if name=='relation-fusion-fresh' else [])],[node,q]+([decoder,model] if name=='relation-fusion-fresh' else []))
            elif name in ('overlap-seeded-replay','overlap-seeded-fresh'):
                q=root/'research/BX316-320/overlap-seeded-01/reproduce.cjs'
                if name=='overlap-seeded-fresh' and 'media-integrity' in by and by['media-integrity']['status']!='PASS':record(name,'BLOCKED','Media integrity did not pass');continue
                execute(name,[[node,q]+(['--fresh',decoder,model] if name=='overlap-seeded-fresh' else [])],[node,q]+([decoder,model] if name=='overlap-seeded-fresh' else []))
            elif name in ('class-evidence-replay','class-evidence-fresh'):
                q=root/'research/BX316-320/class-evidence-02/reproduce.cjs'
                if name=='class-evidence-fresh' and 'media-integrity' in by and by['media-integrity']['status']!='PASS':record(name,'BLOCKED','Media integrity did not pass');continue
                execute(name,[[node,q]+(['--fresh',decoder,model] if name=='class-evidence-fresh' else [])],[node,q]+([decoder,model] if name=='class-evidence-fresh' else []))
            elif name in ('capacity-replay','capacity-fresh'):
                q=root/'research/BX316-320/capacity-03/reproduce.cjs'
                if name=='capacity-fresh' and 'media-integrity' in by and by['media-integrity']['status']!='PASS':record(name,'BLOCKED','Media integrity did not pass');continue
                execute(name,[[node,q]+(['--fresh',decoder,model_half] if name=='capacity-fresh' else [])],[node,q]+([decoder,model_half] if name=='capacity-fresh' else []))
            elif name=='external-tiny-replay':
                q=root/'research/BX316-320/external-tiny-04/reproduce.cjs'
                execute(name,[[node,q]],[node,q])
            elif name=='bird-resolution-replay':
                q=root/'research/BX316-320/bird-resolution-05/reproduce.cjs'
                execute(name,[[node,q]],[node,q])
            elif name=='auto-crop-replay':
                q=root/'research/BX316-320/auto-crop-06/reproduce.cjs'
                execute(name,[[node,q]],[node,q])
            elif name=='coco-multilabel-replay':
                q=root/'research/BX316-320/coco-multilabel-07/reproduce.cjs'
                execute(name,[[node,q]],[node,q])
            elif name=='full-capacity-replay':
                q=root/'research/BX316-320/full-capacity-08/reproduce.cjs'
                execute(name,[[node,q]],[node,q])
            elif name in ('geometry-orb-xfeat-replay','geometry-multiview-replay'):
                q=suite/'late_geometry_replay.cjs'
                mode='orb-xfeat' if name=='geometry-orb-xfeat-replay' else 'multiview'
                execute(name,[[node,q,mode]],[node,q])
            elif name=='stereo22-fresh':
                q=suite/'stereo22_verify.py'; study=root/'research/BX316-320/stereo-22/study.py'
                execute(name,[[py,q,'--study',study,'--out',out/'stereo22-fresh']],[q,study])
            elif name=='corpus2000-integrity':
                q=suite/'corpus2000_verify.cjs'
                execute(name,[[node,q,decoder,out/'corpus2000.json']],[node,q,decoder,ds/'git2000/photos'])
            elif name=='plantvillage-verify':
                q=suite/'plantvillage_verify.cjs'
                execute(name,[[node,q,decoder,out/'plantvillage.json']],[node,q,decoder,ds/'git2000/plantvillage/identity_pilot.cjs',ds/'git2000/plantvillage/identity-evidence.json'])
            elif name=='corpus2000-target':
                if any(by.get(s,{}).get('status')!='PASS' for s in ('corpus2000-integrity','plantvillage-verify')):record(name,'BLOCKED','Corpus integrity did not pass');continue
                n=sum(json.loads((out/f).read_text())['count'] for f in ('corpus2000.json','plantvillage.json'))
                record(name,'PASS' if n>=2000 else 'BLOCKED',f'{n}/2000 actual verified photos; not scientific admission',count=n,target=2000)
            elif name=='importer':
                execute(name,[[py,ds/'scale10k/test_stage.py']],[ds/'scale10k/test_stage.py',ds/'scale10k/stage_gld.py'])
    return int(any(r['status']!='PASS' for r in records))

if __name__=='__main__':sys.exit(main())
