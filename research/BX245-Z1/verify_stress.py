import json,sys,hashlib
from pathlib import Path
from statistics import mean
base=Path(__file__).resolve().parent;r=json.loads((base/'results.json').read_text());s=json.loads((base/'stress.json').read_text());rows=s['rows'];assert len(rows)==288 and len({(x['name'],x['kind'],x['amount'],tuple(x['offset'])) for x in rows})==288
assert s['source_sha256']==hashlib.sha256((base/'results.json').read_bytes()).hexdigest()
for method,v in s['summary'].items():
 d=[x['pair'][1][method]-x['pair'][0][method] for x in rows];assert v=={'correct':sum(z>1e-8 for z in d),'wrong':sum(z< -1e-8 for z in d),'tie':sum(abs(z)<=1e-8 for z in d)}
exact=[]
for c,t in zip(r['crops'],s['contain']):
 a,b,d,e=c['target'];x,y,X,Y=c['candidates'][0]['box'];p=min(X-x,d-a)*min(Y-y,e-b)/((d-a)*(e-b));h,w=c['image_shape'];k=c['aspect'][0]/c['aspect'][1];fill=min(w/h/k,k/(w/h));assert abs(t['fill']-fill)<1e-12;exact.append(p)
assert sum(x<1-1e-8 for x in exact)==s['impossible_cover'];assert abs(mean(t['fill'] for t in s['contain'])-s['mean_contain_fill'])<1e-12
out={'status':'PASS','rows':len(rows),'score_comparisons':len(rows)*len(s['summary']),'continuous_infeasible':sum(x<1-1e-8 for x in exact),'source_sha256':hashlib.sha256((base/'stress.json').read_bytes()).hexdigest()}
Path(sys.argv[1]).write_text(json.dumps(out,indent=2));print(out)
