#!/usr/bin/env python3
"""Fresh regression from Git code + compact baseline locks, without historical ZIP extraction."""
import argparse, base64, collections, fcntl, hashlib, json, os, re, shlex, shutil, signal, subprocess, sys, time
from pathlib import Path
from suite import plan
from compare import expected_files, baseline, classify
ROOT=Path(__file__).resolve().parent
PIN_HASH='dde39dd4a081cec6267219e4cb7476e591c21fd4d47fcc51e96e9858310eca75'
SOURCE_NAME='albumist-ios-6b3646546a98bddc542591f2c8f9427b814389b4'
REGRESSION_HASH='7fbcf19b4d1a85891e85c639e2284962eceda428859a402ebfeaf632f37a46b5'

def sha(b):return hashlib.sha256(b).hexdigest()
def filehash(p):return sha(p.read_bytes())
def canonical(obj):return json.dumps(obj,sort_keys=True,separators=(',',':'),ensure_ascii=True,allow_nan=False).encode()

def normalized(rel,p):
    data=json.loads(p.read_text());counts=collections.Counter()
    def walk(x,keys=()):
        category=classify(rel,keys)
        if rel.as_posix()=='linked-travel/BX280/results.json' and keys==('swift_output_sha256',):category='swift_output_serialization_hash'
        if category!='unexpected':
            if category=='timing':
                if type(x) not in (int,float) or x<0:raise ValueError('invalid timing')
            elif not isinstance(x,str) or not re.fullmatch('[0-9a-f]{64}',x):raise ValueError('invalid volatile hash')
            if category=='dependent_hash' and x!=filehash(p.parent/'results.json'):raise ValueError('dependent hash mismatch')
            if category=='swift_output_serialization_hash' and x!=filehash(p.parent/'swift_output.json'):raise ValueError('Swift output hash mismatch')
            counts[category]+=1
            return {'__volatile_category__':category,'type':type(x).__name__}
        if isinstance(x,dict):return {k:walk(v,keys+(k,)) for k,v in x.items()}
        if isinstance(x,list):return [walk(v,keys+('[]',)) for v in x]
        return x
    return {'sha256':sha(canonical(walk(data))),'volatile':dict(counts)}

def make_lock(prepared,out):
    support=[]
    for p in sorted(prepared.rglob('*')):
        if p.is_file() and p.name in ('annotations.json','source_hashes.txt','caller_source_hashes.txt'):
            b=p.read_bytes();support.append({'path':p.relative_to(prepared).as_posix(),'sha256':sha(b),'base64':base64.b64encode(b).decode()})
    lock={'scope':'Frozen archived baseline, not quality acceptance. Volatile field paths follow compare.py plus verified BX280 Swift serialization hash; dependent hashes checked against actual bytes, and Swift output JSON independently locked.', 'source':'T2 verified registered archive export', 'support':support,'outputs':[{'path':r.as_posix(),**normalized(r,baseline(prepared,r))} for r in expected_files()]}
    out.write_text(json.dumps(lock,indent=2)+'\n');return lock

def stage_code(destination,lock):
    registered=ROOT/'registered';rows=[]
    for i in range(1,5):rows.extend(json.loads((registered/f'code-manifest-{i:02}.json').read_text()))
    if len(rows)!=106 or len({r['path'] for r in rows})!=106:raise ValueError('code inventory')
    for r in rows:
        p=registered/r['path'];b=p.read_bytes()
        if not p.resolve().is_relative_to(registered.resolve()) or len(b)!=r['bytes'] or sha(b)!=r['sha256'] or hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()!=r['git_blob']:raise ValueError('code pin mismatch '+r['path'])
        q=destination/r['path'];q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(b)
    for r in lock['support']:
        q=destination/r['path'];b=base64.b64decode(r['base64'],validate=True)
        if not q.resolve().is_relative_to(destination.resolve()) or sha(b)!=r['sha256'] or q.exists():raise ValueError('support integrity')
        q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(b)
    return len(rows)

def source_check(source,pin):
    if not source or not pin:return 0
    if source.name!=SOURCE_NAME or filehash(pin)!=PIN_HASH:raise ValueError('historical source pin mismatch')
    rows=json.loads(pin.read_text())['archive_files']
    if len(rows)!=1220:raise ValueError('source inventory')
    for n,h in rows.items():
        p=source.parent/n
        if not p.resolve().is_relative_to(source.resolve()) or filehash(p)!=h:raise ValueError('source mismatch '+n)
    return len(rows)

def needs_source(t):return any('{core}' in c or '{source}' in c or '{pin}' in c for c in t['commands'])

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out',type=Path,required=True);p.add_argument('--source',type=Path);p.add_argument('--pin',type=Path);p.add_argument('--only',nargs='+');p.add_argument('--timeout',type=int,default=240);a=p.parse_args()
    if not __debug__ or os.environ.get('PYTHONOPTIMIZE'):raise RuntimeError('asserts required')
    if a.timeout<=0:p.error('positive timeout required')
    out=a.out.resolve();out.mkdir(parents=True,exist_ok=False);code=out/'code';code.mkdir();work=out/'work';work.mkdir()
    lock=json.loads((ROOT/'fresh-lock.json').read_text());outputs={x['path']:x for x in lock['outputs']}
    if len(outputs)!=86 or set(outputs)!={r.as_posix() for r in expected_files()}:raise ValueError('baseline inventory')
    n=stage_code(code,lock);source=a.source.resolve() if a.source else None;pin=a.pin.resolve() if a.pin else None
    verified=source_check(source,pin);all_tasks=plan('fresh');selected=set(a.only or [t['id'] for t in all_tasks]);known={t['id'] for t in all_tasks}
    if not selected<=known:raise ValueError('unknown group')
    if 'BX310-Z6' in selected:selected.add('BX310-Z5')
    env=dict(os.environ,OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1',PYTHONHASHSEED='0');env.pop('PYTHONOPTIMIZE',None)
    results=[];by={}
    def record(t,status,reason='',**kw):
        x={'id':t['id'],'status':status,'reason':reason,**kw};results.append(x);by[t['id']]=x;print(t['id'],status,reason,flush=True)
        (out/'run.json').write_text(json.dumps({'scope':'Fresh locked-baseline comparison, not scientific acceptance','code_files_verified':n,'source_files_verified':verified,'groups':results,'omitted':sorted(known-selected)},indent=2)+'\n')
    with (Path('/tmp')/f'albumist-research-pipeline-{os.getuid()}.lock').open('a') as lf:
        fcntl.flock(lf,fcntl.LOCK_EX|fcntl.LOCK_NB)
        for t in all_tasks:
            if t['id'] not in selected:continue
            if needs_source(t) and not verified:record(t,'BLOCKED','exact source and pin required');continue
            d=work/t['dir']
            if t['dir']=='linked-ocr':
                d.mkdir(parents=True);[shutil.copytree(code/f'BX{k}'/f'bx{k}',d/f'bx{k}') for k in (260,265,270)]
            elif t['dir']=='linked-travel':
                d.mkdir(parents=True);[shutil.copytree(code/f'BX{k}'/f'BX{k}',d/f'BX{k}') for k in (275,280,285,290)]
            else:shutil.copytree(code/t['dir'],d)
            if t['id']=='BX310-Z3':(d/'build.sh').chmod(0o700)
            if t['id']=='BX310-Z6':
                if by.get('BX310-Z5',{}).get('status')!='PASS':record(t,'BLOCKED','Z5 prerequisite failed');continue
                r=work/'BX310-Z5/BX310-Z5/cases.json'
                if filehash(r)!=REGRESSION_HASH:record(t,'FAIL','regression input hash mismatch');continue
                shutil.copy2(r,d/'regression_cases.json')
            targets=[r for r in outputs if r.startswith(t['dir']+'/')]
            # Z6 regression_cases is a verified input; all other locked result paths must be new.
            pre=[r for r in targets if (work/r).exists()]
            if pre!=([t['dir']+'/regression_cases.json'] if t['id']=='BX310-Z6' else []):record(t,'FAIL','unexpected preexisting output '+str(pre));continue
            start=time.monotonic();codes=[];log=out/(t['id']+'.log')
            with log.open('w') as f:
                for cmd in t['commands']:
                    args=[str(source/'Sources/AlbumistCore')+x[len('{core}'): ] if x.startswith('{core}') else str(source) if x=='{source}' else str(pin) if x=='{pin}' else sys.executable if x=='python' else x for x in shlex.split(cmd)]
                    f.write(shlex.join(args)+'\n');f.flush()
                    try:
                        proc=subprocess.Popen(args,cwd=d,env=env,stdout=f,stderr=subprocess.STDOUT,start_new_session=True)
                        try:rc=proc.wait(timeout=a.timeout)
                        except subprocess.TimeoutExpired:os.killpg(proc.pid,signal.SIGKILL);proc.wait();rc=124
                    except OSError as e:f.write(str(e)+'\n');rc=127
                    codes.append(rc)
                    if rc:break
            if any(codes):record(t,'BLOCKED' if codes[-1] in (124,127) else 'FAIL','command failed',returncodes=codes,log=log.name);continue
            mismatches=[]
            for r in targets:
                try:
                    got=normalized(Path(r),work/r);want={k:outputs[r][k] for k in ('sha256','volatile')}
                    if got!=want:mismatches.append({'path':r,'got':got,'expected':want})
                except Exception as e:mismatches.append({'path':r,'error':str(e)})
            record(t,'FAIL' if mismatches else 'PASS','baseline comparison' if mismatches else '',outputs=len(targets),mismatches=mismatches,returncodes=codes,seconds=round(time.monotonic()-start,3),log=log.name)
    return int(any(r['status']!='PASS' for r in results))

if __name__=='__main__':sys.exit(main())
