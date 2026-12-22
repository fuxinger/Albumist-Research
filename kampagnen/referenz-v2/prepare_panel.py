"""Prepare A141 boundary panel. Separate reference truth from observable input."""
import argparse
from collections import Counter
from hashlib import sha256
from pathlib import Path
import panel_r4 as p
import reference as ref
from contract_v2 import canonical


def digest(raw):return sha256(raw).hexdigest()


def confirmed_homes(d):
    """The confirmed home of this world, once; s-home except where a rule needs another one."""
    known=set(d['truth']['confirmed_home_assets']);out=[]
    for a in d['assets']:
        if a['id'] in known and a['location'] is not None and a['location'] not in out:out.append(a['location'])
    return out


def build(*,app_commit,generator_blob,spec_blob):
    for value in (app_commit,generator_blob,spec_blob):ref.pin(value,40)
    files={};rows=[]
    for case in p.CASES:
        raw,side=p.generate(case,app_commit=app_commit,generator_blob=generator_blob,spec_blob=spec_blob)
        stats=p.verify(raw,side);d=ref.load(raw);truth=ref.strict_json(side)
        event_counts=Counter(x['capture'] for x in truth['events'].values())
        # Only physical observations: group IDs for explicitly modelled burst events.
        observed=dict(schema='a141-boundary-input/1',data_class='synthetic',test_clock=truth['test_clock'],
                      assets=d['assets'],albums=d['albums'],settings=d['settings'],
                      burst_ids={k:x['capture'] if event_counts[x['capture']]>1 else None for k,x in truth['events'].items()})
        # Not a native import format. The Swift harness adapts observations and
        # executes the separate scripted actions, without reading expected results.
        actions=canonical(dict(schema='a141-boundary-actions/1',data_class='synthetic',actions=truth['actions'],
                               confirmed_home_locations=confirmed_homes(d)))
        input_bytes=canonical(observed)
        files['reference/'+case+'.json']=raw;files['truth/'+case+'.json']=side
        files['input/'+case+'.json']=input_bytes;files['actions/'+case+'.json']=actions
        rows.append(dict(stats,seed=d['provenance']['seed'],fixture_sha256=digest(raw),truth_sha256=digest(side),input_sha256=digest(input_bytes),actions_sha256=digest(actions)))
    manifest=dict(schema='a141-boundary-manifest/1',data_class='synthetic',app_commit=app_commit,generator_blob=generator_blob,spec_blob=spec_blob,cases=rows,not_a_gate=True)
    return files,manifest


def main():
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('output',type=Path);a.add_argument('--app-commit',required=True);a.add_argument('--generator-blob',required=True);a.add_argument('--spec-blob',required=True);args=a.parse_args()
    files,m=build(app_commit=args.app_commit,generator_blob=args.generator_blob,spec_blob=args.spec_blob)
    args.output.mkdir(exist_ok=False)
    for name in ('reference','truth','input','actions'):(args.output/name).mkdir()
    for name,raw in files.items():(args.output/name).write_bytes(raw)
    (args.output/'manifest.json').write_bytes(canonical(m)+b'\n')


if __name__=='__main__':main()
