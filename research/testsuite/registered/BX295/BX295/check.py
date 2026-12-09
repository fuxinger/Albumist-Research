import json, pathlib
p=pathlib.Path(__file__).parent;r=json.loads((p/'raw.json').read_text());s=json.loads((p/'summary.json').read_text())['splits']; n=0
for split,t in s.items():
 for m,a in t['place'].items():
  x=[z for z in r if z['split']==split]; accepted=[z for z in x if z['place'][m]!=None];assert (len(x),len(accepted),sum(z['place'][m]!=z['truth'] for z in accepted))==(a['n'],a['accepted'],a['wrong']);n+=len(x)
 for m,a in t['chapter'].items():
  x=[z for z in r if z['split']==split and z['i']]; pos={ (z['seed'],z['i']) for z in x if z['chapter'][m] is True}; truth={(z['seed'],z['i']) for z in x if z['boundary']};assert (len(pos&truth),len(pos-truth),len(truth-pos),sum(z['chapter'][m] is None for z in x))==(a['tp'],a['fp'],a['fn'],a['unknown']);n+=len(x)
assert len({(z['seed'],z['i']) for z in r})==len(r)
print(n,'stored method decisions recounted; not independent predictor execution')
