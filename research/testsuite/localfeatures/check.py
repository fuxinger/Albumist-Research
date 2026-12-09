import json,pathlib,hashlib,collections,itertools,skimage,sklearn
P=pathlib.Path(__file__).parent;j=json.loads((P/'results.json').read_text());m={x['id']:x for x in j['meta']};rows=j['rows'];assert len(m)==10 and len(rows)==675
for r in m.values():
 p=(pathlib.Path(skimage.__file__).parent/'data' if r['package']=='skimage' else pathlib.Path(sklearn.__file__).parent/'datasets/images')/r['source'];b=p.read_bytes();assert len(b)==r['bytes'] and hashlib.sha256(b).hexdigest()==r['sha256']
groups=collections.defaultdict(list)
for r in rows:
 assert r['split']==m[r['id']]['split'];groups[r['split'],r['id'],r['kind']].append(r)
 for a in ['sift','orb']:
  v=r[a];n,k=v['ratio_matches'],v['inliers'];assert 0<=k<=n and v['inlier_fraction']==(k/n if n else 0) and v['score']==(k if n and k/n>=.5 else 0);assert v['truth_median_error'] is None or r['id']==r['ref'] and k>=4 and v['truth_median_error']>=0
 assert 0<=r['dct']<=1
assert len(groups)==90
for (s,q,k),g in groups.items():
 assert set(r['ref'] for r in g)=={x for x in m if s=='challenge' or m[x]['split']=='dev'} and len(g)==(10 if s=='challenge' else 5)
def stats(a,t,s,k=None):
 z=collections.Counter(queries=0,pos=0,fp=0,neg=0,top1=0,geom_over4=0,geom_measured=0)
 for (split,q,kind),g in groups.items():
  if split!=s or k is not None and k!=kind:continue
  val=lambda r:r['dct'] if a=='dct' else -r[a]['score'];lim=t if a=='dct' else -t
  p=next(r for r in g if r['ref']==q);n=[r for r in g if r['ref']!=q];ok=val(p)<=lim
  z.update(queries=1,pos=int(ok),fp=sum(val(r)<=lim for r in n),neg=len(n),top1=int(all(val(p)<val(r) for r in n)))
  if ok and a!='dct' and p[a]['truth_median_error'] is not None:z.update(geom_measured=1,geom_over4=int(p[a]['truth_median_error']>4))
 return dict(z)
checks=0
for a,fit in j['fit'].items():
 for r in fit:assert {k:v for k,v in r.items() if k!='threshold'}==stats(a,r['threshold'],'dev');checks+=1
 good=[r for r in fit if r['fp']*100<=r['neg']];t=max(good,key=lambda r:r['pos'])['threshold'];s=j['summary'][a];assert t==s['threshold']
 for k in ['dev','challenge']:assert s[k]==stats(a,t,k);checks+=1
 for k,r in s['variants'].items():assert r==stats(a,t,'challenge',k);checks+=1
print(f'PASS 10 source SHA256 hashes, 675 pair records, 90 query groups, 1350 local score contracts, {checks} aggregate rows. No independent descriptor/Homography rerun.')
