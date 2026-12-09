"""Compare fresh research outputs to immutable baseline; explicitly classify volatile fields."""
import argparse,collections,hashlib,json
from pathlib import Path

def expected_files():
 m={'BX230':['BX229/results.json'],'BX235':['results.json'],'BX240':['results.json','iteration2.json'],'BX250/BX245-Z1':['results.json','stress.json'],'BX250/BX246-250':['results.json','iteration2.json'],'BX255':['results.json','motion.json'],'linked-ocr/bx260':['results.json','stress.json','iteration2.json','deskew.json'],'linked-ocr/bx265':['fusion.json'],'linked-ocr/bx270':['graph.json'],'linked-travel/BX280':['results.json','swift_input.json','swift_output.json'],'linked-travel/BX285':['results.json'],'linked-travel/BX290':['results.json']}
 for n in (295,300,305,310):m[f'BX{n}/BX{n}']=['raw.json','summary.json']
 z={1:['source_hashes.json','swift_inputs.json','swift_outputs.json','raw.json','summary.json'],2:['source_hashes.json','swift_inputs.json','swift_outputs.json','raw.json','summary.json'],3:['cases.json','results.json','analysis.json'],4:['cases.json','swift.json','raw.json','summary.json','counter_cases.json','counter_swift.json','counter_raw.json','counter_summary.json'],5:['cases.json','original.json','candidate.json','summary.json'],6:[f'{p}_{s}.json' for p in ('regression','new','large') for s in ('cases','original','fast','slow','summary')],7:['cases.json','meta.json','original.json','z6.json','summary.json'],8:['cases.json','raw_swift.json','raw.json','summary.json'],9:['cases.json','original.json','strict.json','summary.json','caller_cases.json','caller_original.json','caller_strict.json','caller_summary.json']}
 for n,files in z.items():m[f'BX310-Z{n}/BX310-Z{n}']=files
 return [Path(d)/f for d,fs in m.items() for f in fs]

def diff(a,b,path=()):
 if type(a)!=type(b):yield path;return
 if isinstance(a,dict):
  for k in sorted(a.keys()|b.keys()):
   if k not in a or k not in b:yield path+(k,)
   else:yield from diff(a[k],b[k],path+(k,))
 elif isinstance(a,list):
  if len(a)!=len(b):yield path+('length',)
  else:
   for u,v in zip(a,b):yield from diff(u,v,path+('[]',))
 elif a!=b:yield path

def classify(rel,path):
 s=rel.as_posix()
 if s in ('BX230/BX229/results.json','BX250/BX245-Z1/results.json') and path==('seconds',):return 'timing'
 if s=='BX250/BX245-Z1/stress.json' and path==('source_sha256',):return 'dependent_hash'
 if s in ('BX255/results.json','BX255/motion.json') and path==('rows','[]','clip_sha256'):return 'video_container_hash'
 if s.startswith(('BX310-Z6/','BX310-Z7/')) and path==('[]','ns'):return 'timing'
 if s=='BX310-Z6/BX310-Z6/large_summary.json' and len(path)==4 and path[0]=='scales' and path[-1]=='median_ms':return 'timing'
 if s=='linked-ocr/bx260/deskew.json' and path in (('rows','[]','seconds'),('mean_deskew_seconds',)):return 'timing'
 return 'unexpected'

def baseline(root,rel):
 if rel.parts[0] in ('linked-ocr','linked-travel'):return root/rel.parts[1].upper()/Path(*rel.parts[1:])
 return root/rel

def compare(prepared,fresh):
 report=json.loads((fresh/'run.json').read_text());assert report['mode']=='fresh' and not report['omitted'] and all(g['status']=='PASS' for g in report['groups'])
 items=[]
 for rel in expected_files():
  old=baseline(prepared,rel);new=fresh/rel
  if not old.is_file() or not new.is_file():raise ValueError('missing expected result '+str(rel))
  # copytree preserves modification time. A new write is required even for identical data.
  if old.stat().st_mtime_ns==new.stat().st_mtime_ns:raise ValueError('output not regenerated '+str(rel))
  a=json.loads(old.read_text());b=json.loads(new.read_text());counts=collections.Counter(diff(a,b));categories=collections.Counter()
  for path,n in counts.items():categories[classify(rel,path)]+=n
  if categories['dependent_hash']:
   for record,p in ((a,old),(b,new)):
    assert record['source_sha256']==hashlib.sha256((p.parent/'results.json').read_bytes()).hexdigest()
  items.append({'file':rel.as_posix(),'exact_json':not counts,'old_sha256':hashlib.sha256(old.read_bytes()).hexdigest(),'new_sha256':hashlib.sha256(new.read_bytes()).hexdigest(),'changed_fields':{'/'.join(p):n for p,n in sorted(counts.items())},'categories':{k:v for k,v in categories.items() if v}})
 total=collections.Counter()
 for r in items:total.update(r['categories'])
 return {'files_regenerated':len(items),'exact_json':sum(r['exact_json'] for r in items),'nonexact_json':sum(not r['exact_json'] for r in items),'categories':dict(total),'files':items,'scope':'Comparison of explicitly enumerated result artifacts. Timing and video container hashes are reported, not evidence of native speed or byte reproducibility. Dependent hash checked against fresh/archived input. No product acceptance.'}
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--prepared',type=Path,required=True);p.add_argument('--fresh',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();r=compare(a.prepared,a.fresh);a.out.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({k:v for k,v in r.items() if k!='files'},indent=2));raise SystemExit(bool(r['categories'].get('unexpected')))
