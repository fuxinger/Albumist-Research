"""Frozen development calibration; count all challenge failures without retuning."""
import argparse,collections,hashlib,json,pathlib,statistics
p=argparse.ArgumentParser();p.add_argument('--dir',type=pathlib.Path,required=True);a=p.parse_args();d=a.dir
parts={s:json.loads((d/(s+'.json')).read_text()) for s in ('dev','challenge','stereo')};rows=[r for j in parts.values() for r in j['rows']];meta=parts['dev']['meta'];assert all(j['meta']==meta and j['disparity_sha256']==parts['dev']['disparity_sha256'] and j['versions']==parts['dev']['versions'] for j in parts.values());assert len(rows)==891 and len({(r['id'],r['kind'],r['ref']) for r in rows})==891
threshold={'sift':6,'orb':8};grid=[.9,.8,.65,.5];names={r['id']:r['split'] for r in meta};groups=collections.defaultdict(list)
for r in rows:
    assert r['split']==names[r['id']];groups[r['split'],r['id'],r['kind']].append(r)
    for m,t in threshold.items():
        z=r[m];n,k=z['ratio_matches'],z['inliers'];assert 0<=k<=n and z['score']==(k if n and k/n>=.5 else 0) and 0<=z['agree']<=z['eligible']
        if z['score']<t:assert z['eligible']==z['agree']==0
        assert all(e>=0 for e in z['measured_errors'])
assert len(groups)==108
for (s,n,k),g in groups.items():assert len(g)=={'dev':5,'challenge':10,'stereo':12}[s] and {r['ref'] for r in g}=={x for x,y in names.items() if s=='stereo' or y!='stereo' and (s=='challenge' or y=='dev')}
def stat(m,t,s,kind=None):
    out=collections.Counter(queries=0,pos=0,neg=0,fp=0,top1=0,other_view_n=0,other_view_fp=0)
    for (split,n,k),g in groups.items():
        if s!=split or kind is not None and k!=kind:continue
        pos=next(r for r in g if r['ref']==n);neg=[r for r in g if r['ref']!=n];hard=[r for r in neg if names[r['ref']]=='stereo' and split=='stereo']
        def accept(r):
            z=r[m];return z['score']>=threshold[m] and (t is None or z['eligible']>=8 and z['agree']/z['eligible']>=t)
        out.update(queries=1,pos=int(accept(pos)),neg=len(neg),fp=sum(map(accept,neg)),top1=int(all(pos[m]['score']>r[m]['score'] for r in neg)),other_view_n=len(hard),other_view_fp=sum(map(accept,hard)))
    return dict(out)
fit={};summary={}
for m in threshold:
    fit[m]=[dict(gate=t,**stat(m,t,'dev')) for t in grid];ok=[r for r in fit[m] if r['fp']*100<=r['neg']];t=max(ok,key=lambda r:r['pos'])['gate'] if ok else 2.;summary[m]={'threshold':threshold[m],'gate':t}
    for s in parts:summary[m][s]={'original':stat(m,None,s),'gated':stat(m,t,s)}
    summary[m]['stereo_variants']={k:{'original':stat(m,None,'stereo',k),'gated':stat(m,t,'stereo',k)} for k in sorted({r['kind'] for r in rows})}
    e=next(r[m]['measured_errors'] for r in rows if (r['id'],r['kind'],r['ref'])==('left','identity','right'));summary[m]['measured_left_to_right']={'valid':len(e),'within3px':sum(x<=3 for x in e),'median_px':statistics.median(e) if e else None}
r={'source_files':meta,'disparity_sha256':parts['dev']['disparity_sha256'],'versions':parts['dev']['versions'],'part_sha256':{s:hashlib.sha256((d/(s+'.json')).read_bytes()).hexdigest() for s in parts},'pair_records':len(rows),'query_groups':len(groups),'original_score_contracts':sum(j['original_score_contracts'] for j in parts.values()),'fit':fit,'summary':summary}
(d/'summary.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({m:{k:v for k,v in z.items() if k!='stereo_variants'} for m,z in summary.items()},indent=2))
