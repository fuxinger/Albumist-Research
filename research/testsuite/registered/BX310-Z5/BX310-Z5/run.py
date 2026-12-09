import pathlib,random,itertools,json,subprocess,sys,collections
P=pathlib.Path(__file__).parent;rows=[];families=['disjoint','adjacent','nested','equal','mixed'];perms=list(itertools.permutations(range(3)))
for fi,f in enumerate(families):
 for seed in range(60):
  r=random.Random(51000+fi*100+seed);w=r.randint(8,18);offset=r.randint(0,5)
  if f=='disjoint':ranges=[(0,w),(w+2,2*w+2),(2*w+4,3*w+4)]
  if f=='adjacent':ranges=[(0,w),(w//2,w+w//2),(w,2*w)]
  if f=='nested':ranges=[(0,3*w),(w//2,2*w),(w,w+w//2)]
  if f=='equal':ranges=[(0,w)]*3
  if f=='mixed':ranges=[(0,2*w),(w,3*w),(w//2,2*w+w//2)]
  proposals=[list(map(str,range(a+offset,b+offset))) for a,b in ranges];
  # One pure subset/whole proposal album, second possibly broader with unrelated members.
  who=seed%3;ps=proposals[who];k=r.randint(max(3,len(ps)//3),len(ps));album0=sorted(r.sample(ps,k));pool=list(set().union(*map(set,proposals)));pool.sort();album1=sorted(r.sample(pool,r.randint(3,len(pool))));album1+=list(map(str,range(100,100+seed%5)))
  names=['Alfa Zeitraum','Beta Zeitraum','Gamma Zeitraum'];anames=['Erinnerungen A','Erinnerungen B'];
  if seed%7==0:anames[0]=names[who]
  restricted=[1] if seed%11==0 else []
  rejected=[[who,0]] if seed%13==0 else []
  for order in perms:rows.append(dict(id=len(rows),family=f,seed=seed,proposals=proposals,albums=[album0,album1],order=order,names=names,albumNames=anames,restricted=restricted,rejected=rejected))
(P/'cases.json').write_text(json.dumps(rows,separators=(',',':')));out={}
for name,exe in [('original',sys.argv[1]),('candidate',sys.argv[2])]:
 p=subprocess.run([exe],input=json.dumps(rows).encode(),capture_output=True,check=True);(P/f'{name}.json').write_bytes(p.stdout);out[name]={x['id']:x['results'] for x in json.loads(p.stdout)}
summary={};
for name,v in out.items():
 def status(r):return [(a['proposal'],a['status'],a.get('best')) for a in v[r['id']]]
 def full(r):return json.dumps(v[r['id']],sort_keys=True)
 summary[name]={}
 for f in families+['ALL']:
  sub=[r for r in rows if f=='ALL' or r['family']==f];groups=collections.defaultdict(list)
  for r in sub:groups[(r['family'],r['seed'])].append(r)
  pureBroader=0;ext=0
  for r in sub:
   for a in v[r['id']]:
    i=int(a['proposal'][1:]);pureBroader+=sum(c['relation']=='broaderCollection' and set(r['albums'][int(c['album'][1:])])<=set(r['proposals'][i]) for c in a['candidates']);ext+=a['status']=='extendable'
  summary[name][f]=dict(groups=len(groups),full_variant=sum(len(set(map(full,g)))>1 for g in groups.values()),status_variant=sum(len(set(map(str,map(status,g))))>1 for g in groups.values()),pure_broader=pureBroader,extensions=ext)
summary['changed_status_calls']=sum([(a['proposal'],a['status'],a.get('best')) for a in out['original'][r['id']]]!=[(a['proposal'],a['status'],a.get('best')) for a in out['candidate'][r['id']]] for r in rows)
(P/'summary.json').write_text(json.dumps(summary,indent=2));print(json.dumps(summary,indent=2))
