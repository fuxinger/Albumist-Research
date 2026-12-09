import pathlib,json,itertools,collections,math
P=pathlib.Path(__file__).parent;rows=json.loads((P/'cases.json').read_text());s=json.loads((P/'summary.json').read_text());assert len(rows)==1800;by={r['id']:r for r in rows};orig={};checks=0;changes=0
for method in ['original','candidate']:
 data=json.loads((P/f'{method}.json').read_text());assert len(data)==len(rows);groups=collections.defaultdict(list);v={}
 for output in data:
  r=by[output['id']];a=output['results'];v[r['id']]=a;assert len(a)==3;used=[]
  for item in a:
   i=int(item['proposal'][1:]);p=set(r['proposals'][i]);seen=set()
   for c in item['candidates']:
    j=int(c['album'][1:]);assert j not in seen;seen.add(j);album=set(r['albums'][j]);shared=len(album&p);assert c['shared']==shared and abs(c['coverage']-shared/len(p))<1e-12 and abs(c['purity']-shared/len(album))<1e-12;assert c['editable']==(j not in r['restricted']);assert [i,j] not in r['rejected'];checks+=1
    if method=='candidate' and c['relation']=='broaderCollection':
     siblings=set().union(*(set(q) for k,q in enumerate(r['proposals']) if k!=i));other=len((album-p)&siblings);assert other>0 and other/len(album)>=.2
   if item['status']=='extendable':
    assert item['best'] is not None;j=int(item['best'][1:]);assert j not in r['restricted'] and [i,j] not in r['rejected'];used.append(j)
  assert len(used)==len(set(used));groups[(r['family'],r['seed'])].append((r,a))
  if method=='original':orig[r['id']]=a
  else:
   if r['family']=='disjoint':assert a==orig[r['id']]
   changes+= [(x['proposal'],x['status'],x.get('best')) for x in a]!=[(x['proposal'],x['status'],x.get('best')) for x in orig[r['id']]]
 for f in ['disjoint','adjacent','nested','equal','mixed','ALL']:
  selected=[g for (fam,seed),g in groups.items() if fam==f or f=='ALL'];assert len(selected)==s[method][f]['groups'];fv=sv=pb=ext=0
  for g in selected:
   assert len(g)==6;assert set(tuple(r['order']) for r,a in g)==set(itertools.permutations(range(3)))
   fv+=len({json.dumps(a,sort_keys=True) for r,a in g})>1
   sv+=len({tuple((x['proposal'],x['status'],x.get('best')) for x in a) for r,a in g})>1
   for r,a in g:
    for x in a:
     ext+=x['status']=='extendable';p=set(r['proposals'][int(x['proposal'][1:])]);pb+=sum(c['relation']=='broaderCollection' and set(r['albums'][int(c['album'][1:])])<=p for c in x['candidates'])
  assert (fv,sv,pb,ext)==tuple(s[method][f][k] for k in ['full_variant','status_variant','pure_broader','extensions'])
assert changes==s['changed_status_calls'];print('3600 result sets, 10800 proposal results,',checks,'candidate metrics/restriction checks; one-extension invariant, disjoint controls, exclusive broader condition and summary checks passed. Not independent matcher reexecution.')
