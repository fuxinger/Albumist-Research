"""A148 F6/F8: independent controlled synthetic apply/reanalyse/undo comparison.
No native execution, no product gate. The caller must attest the actual run.
"""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import re

STAGES=('before','applied','reanalyzed','undone','final')
FLAGS=('build_verified','synthetic_input_replayed','action_plan_executed',
       'inventory_complete','ring_complete','quiescent','history_controlled',
       'all_safe_selected')
RING=('library','total','fully','partial','unsorted','open','outside','ignored','excluded','fully_ids')
MAX_BYTES=32*1024*1024


def need(ok,msg):
    if not ok:raise ValueError(msg)


def obj(x,keys):
    need(type(x) is dict and set(x)==set(keys),'invalid fields');return x


def string(x):
    need(type(x) is str and 0<len(x)<=256 and not any(ord(c)<32 for c in x),'invalid text');return x


def pin(x,n):
    need(type(x) is str and re.fullmatch('[0-9a-f]{%d}'%n,x) is not None,'invalid pin');return x


def seq(x):
    need(type(x) is list and len(x)<=100000,'invalid list');return x


def unique(x,allowed=None):
    v=[string(k) for k in seq(x)];s=set(v)
    need(len(v)==len(s) and (allowed is None or s<=allowed),'duplicate or foreign ID');return s


def path(x):
    need(type(x) is list and len(x)<=32,'invalid folder path');return tuple(map(string,x))


def parse(raw):
    def pairs(xs):
        d={}
        for k,v in xs:need(k not in d,'duplicate key');d[k]=v
        return d
    def invalid(_):raise ValueError('nonfinite JSON')
    need(type(raw) is bytes and 0<len(raw)<=MAX_BYTES,'invalid size')
    return json.loads(raw.decode('utf-8'),object_pairs_hook=pairs,parse_constant=invalid)


def digest(raw):return sha256(raw).hexdigest()


def canonical(x):return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False).encode()


def snapshot(s,assets):
    if s is None:return None
    obj(s,('albums','folders','proposals','ring','pending_safe_ids','remembered_album_ids'))
    folders=None;albums=None;proposals=None;ring=None
    if s['folders'] is not None:
        folders={};folder_ids=set()
        for row in seq(s['folders']):
            obj(row,('id','path'));k=path(row['path']);i=string(row['id'])
            need(k and k not in folders and i not in folder_ids,'ambiguous folder inventory')
            folders[k]=i;folder_ids.add(i)
        need(all(len(k)==1 or k[:-1] in folders for k in folders),'missing folder parent')
    if s['albums'] is not None:
        albums={}
        for row in seq(s['albums']):
            obj(row,('id','title','folder','members'));i=string(row['id']);f=path(row['folder'])
            need(i not in albums,'duplicate album ID')
            need(folders is None or not f or f in folders,'missing album folder')
            albums[i]=(string(row['title']),f,unique(row['members'],assets))
    if s['proposals'] is not None:
        proposals={}
        for row in seq(s['proposals']):
            obj(row,('id','title','folder','kind','members'));i=string(row['id'])
            need(i not in proposals,'duplicate proposal ID')
            proposals[i]=(string(row['title']),path(row['folder']),string(row['kind']),unique(row['members'],assets))
    if s['ring'] is not None:
        r=obj(s['ring'],RING);ring={}
        for k in RING[:-1]:
            v=r[k];need(type(v) is int and 0<=v<=100000,'invalid ring count');ring[k]=v
        ring['fully_ids']=None if r['fully_ids'] is None else unique(r['fully_ids'],assets)
    pending=None if s['pending_safe_ids'] is None else unique(s['pending_safe_ids'])
    need(pending is None or proposals is None or pending<=set(proposals),'unknown pending proposal')
    remembered=None if s['remembered_album_ids'] is None else unique(s['remembered_album_ids'])
    return dict(albums=albums,folders=folders,proposals=proposals,ring=ring,pending=pending,remembered=remembered)


def compare(plan_raw,trace_raw,context_raw,*,expected_plan_sha256,comparison_commit):
    need(digest(plan_raw)==pin(expected_plan_sha256,64),'plan pin mismatch');pin(comparison_commit,40)
    p=obj(parse(plan_raw),('schema','data_class','app_commit','fixture_sha256','asset_ids','actions'))
    need(p['schema']=='a148-lifecycle-plan/1' and p['data_class']=='synthetic','plan schema')
    app=pin(p['app_commit'],40);fixture=pin(p['fixture_sha256'],64);assets=unique(p['asset_ids'])
    actions=seq(p['actions']);need(actions,'empty apply plan');chosen=set();targets=set()
    for a in actions:
        obj(a,('proposal_id','op','album_id'));i=string(a['proposal_id']);need(i not in chosen,'duplicate action');chosen.add(i)
        need(a['op'] in ('create','extend'),'unsupported action')
        if a['op']=='create':need(a['album_id'] is None,'create ID must be unknown before execution')
        else:
            j=string(a['album_id']);need(j not in targets,'multiple actions on one target');targets.add(j)
    t=obj(parse(trace_raw),('schema','data_class','app_commit','fixture_sha256','plan_sha256','snapshots'))
    need(t['schema']=='a148-lifecycle-trace/1' and t['data_class']=='synthetic' and t['app_commit']==app and t['fixture_sha256']==fixture and t['plan_sha256']==expected_plan_sha256,'trace binding')
    c=obj(parse(context_raw),('schema','data_class','app_commit','fixture_sha256','plan_sha256','trace_sha256','evidence_kind','flags'))
    need(c['schema']=='a148-lifecycle-context/1' and c['data_class']=='synthetic' and c['app_commit']==app and c['fixture_sha256']==fixture and c['plan_sha256']==expected_plan_sha256 and c['trace_sha256']==digest(trace_raw),'context binding')
    need(c['evidence_kind'] in ('native_reported','test_double'),'invalid evidence kind');flags=obj(c['flags'],FLAGS);need(all(type(v) is bool for v in flags.values()),'invalid flag')
    s={k:snapshot(v,assets) for k,v in obj(t['snapshots'],STAGES).items()};bad=[];unknown=[];checks=0
    def check(code,ready,ok):
        nonlocal checks
        if not ready:unknown.append(code+'_UNMEASURED');return
        checks+=1
        if not ok:bad.append(code)
    common=all(flags[k] for k in FLAGS[:3]) and flags['quiescent'] and flags['history_controlled']
    inv=common and flags['inventory_complete'];ringok=common and flags['ring_complete']
    def get(stage,field):return None if s[stage] is None else s[stage][field]
    b=get('before','albums');a=get('applied','albums');bf=get('before','folders');af=get('applied','folders');pr=get('before','proposals')
    ready=inv and all(v is not None for v in (b,a,bf,af,pr))
    if ready:
        need(chosen<=set(pr) and targets<=set(b),'plan target absent in baseline')
        want={i:(title,f,set(m)) for i,(title,f,m) in b.items()};creates=[];new_folders=set(bf)
        for op in actions:
            title,f,_,m=pr[op['proposal_id']]
            if op['op']=='extend':
                i=op['album_id'];old_title,old_f,old_m=want[i];want[i]=(old_title,old_f,old_m|m)
            else:
                creates.append((title,f,m));new_folders.update(f[:i] for i in range(1,len(f)+1))
        def norm(values):return sorted((x[0],x[1],sorted(x[2])) for x in values)
        check('F6_EXISTING_ALBUMS_PRESERVED',True,all(a.get(i)==v for i,v in want.items()))
        check('F6_EXACT_NEW_ALBUMS',True,norm(v for i,v in a.items() if i not in b)==norm(creates))
        check('F6_EXACT_FOLDER_CHANGES',True,set(af)==new_folders and all(af.get(k)==i for k,i in bf.items()))
    else:
        for code in ('F6_EXISTING_ALBUMS_PRESERVED','F6_EXACT_NEW_ALBUMS','F6_EXACT_FOLDER_CHANGES'):check(code,False,False)
    for stage,baseline in (('reanalyzed','applied'),('undone','before'),('final','before')):
        for field in ('albums','folders'):
            x,y=get(stage,field),get(baseline,field)
            check('F6_'+stage.upper()+'_'+field.upper(),inv and x is not None and y is not None,x==y)
    # F6: all-safe replay only if independently confirmed all eligible targets were selected.
    pending=get('reanalyzed','pending');initial=get('before','pending')
    check('F6_NO_SECOND_SAFE_APPLY',inv and flags['all_safe_selected'] and initial is not None and initial==chosen and pending is not None,pending==set())
    x,y=get('before','remembered'),get('final','remembered')
    check('F6_REMEMBERED_STATE_RESTORED',inv and x is not None and y is not None,x==y)
    # Compare proposal content, not unstable trip IDs.
    x,y=get('before','proposals'),get('final','proposals')
    def semantic(v):return sorted((a,b,c,sorted(d)) for a,b,c,d in v.values())
    check('F5_F9_FINAL_PROPOSAL_CONTENT',common and x is not None and y is not None,x is not None and y is not None and semantic(x)==semantic(y))
    for stage in STAGES:
        r=get(stage,'ring')
        check('F8_PARTITION_'+stage.upper(),ringok and r is not None,r is not None and r['library']==len(assets)==r['total']+r['outside']+r['ignored']+r['excluded'] and r['total']==r['fully']+r['partial']+r['unsorted']+r['open'])
        check('F8_SORTED_LIST_'+stage.upper(),ringok and r is not None and r['fully_ids'] is not None,r is not None and r['fully_ids'] is not None and len(r['fully_ids'])==r['fully'])
    r0,r1=get('before','ring'),get('applied','ring')
    check('F8_APPLY_NOT_DECREASE',ringok and r0 is not None and r1 is not None,r0 is not None and r1 is not None and r1['fully']>=r0['fully'])
    for stage,baseline in (('applied','before'),('reanalyzed','before'),('undone','before'),('final','before')):
        x,y=get(stage,'ring'),get(baseline,'ring');check('F8_TOTAL_'+stage.upper(),ringok and x is not None and y is not None,x is not None and y is not None and x['total']==y['total'])
    for stage,baseline in (('reanalyzed','applied'),('undone','before'),('final','before')):
        x,y=get(stage,'ring'),get(baseline,'ring');check('F8_RING_'+stage.upper(),ringok and x is not None and y is not None and x['fully_ids'] is not None and y['fully_ids'] is not None,x==y)
    return dict(schema='a148-lifecycle-report/1',data_class='synthetic',not_a_gate=True,app_commit=app,fixture_sha256=fixture,comparison_commit=comparison_commit,plan_sha256=expected_plan_sha256,trace_sha256=digest(trace_raw),context_sha256=digest(context_raw),evidence_kind=c['evidence_kind'],checks=checks,findings=bad,unknown=unknown,status='FINDING' if bad else 'UNMEASURED' if unknown or not checks else 'PASS')


def read(p):
    with p.open('rb') as f:return f.read(MAX_BYTES+1)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('plan','trace','context','output'):p.add_argument(k,type=Path)
    p.add_argument('--plan-sha256',required=True);p.add_argument('--comparison-commit',required=True);a=p.parse_args()
    result=compare(read(a.plan),read(a.trace),read(a.context),expected_plan_sha256=a.plan_sha256,comparison_commit=a.comparison_commit)
    with a.output.open('xb') as f:f.write(canonical(result)+b'\n')


if __name__=='__main__':main()
