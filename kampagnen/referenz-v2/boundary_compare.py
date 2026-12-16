"""A148 offline comparison for the pinned A141 boundary panel (not the v1 oracle).
No native execution. Context attestations come from the independent harness,
not the app exporter; this module validates binding, not their factual truth.
"""
import argparse
from collections import Counter
from hashlib import sha256
from pathlib import Path
import reference as ref
import aggregate as ag
import panel_r4 as panel
from properties_r2 import observed

CONTEXT = ('build_verified input_replayed clock_geocoder_controlled '
           'home_context_controlled classification_complete core_scope_complete '
           'core_config_five proposal_scope_complete r2_active shared_actor_controlled')
FIELDS = {'reference': 'fixture_sha256', 'truth': 'truth_sha256',
          'input': 'input_sha256', 'actions': 'actions_sha256'}


def digest(raw):return sha256(raw).hexdigest()


def read(path):
    with Path(path).open('rb') as f:raw=f.read(ref.MAX_BYTES+1)
    ref.need(0<len(raw)<=ref.MAX_BYTES,'file size')
    return raw


def load_plan(root, expected_sha):
    root=Path(root);ref.pin(expected_sha,64);raw=read(root/'manifest.json')
    ref.need(digest(raw)==expected_sha,'manifest pin mismatch')
    m=ref.obj(ref.strict_json(raw),'schema data_class app_commit generator_blob spec_blob cases not_a_gate')
    ref.need(m['schema'] in ('a141-boundary-manifest/1','a141-variant-manifest/1') and m['data_class']=='synthetic' and m['not_a_gate'] is True,'manifest schema')
    for key in ('app_commit','generator_blob','spec_blob'):ref.pin(m[key],40)
    rows=ref.seq(m['cases']);variant=m['schema']=='a141-variant-manifest/1'
    if variant:
        import r4_variants
        ref.need(len(rows)==1 and type(rows[0]) is dict and rows[0].get('case') in r4_variants.PROFILES,'variant profile mismatch')
        cases=(rows[0]['case'],);verify=r4_variants.verify
    else:
        cases=panel.CASES;verify=panel.verify
    ref.need(len(rows)==len(cases),'panel size mismatch')
    out=[]
    for case,row in zip(cases,rows):
        ref.obj(row,'case seed assets episodes travel travel_checks actions exact_groups fixture_sha256 truth_sha256 input_sha256 actions_sha256')
        ref.need(row['case']==case and (variant or row['seed']==str(panel.CASES.index(case))),'case or seed mismatch');ag.seed_key(row['seed'])
        blobs={}
        for folder,key in FIELDS.items():
            ref.pin(row[key],64);b=read(root/folder/(case+'.json'));ref.need(digest(b)==row[key],'panel file pin mismatch');blobs[folder]=b
        d=ref.load(blobs['reference']);prov=d['provenance']
        ref.need(prov['seed']==row['seed'] and prov['app_commit']==m['app_commit'] and prov['generator_blob']==m['generator_blob'] and prov['fixture_blob']==m['spec_blob'],'fixture provenance')
        stats=verify(blobs['reference'],blobs['truth'])
        ref.need(all(row[k]==v for k,v in stats.items()),'panel statistics mismatch')
        out.append((row,blobs))
    return m,out


def bound_context(raw,row,m,export_hash):
    c=ref.obj(ref.strict_json(raw),'schema data_class case app_commit input_sha256 actions_sha256 observation_sha256 evidence_kind flags')
    ref.need(c['schema']=='a148-boundary-context/1' and c['data_class']=='synthetic' and c['case']==row['case'] and c['app_commit']==m['app_commit'] and c['observation_sha256']==export_hash,'context binding')
    for k in ('input_sha256','actions_sha256'):ref.need(c[k]==row[k],'context input pin mismatch')
    ref.enum(c['evidence_kind'],'native_reported test_double')
    flags=ref.obj(c['flags'],CONTEXT)
    for v in flags.values():ref.flag(v)
    return c


def evaluate(raw,truth,o,app,flags):
    d,core,homes,places,trips=observed(raw,o,app)
    t=ref.strict_json(truth);bad=[];unknown=[];checks=0
    def check(code,condition,ok):
        nonlocal checks
        if not condition:unknown.append(code+'_UNMEASURED');return
        checks+=1
        if not ok:bad.append(code)
    common=all(flags[k] for k in ('build_verified','input_replayed','clock_geocoder_controlled','home_context_controlled'))
    travel={k for e in d['truth']['episodes'] for k in e['members']};home=set(d['truth']['home_assets'])
    shared={k for k,e in t['events'].items() if e['role']=='shared'}
    # Planned history is not proof of actual history. Do not compare final state
    # to baseline truth when actions were requested and no trace contract exists.
    if t['actions']:
        return dict(checks=0,findings=[],unknown=['NATIVE_ACTION_TRACE_REQUIRED'],status='UNMEASURED')
    cls=common and flags['classification_complete']
    if travel:check('TRAVEL_PHOTO_CLASSIFIED_HOME',cls and homes is not None,homes is not None and not homes&travel)
    scope=common and flags['proposal_scope_complete'] and flags['r2_active']
    if shared:scope=scope and flags['shared_actor_controlled']
    for code,groups in [('HOME_PHOTO_IN_TRIP_ALBUM',trips),('HOME_PHOTO_IN_PLACE_ALBUM',places)]:
        if home:check(code,scope and groups is not None,groups is not None and not any(g&home for g in groups))
    expected=t['expected_core_trips']
    if expected is not None:
        check('CORE_MINIMUM_BOUNDARY' if t['schema']=='a141-variant-truth/1' else 'CORE_FOUR_FIVE_BOUNDARY',common and flags['core_scope_complete'] and flags['core_config_five'] and core is not None,
              core is not None and sorted(map(sorted,core))==sorted(map(sorted,expected)))
    expected=t['expected_trip_proposals']
    if expected is not None:
        # Shared-photo membership is not decided by this panel. Project only
        # those IDs away, never home/foreign IDs or duplicate required groups.
        actual=None if trips is None else [g-shared for g in trips]
        if actual is not None and shared and any(not g for g in actual):
            unknown.append('SHARED_ONLY_GROUP_UNSPECIFIED');actual=[g for g in actual if g]
        check('EXACT_TRAVEL_PROPOSALS_DIFFER',scope and actual is not None,
              actual is not None and sorted(map(sorted,actual))==sorted(map(sorted,expected)))
    elif t['expected_core_trips'] is None:unknown.append('EXACT_PROPOSAL_EXPECTATION_UNSPECIFIED')
    unnamed={k for e in d['truth']['episodes'] if e['destination']['city'] is None for k in e['members']}
    if unnamed:check('UNNAMED_PLACE_ALBUM',scope and places is not None,places is not None and not any(g&unnamed for g in places))
    return dict(checks=checks,findings=bad,unknown=unknown,
                status='FINDING' if bad else 'UNMEASURED' if unknown or not checks else 'PASS')


def compare_panel(root,observations,contexts,*,manifest_sha256,comparison_commit):
    ref.pin(comparison_commit,40);m,plan=load_plan(root,manifest_sha256);rows=[]
    for row,blobs in plan:
        case=row['case'];r=dict(case=case,seed=row['seed'],fixture_sha256=row['fixture_sha256'],truth_sha256=row['truth_sha256'],input_sha256=row['input_sha256'],actions_sha256=row['actions_sha256'],observation_sha256=None,context_sha256=None,evidence_kind=None)
        try:export=read(Path(observations)/(case+'.json'))
        except FileNotFoundError:rows.append(dict(r,status='EXECUTION_FAILURE',reason='MISSING_EXPORT'));continue
        except ValueError:rows.append(dict(r,status='EXECUTION_FAILURE',reason='INVALID_EXPORT'));continue
        r['observation_sha256']=digest(export)
        try:
            o=ref.strict_json(export);observed(blobs['reference'],o,m['app_commit'])
        except ValueError:rows.append(dict(r,status='EXECUTION_FAILURE',reason='INVALID_EXPORT'));continue
        try:craw=read(Path(contexts)/(case+'.json'))
        except FileNotFoundError:rows.append(dict(r,status='UNMEASURED',checks=0,findings=[],unknown=['CONTEXT_MISSING']));continue
        except ValueError:rows.append(dict(r,status='EXECUTION_FAILURE',reason='INVALID_CONTEXT'));continue
        r['context_sha256']=digest(craw)
        try:c=bound_context(craw,row,m,r['observation_sha256'])
        except ValueError:rows.append(dict(r,status='EXECUTION_FAILURE',reason='INVALID_CONTEXT'));continue
        r['evidence_kind']=c['evidence_kind']
        rows.append(dict(r,**evaluate(blobs['reference'],blobs['truth'],o,m['app_commit'],c['flags'])))
    summary=dict(schema='a148-boundary-summary/1',data_class='synthetic',not_a_gate=True,
                 manifest_sha256=manifest_sha256,panel_schema=m['schema'],app_commit=m['app_commit'],comparison_commit=comparison_commit,
                 planned=len(plan),statuses=dict(Counter(r['status'] for r in rows)),
                 evidence_kinds=dict(Counter(r['evidence_kind'] or 'unattested' for r in rows)),
                 checks=sum(r.get('checks',0) for r in rows),findings=dict(Counter(k for r in rows for k in r.get('findings',[]))),
                 unknown=dict(Counter(k for r in rows for k in r.get('unknown',[]))),
                 failures=dict(Counter(r['reason'] for r in rows if 'reason' in r)),
                 records_sha256=digest(ag.canonical(rows)))
    return dict(summary=summary,records=rows)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('panel','observations','contexts','output'):p.add_argument(name,type=Path)
    p.add_argument('--manifest-sha256',required=True);p.add_argument('--comparison-commit',required=True);a=p.parse_args()
    result=compare_panel(a.panel,a.observations,a.contexts,manifest_sha256=a.manifest_sha256,comparison_commit=a.comparison_commit)
    with a.output.open('xb') as f:f.write(ag.canonical(result)+b'\n')
    print(ag.canonical(result['summary']).decode())


if __name__=='__main__':main()
