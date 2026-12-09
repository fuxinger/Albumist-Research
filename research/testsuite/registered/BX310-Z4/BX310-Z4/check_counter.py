import pathlib,json,math,collections
P=pathlib.Path(__file__).parent;rows=json.loads((P/'counter_raw.json').read_text());out={x['id']:x for x in json.loads((P/'counter_swift.json').read_text())};s=json.loads((P/'counter_summary.json').read_text());assert len(rows)==len(out)==320
def xy(lat,lon):
 step=25000/111320;y=math.floor(lat/step);return math.floor(lon*max(.01,math.cos(math.radians((y+.5)*step)))/step),y
def cell(lat,lon):
 return xy(lat,lon+360) if lon<0 and xy(lat,lon+360)==xy(lat,180) else xy(lat,lon)
for r in rows:
 cells=[cell(*p) for p in r['coords']];c=collections.defaultdict(set);truth=collections.defaultdict(set)
 for i,k in enumerate(cells):
  if r['evening'][i]:c[k].add(r['days'][i]);truth[r['labels'][i]].add(r['days'][i])
 def road(c,alln):return len(c)>=3 and alln>=4 and max(map(len,c.values()))/sum(map(len,c.values()))<.5
 assert [len(c),road(c,len(set(cells)))]==r['original']==[out[r['id']]['stops'],out[r['id']]['kind']=='roadTrip'];assert r['truth']==len(truth);assert r['road']==road(truth,len(set(r['labels'])));assert len(r['pred'])==31
for k,v in s['dev_losses'].items():assert v==sum(2 if r['pred'][k] is None else abs(r['pred'][k][0]-r['truth']) for r in rows if r['split']=='dev')
assert s['selected']==min(s['dev_losses'],key=s['dev_losses'].get)
for split,methods in s['scores'].items():
 sub=[r for r in rows if r['split']==split]
 for name,stats in methods.items():
  def check(rs,t):
   pairs=[(r,r['original'] if name=='original' else r['pred'][s['selected'] if name=='support' else name]) for r in rs];accepted=[(r,p) for r,p in pairs if p is not None];assert t['n']==len(rs) and t['accepted']==len(accepted);assert t['exact']==sum(r['truth']==p[0] for r,p in accepted);assert t['road_wrong']==sum(r['road']!=p[1] for r,p in accepted);assert t['mae']==(sum(abs(r['truth']-p[0]) for r,p in accepted)/len(accepted) if accepted else None)
  check(sub,stats)
  for fam,fs in stats['families'].items():check([r for r in sub if r['family']==fam],fs)
print('320 original output reconstructions, 320 truth reconstructions, 9920 candidate records and all selected summaries checked; not independent linkage execution')
