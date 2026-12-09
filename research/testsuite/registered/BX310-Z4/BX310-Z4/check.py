import json, math, pathlib, collections, itertools
P=pathlib.Path(__file__).parent
rows=json.loads((P/'raw.json').read_text());summary=json.loads((P/'summary.json').read_text());orig=json.loads((P/'swift.json').read_text());assert len(rows)==len(orig)==1152
# Independent formula for documented original cell calculation, with antimeridian correction.
def rawcell(lat,lon):
 step=25000/111320;y=math.floor(lat/step);x=math.floor(lon/(step/max(math.cos(math.radians((y+.5)*step)),.01)));return x,y
def cell(c):
 lat,lon=c;normal=rawcell(lat,lon)
 if lon<0 and rawcell(lat,lon+360)==rawcell(lat,180): return rawcell(lat,lon+360)
 return normal
def dist(a,b):
 def v(a):
  p,l=map(math.radians,a);return math.cos(p)*math.cos(l),math.cos(p)*math.sin(l),math.sin(p)
 x,y=v(a),v(b);chord=math.sqrt(sum((a-b)**2 for a,b in zip(x,y)));return 2*6371.0088*math.asin(min(1,chord/2))
byid={x['id']:x for x in orig};groups=collections.defaultdict(list);n=0
for r in rows:
 nights=collections.defaultdict(set);allcells=set()
 for c,e,d in zip(r['coords'],r['evening'],r['days']):
  cl=cell(c);allcells.add(cl)
  if e:nights[cl].add(d)
 pred=(len(nights),len(nights)>=3 and len(allcells)>=4 and max(map(len,nights.values()))/sum(map(len,nights.values()))<.5)
 assert tuple(r['original'])==pred==(byid[r['id']]['stops'],byid[r['id']]['kind']=='roadTrip')
 groups[(r['family'],r['split'],r['seed'])].append(r);assert len(r['pred'])==24;n+=1
checks=0;maxerr=0
for g in groups.values():
 assert len(g)==4
 ref=g[0]
 for r in g[1:]:
  for i,j in itertools.combinations(range(24),2):
   delta=abs(dist(ref['coords'][i],ref['coords'][j])-dist(r['coords'][i],r['coords'][j]));maxerr=max(delta,maxerr);assert delta<1e-6;checks+=1
for m,t in summary['selected'].items():
 totals={k:sum(abs(r['pred'][f'{m}:{k}'][0]-r['truth']) for r in rows if r['split']=='dev') for k in [10,15,20,25,30,40]};assert t==min(totals,key=lambda k:(totals[k],k))
for split,methods in summary['scores'].items():
 sub=[r for r in rows if r['split']==split]
 for m,stat in methods.items():
  def p(r):return r['original'] if m=='original' else r['pred'][f'{m}:{summary["selected"][m]}']
  def verify(a,s):
   assert s['n']==len(a);assert s['exact']==sum(p(r)[0]==r['truth'] for r in a);assert abs(s['mae']-sum(abs(p(r)[0]-r['truth']) for r in a)/len(a))<1e-12;assert s['road_wrong']==sum(p(r)[1]!=r['road'] for r in a)
  verify(sub,stat)
  for f,s in stat['families'].items():verify([r for r in sub if r['family']==f],s)
  assert stat['geo_variable']==sum(len(set(tuple(p(r)) for r in g))>1 for (f,s,seed),g in groups.items() if s==split)
print('original independent grid calculations:',n,'pair-distance rotation checks:',checks,'max abs km:',maxerr,'stored candidate predictions:',len(rows)*24,'selected threshold and summary counts checked; not independent linkage rerun')
