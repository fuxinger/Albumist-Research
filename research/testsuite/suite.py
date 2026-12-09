"""Local, no-network research runner. PASS = execution/check completed, not scientific acceptance."""
import argparse, os, sys, json, shutil, subprocess, time, hashlib, shlex
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
P=Path(__file__).resolve().parent
# Each group is sequential; dependent steps never run after failure. Explicit saved vs fresh mode.
def plan(mode):
 q=[]
 def add(id,dir,replay,fresh):q.append(dict(id=id,dir=dir,commands=replay if mode=='replay' else fresh))
 add('BX226-230','BX230',['python BX230/crosscheck.py BX229/results.json check-new.json'],['python BX229/probe.py BX229/results.json','python BX230/crosscheck.py BX229/results.json check-new.json'])
 add('BX231-235','BX235',['python crosscheck.py results.json check-new.json'],['python probe.py results.json','python crosscheck.py results.json check-new.json'])
 add('BX236-240','BX240',['python crosscheck.py results.json check-new.json','python verify_both.py results.json iteration2.json verify-new.json'],['python probe.py results.json','python iteration2.py iteration2.json','python crosscheck.py results.json check-new.json','python verify_both.py results.json iteration2.json verify-new.json'])
 add('BX241-245-supplement','BX250/BX245-Z1',['python crosscheck.py results.json check-new.json','python verify_stress.py verify-new.json'],['python probe.py results.json','python stress.py stress.json','python crosscheck.py results.json check-new.json','python verify_stress.py verify-new.json'])
 add('BX246-250','BX250/BX246-250',['python verify.py results.json iteration2.json verify-new.json'],['python probe.py results.json','python iteration2.py iteration2.json','python verify.py results.json iteration2.json verify-new.json'])
 add('BX251-255','BX255',['python verify.py results.json motion.json verify-new.json'],['python probe.py results.json','python motion.py motion.json','python verify.py results.json motion.json verify-new.json'])
 add('BX256-270','linked-ocr',['python bx260/verify.py bx260/results.json bx260/stress.json verify-ocr-new.json','python bx260/verify_deskew.py bx260/deskew.json verify-deskew-new.json','python bx270/verify.py . verify-fusion-new.json'],['python bx260/probe.py bx260/results.json','python bx260/stress.py bx260/stress.json','python bx260/iteration2.py bx260/iteration2.json','python bx260/deskew.py bx260/deskew.json','python bx265/fusion.py bx260/results.json bx265/fusion.json','python bx270/graph.py bx260/iteration2.json bx270/graph.json','python bx260/verify.py bx260/results.json bx260/stress.json verify-ocr-new.json','python bx260/verify_deskew.py bx260/deskew.json verify-deskew-new.json','python bx270/verify.py . verify-fusion-new.json'])
 add('BX271-290','linked-travel',['python BX290/verify.py . verify-new.json'],['swiftc -parse-as-library {core}/Domain/Identifiers.swift {core}/Domain/MediaAsset.swift {core}/Geo/GeoMath.swift BX275/main.swift -o gps_probe','python BX280/probe.py ./gps_probe BX280/results.json','python BX285/route.py BX285/results.json','python BX290/stops.py BX290/results.json','python BX290/verify.py . verify-new.json'])
 for n in (295,300,305,310):add(f'BX{n}',f'BX{n}/BX{n}',['python check.py'],['python run.py','python check.py'])
 for n in range(1,10):
  name=f'BX310-Z{n}';args='{source} {pin}' if n<=2 else '{core}'
  add(name,f'{name}/{name}',['python check.py']+(['python check_counter.py'] if n==4 else []),[f'bash reproduce.sh {args}'])
 return q

def run(a):
 if not __debug__:raise RuntimeError('asserts must be enabled')
 work=a.out.resolve();work.mkdir(parents=True,exist_ok=False);root=a.prepared.resolve();source=a.source.resolve() if a.source else None;pin=a.pin.resolve() if a.pin else None
 if a.mode=='fresh':
  if not source or not pin:raise ValueError('fresh mode requires source and pin')
  manifest=json.loads(pin.read_text())['archive_files']; files=0
  for name,h in manifest.items():
   p=source.parent/name
   if not p.resolve().is_relative_to(source.resolve()) or hashlib.sha256(p.read_bytes()).hexdigest()!=h:raise ValueError('historical source pin mismatch '+name)
   files+=1
  print('Historical source files checked:',files,flush=True)
 else:files=0
 # Copy inputs into new run, including dependency groups, preserving archive evidence.
 tasks=plan(a.mode); selected=[t for t in tasks if not a.only or t['id'] in a.only]
 if not selected or a.only and set(a.only)!={t['id'] for t in selected}:raise ValueError('unknown/empty group selection')
 for t in selected:
  d=work/t['dir']
  if t['dir']=='linked-ocr':
   d.mkdir(parents=True);[(shutil.copytree(root/f'BX{n}'/f'bx{n}',d/f'bx{n}')) for n in (260,265,270)]
  elif t['dir']=='linked-travel':
   d.mkdir(parents=True);[(shutil.copytree(root/f'BX{n}'/f'BX{n}',d/f'BX{n}')) for n in (275,280,285,290)]
  else:shutil.copytree(root/t['dir'],d)
  if t['id']=='BX310-Z3':(d/'build.sh').chmod(0o700)
 env={**os.environ,'OPENBLAS_NUM_THREADS':'1','OMP_NUM_THREADS':'1','MKL_NUM_THREADS':'1','PYTHONHASHSEED':'0'};env.pop('PYTHONOPTIMIZE',None)
 def execute(t):
  d=work/t['dir'];log=work/(t['id']+'.log');steps=[];start=time.monotonic();status='PASS'
  with log.open('w') as f:
   for raw in t['commands']:
    args=[(str(source/'Sources/AlbumistCore')+x[len('{core}'):]) if x.startswith('{core}') else str(source) if x=='{source}' else str(pin) if x=='{pin}' else sys.executable if x=='python' else x for x in shlex.split(raw)]
    f.write('$ '+shlex.join(args)+'\n');f.flush()
    try:
     r=subprocess.run(args,cwd=d,env=env,stdout=f,stderr=subprocess.STDOUT,timeout=a.timeout);code=r.returncode
    except subprocess.TimeoutExpired:code=124
    except OSError as e:f.write(str(e)+'\n');code=127
    steps.append({'command':raw,'returncode':code});f.flush()
    if code!=0:status='FAIL' if code not in (124,127) else 'BLOCKED';break
  result={'id':t['id'],'mode':a.mode,'status':status,'steps':steps,'seconds':round(time.monotonic()-start,3),'log':log.name}
  print(t['id'],status,flush=True);return result
 # Fixed /tmp filenames in two old reproduction scripts: never run suite instances concurrently on same host.
 with ThreadPoolExecutor(max_workers=a.jobs) as pool:results=list(pool.map(execute,selected))
 report={'mode':a.mode,'scope':'execution success only; no scientific or product acceptance; no untouched holdout or native claim','source_files_verified':files,'groups':results,'omitted':[t['id'] for t in tasks if t not in selected]}
 (work/'run.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({s:sum(t['status']==s for t in results) for s in ['PASS','FAIL','BLOCKED']}),flush=True);return int(any(t['status']!='PASS' for t in results))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--prepared',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--mode',choices=['replay','fresh'],required=True);p.add_argument('--source',type=Path);p.add_argument('--pin',type=Path);p.add_argument('--only',nargs='+');p.add_argument('--jobs',type=int,default=1,choices=[1,2,3,4]);p.add_argument('--timeout',type=int,default=240);sys.exit(run(p.parse_args()))
