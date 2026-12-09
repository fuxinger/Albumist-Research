import json,collections,datetime,zoneinfo
x=json.load(open('cases.json')); y=json.load(open('results.json')); assert len(x)==len(y); assert all(a['id']==b['id'] for a,b in zip(x,y)); g=collections.defaultdict(lambda:[0,0,0,0]); bad=[]
for a,b in zip(x,y):
 end=datetime.datetime.fromtimestamp(a['end'],zoneinfo.ZoneInfo(a['zone'])); start=datetime.datetime.fromtimestamp(a['start'],zoneinfo.ZoneInfo(a['zone'])); assert end.date()-start.date()==datetime.timedelta(days=1); assert (end.hour<4)==a['dayTrip']; assert end.isoformat()==a['local']; k=(a['zone'],a['transition']); p=g[k];p[0]+=1;p[1]+=(b['kind']=='dayTrip')!=a['dayTrip'];p[2]+=b['candidateDayTrip']!=a['dayTrip'];p[3]+=b['detectedKinds']!=[b['kind']]
 if (b['kind']=='dayTrip')!=a['dayTrip']:bad.append({**a,**b})
print(g);print('bad',len(bad)); print(bad[:4]);json.dump({'groups':[dict(zone=k[0],transition=k[1],n=v[0],originalErrors=v[1],candidateErrors=v[2],detectorDisagreements=v[3]) for k,v in g.items()],'errors':bad},open('analysis.json','w'),indent=2)
