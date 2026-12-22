"""A148 F11: controlled late-photo extension witness, not a product gate."""
import argparse
from pathlib import Path
from lifecycle_compare import obj, need, string, pin, seq, unique, parse, digest, canonical, read, snapshot

FLAGS=('build_verified','clean_independent_trip','only_planned_import','complete_proposals','inventory_complete','quiescent','extend_applied')


def times(x):
    need(type(x) is dict and all(type(v) is int for v in x.values()),'invalid independent time map')
    for k in x:string(k)
    return x


def proposals(rows,assets):
    if rows is None:return None
    out={}
    for r in seq(rows):
        obj(r,('id','title','members'));i=string(r['id']);need(i not in out,'duplicate proposal ID')
        out[i]=(string(r['title']),unique(r['members'],assets))
    return out


def inventory(x,assets):
    if x is None:return None
    obj(x,('albums','folders'))
    return snapshot(dict(x,proposals=None,ring=None,pending_safe_ids=None,remembered_album_ids=None),assets)


def compare(plan_raw,trace_raw,context_raw,*,expected_plan_sha256,comparison_commit):
    need(digest(plan_raw)==pin(expected_plan_sha256,64),'plan pin mismatch');pin(comparison_commit,40)
    p=obj(parse(plan_raw),('schema','data_class','app_commit','before_fixture_sha256','after_fixture_sha256','baseline_asset_ids','original_times','late_times','album_id'))
    need(p['schema']=='a148-late-photo-plan/1' and p['data_class']=='synthetic','plan schema')
    app=pin(p['app_commit'],40);before=pin(p['before_fixture_sha256'],64);after=pin(p['after_fixture_sha256'],64);need(before!=after,'unchanged fixture')
    initial=unique(p['baseline_asset_ids']);old=times(p['original_times']);new=times(p['late_times']);target=string(p['album_id'])
    need(len(old)>=2 and set(old)<=initial and len(new)==3 and not set(new)&initial,'invalid isolated late-photo witness')
    lo,hi=min(old.values()),max(old.values());n=sorted(new.values());need(n[0]<lo<n[1]<hi<n[2],'need before, middle, after witnesses')
    final=initial|set(new);wanted=set(old)|set(new)
    t=obj(parse(trace_raw),('schema','data_class','app_commit','plan_sha256','before_fixture_sha256','after_fixture_sha256','baseline_proposals','reanalyzed_proposals','recommendation','before_inventory','after_inventory'))
    need(t['schema']=='a148-late-photo-trace/1' and t['data_class']=='synthetic' and t['app_commit']==app and t['plan_sha256']==expected_plan_sha256 and t['before_fixture_sha256']==before and t['after_fixture_sha256']==after,'trace binding')
    c=obj(parse(context_raw),('schema','data_class','plan_sha256','trace_sha256','evidence_kind','flags'))
    need(c['schema']=='a148-late-photo-context/1' and c['data_class']=='synthetic' and c['plan_sha256']==expected_plan_sha256 and c['trace_sha256']==digest(trace_raw),'context binding')
    need(c['evidence_kind'] in ('native_reported','test_double'),'evidence kind');flags=obj(c['flags'],FLAGS);need(all(type(v) is bool for v in flags.values()),'invalid flags')
    a=proposals(t['baseline_proposals'],initial);b=proposals(t['reanalyzed_proposals'],final)
    i=inventory(t['before_inventory'],initial);j=inventory(t['after_inventory'],final)
    rec=t['recommendation']
    if rec is not None:
        obj(rec,('proposal_id','action','album_id'));string(rec['proposal_id']);string(rec['action'])
        if rec['album_id'] is not None:string(rec['album_id'])
    findings=[];unknown=[];checks=0
    def check(code,measured,ok):
        nonlocal checks
        if not measured:unknown.append(code+'_UNMEASURED');return
        checks+=1
        if not ok:findings.append(code)
    ready=all(flags[k] for k in FLAGS[:3]) and flags['quiescent']
    pr=ready and flags['complete_proposals'];ir=ready and flags['inventory_complete']
    old_groups=[] if a is None else [(k,v) for k,v in a.items() if v[1]&set(old)]
    baseline=len(old_groups)==1 and old_groups[0][1][1]==set(old)
    check('F11_BASELINE_TRIP',pr and a is not None,baseline)
    new_groups=[] if b is None else [(k,v) for k,v in b.items() if v[1]&wanted]
    complete=len(new_groups)==1 and new_groups[0][1][1]==wanted
    check('F11_ONE_COMPLETE_TRIP',pr and b is not None,complete)
    pair=pr and baseline and complete
    check('F11_STABLE_ID',pair,pair and old_groups[0][0]==new_groups[0][0])
    check('F11_STABLE_TITLE',pair,pair and old_groups[0][1][0]==new_groups[0][1][0])
    check('F11_EXTEND_RECOMMENDATION',pr and complete and rec is not None,pr and complete and rec is not None and rec['proposal_id']==new_groups[0][0] and rec['action']=='extendExisting' and rec['album_id']==target)
    basealbums=None if i is None else i['albums'];finalalbums=None if j is None else j['albums']
    have=basealbums is not None and target in basealbums and set(old)<=basealbums[target][2]
    check('F11_EXISTING_TARGET',ir and basealbums is not None,have)
    apply=ir and flags['extend_applied'] and have and finalalbums is not None
    expected=None
    if have:
        expected=dict(basealbums);title,folder,m=expected[target];expected[target]=(title,folder,m|set(new))
    check('F11_EXACT_INVENTORY_AFTER_EXTEND',apply,apply and finalalbums==expected)
    fi=None if i is None else i['folders'];fj=None if j is None else j['folders']
    check('F11_NO_NEW_FOLDERS',apply and fi is not None and fj is not None,fi==fj)
    return dict(schema='a148-late-photo-report/1',data_class='synthetic',not_a_gate=True,app_commit=app,comparison_commit=comparison_commit,plan_sha256=expected_plan_sha256,trace_sha256=digest(trace_raw),context_sha256=digest(context_raw),evidence_kind=c['evidence_kind'],checks=checks,findings=findings,unknown=unknown,status='FINDING' if findings else 'UNMEASURED' if unknown or not checks else 'PASS')


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('plan','trace','context','output'):p.add_argument(k,type=Path)
    p.add_argument('--plan-sha256',required=True);p.add_argument('--comparison-commit',required=True);a=p.parse_args()
    r=compare(read(a.plan),read(a.trace),read(a.context),expected_plan_sha256=a.plan_sha256,comparison_commit=a.comparison_commit)
    with a.output.open('xb') as f:f.write(canonical(r)+b'\n')


if __name__=='__main__':main()
