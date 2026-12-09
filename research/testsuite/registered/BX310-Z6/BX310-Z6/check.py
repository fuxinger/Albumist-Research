import pathlib,json,statistics,itertools,collections
P=pathlib.Path(__file__).parent;n=0;metrics=0;algebra=0;counter=0
for name in ['regression','new','large']:
 rows=json.loads((P/f'{name}_cases.json').read_text());d={m:json.loads((P/f'{name}_{m}.json').read_text()) for m in ['original','fast','slow']};s=json.loads((P/f'{name}_summary.json').read_text());assert len(rows)==s['rows'];eq=dis=nd=0
 for i,r in enumerate(rows):
  assert all(v[i]['id']==r['id'] for v in d.values());p=list(map(set,r['proposals']));a=list(map(set,r['albums']));u=set().union(*p);first={}
  for k in r['order']:
   for x in p[k]:first.setdefault(x,k)
  for album in a:
   counts=collections.Counter(first[x] for x in album if x in first)
   for prop in p:
    assert sum(counts.values())-len(album&prop)==len(album&(u-prop));algebra+=1
  assert d['fast'][i]['results']==d['slow'][i]['results'];eq+=1
  if r['family']=='disjoint':nd+=1;assert d['original'][i]['results']==d['fast'][i]['results'];dis+=1
  for m in d:
   used=[]
   for result in d[m][i]['results']:
    k=int(result['proposal'][1:]);seen=set()
    if result['status']=='extendable':used.append(result['best']);assert int(result['best'][1:]) not in r['restricted']
    for c in result['candidates']:
     j=int(c['album'][1:]);assert j not in seen;seen.add(j);shared=len(a[j]&p[k]);assert shared==c['shared'];assert abs(shared/len(a[j])-c['purity'])<1e-12;assert abs(shared/len(p[k])-c['coverage'])<1e-12;assert [k,j] not in r['rejected'];metrics+=1
     if m!='original' and c['relation']=='broaderCollection':assert len(a[j]&(u-p[k]))/len(a[j])>=.2
   assert len(used)==len(set(used))
  n+=1
 assert (eq,dis,nd)==(s['fast_slow_equal'],s['original_fast_disjoint_equal'],s['disjoint'])
 for key,arms in s['scales'].items():
  scale,f=key.split(':');ids=[r['id'] for r in rows if r['scale']==int(scale) and r['family']==f];assert len(ids)==9
  for arm,t in arms.items():
   for field,stored,fac in [('ns','median_ms',1e6),('photoReads','median_photoReads',1),('reads','median_reads',1),('runs','median_runs',1)]:assert abs(statistics.median(d[arm][i][field]/fac for i in ids)-t[stored])<1e-10;counter+=1
print(f'{n} inputs / {n*3} method calls; {algebra} exact set equalities; {metrics} candidate metrics and restrictions; {counter} counter/timing summaries independently checked. Functional equivalence limited to recorded fields.')
