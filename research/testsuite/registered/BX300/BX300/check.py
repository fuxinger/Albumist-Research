import pathlib,json
p=pathlib.Path(__file__).parent;r=json.loads((p/'raw.json').read_text());s=json.loads((p/'summary.json').read_text())['splits'];n=0
for split,d in s.items():
 x=[o for o in r if o['split']==split]
 for m,a in d['identity'].items():
  groups=[[],[],[]]
  for o in x:groups[0 if o['pred'][m]==o['truth'] else 2 if o['pred'][m] is None else 1].append(o)
  assert list(map(len,groups))==[a['correct'],a['wrong'],a['unknown']];assert sum(o['truth']=='NEW' and o['pred'][m] not in ['NEW',None] for o in groups[1])==a['false_carryover'];n+=len(x)
 for m,a in d['authority'].items():
  pos={o['seed'] for o in x if o['auth'][m]}; true={o['seed'] for o in x if o['true_authority']};assert (len(pos&true),len(pos-true),len(true-pos))==(a['tp'],a['fp'],a['fn']);n+=len(x)
print(n,'stored decisions independently recounted; not actual product or independent prediction run')
