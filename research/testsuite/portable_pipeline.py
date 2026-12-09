#!/usr/bin/env python3
"""Bundle the fresh locked historical and Git media pipelines without archive unpacking."""
import argparse,json,os,subprocess,sys
from pathlib import Path
from suite import plan
from pipeline import PROFILES
ROOT=Path(__file__).resolve().parent

def main():
    if not __debug__ or os.environ.get('PYTHONOPTIMIZE'):raise RuntimeError('assertions required')
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--source',type=Path);p.add_argument('--pin',type=Path);p.add_argument('--decoder',type=Path);p.add_argument('--model',type=Path);p.add_argument('--model-half',type=Path)
    p.add_argument('--history-groups',nargs='+',choices=[t['id'] for t in plan('fresh')]);p.add_argument('--media-stages',nargs='+',choices=PROFILES['git'])
    a=p.parse_args();out=a.out.resolve();out.mkdir(parents=True,exist_ok=False)
    history=[sys.executable,str(ROOT/'git_fresh.py'),'--out',str(out/'history')]
    media=[sys.executable,str(ROOT/'pipeline.py'),'--out',str(out/'media'),'--profile','git']
    for k in ('source','pin'):
        if getattr(a,k):history+=['--'+k,str(getattr(a,k).resolve())]
    if a.decoder:media+=['--decoder',str(a.decoder.resolve())]
    if a.model:media+=['--model',str(a.model.resolve())]
    if a.model_half:media+=['--model-half',str(a.model_half.resolve())]
    if a.history_groups:history+=['--only',*a.history_groups]
    if a.media_stages:media+=['--only',*a.media_stages]
    stages=[]
    for name,cmd,result in [('history',history,out/'history/run.json'),('media',media,out/'media/pipeline.json')]:
        # Child runners acquire their own OS lock. Do not hold it across child calls.
        log=out/(name+'.log')
        with log.open('w') as f:
            rc=subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT).returncode
        child=json.loads(result.read_text()) if result.exists() else None
        records=(child.get('groups',child.get('stages',[])) if child else [])
        counts={k:sum(x['status']==k for x in records) for k in ('PASS','FAIL','BLOCKED')}
        stages.append({'name':name,'returncode':rc,'counts':counts,'omitted':child.get('omitted',[]) if child else None,'report':str(result.relative_to(out)) if child else None})
        print(name,rc,counts,flush=True)
        (out/'portable.json').write_text(json.dumps({'scope':'Registered fresh regression and Git media checks; not research acceptance','stages':stages},indent=2)+'\n')
    return int(any(s['returncode'] for s in stages))
if __name__=='__main__':sys.exit(main())
