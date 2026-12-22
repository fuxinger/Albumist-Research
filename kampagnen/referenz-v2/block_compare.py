"""Offline A148 v2 block adapter, no Swift execution or external jobs.

Input layout: plan.json; fixtures/<seed>.json; exports/<seed>.json;
optional r3 truth/<seed>.json. A missing export is a failure, never a pass.
"""
import argparse
from hashlib import sha256
from pathlib import Path
import aggregate as ag
import contract_v2 as v
import reference as ref


def read(path,limit=ref.MAX_BYTES):
    with path.open('rb') as f:raw=f.read(limit+1)
    ag.need(0<len(raw)<=limit,'invalid file size')
    return raw


def compare_block(plan_raw,root,*,comparison_commit,default_tree=False):
    m,cases=ag.manifest(plan_raw);ag.need(comparison_commit==m['comparison_commit'],'comparison pin mismatch')
    ref.flag(default_tree);root=Path(root);rows=[]
    # Preflight all planned input bytes before processing observations.
    for seed,c in cases.items():
        raw=read(root/'fixtures'/(seed+'.json'));d=ref.load(raw)
        ag.need(sha256(raw).hexdigest()==c['fixture_sha256'] and d['provenance']['seed']==seed and d['provenance']['app_commit']==m['app_commit'],'fixture or app pin mismatch')
        if c['truth_canonical_sha256'] is not None:
            t=ref.strict_json(read(root/'truth'/(seed+'.json')))
            ag.need(t.get('schema')=='a141-truth/4' and sha256(v.canonical(t)).hexdigest()==c['truth_canonical_sha256'],'truth schema or pin mismatch')
            import verify_r3
            verify_r3.check_truth(d,t)
    for seed,c in sorted(cases.items(),key=lambda x:int(x[0])):
        raw=read(root/'fixtures'/(seed+'.json'))
        ag.need(sha256(raw).hexdigest()==c['fixture_sha256'],'fixture changed during compare')
        fail=dict(schema='a148-execution-failure/1',seed=seed,app_commit=m['app_commit'],fixture_sha256=c['fixture_sha256'])
        try:export=read(root/'exports'/(seed+'.json'))
        except FileNotFoundError:rows.append(dict(fail,reason='MISSING_EXPORT'));continue
        except ValueError:rows.append(dict(fail,reason='RESOURCE_LIMIT'));continue
        truth=None
        if c['truth_canonical_sha256'] is not None:
            truth=ref.strict_json(read(root/'truth'/(seed+'.json')))
            ag.need(sha256(v.canonical(truth)).hexdigest()==c['truth_canonical_sha256'],'truth changed during compare')
        try:
            obs=ref.strict_json(export)
            if truth is None:row=v.compare(raw,obs,expected_app_commit=m['app_commit'],default_tree=default_tree)
            else:row=v.compare_a141(raw,obs,truth,expected_app_commit=m['app_commit'],default_tree=default_tree)
        except ValueError:row=dict(fail,reason='INVALID_EXPORT')
        rows.append(row)
    lines=[ag.canonical(r) for r in rows]
    return b'\n'.join(lines)+b'\n',ag.aggregate(plan_raw,lines,comparison_commit=comparison_commit)


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('input',type=Path);p.add_argument('output',type=Path)
    p.add_argument('--comparison-commit',required=True);p.add_argument('--default-tree',action='store_true',help='Only with independently verified standard settings for ALL cases')
    a=p.parse_args();plan=read(a.input/'plan.json',ag.MAX_MANIFEST)
    rows,summary=compare_block(plan,a.input,comparison_commit=a.comparison_commit,default_tree=a.default_tree)
    # New directory only; absence of summary means no completed block publication.
    a.output.mkdir(exist_ok=False);(a.output/'records.jsonl').write_bytes(rows)
    (a.output/'summary.json').write_bytes(ag.canonical(summary)+b'\n')
    print(ag.canonical(summary).decode())


if __name__=='__main__':main()
