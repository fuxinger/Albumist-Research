import json,random,pathlib
P=pathlib.Path(__file__).parent

def gen(seed,split):
 r=random.Random(seed);k=seed%5;stress=split=='stress'; base=set(range(8));other=set(range(8,16));hist=[dict(id='A',place=0,assets=sorted(base),active=True),dict(id='B',place=0,assets=sorted(other),active=True),dict(id='D',place=0,assets=[0,1,8,9],active=False)]
 truth='A' if k in (1,2,4) else 'NEW'; cur=set(r.sample(sorted(base),r.randint(2,8))) if truth=='A' else set(range(20,28)); complete=k!=2
 if k==3:cur|=set(r.sample(sorted(base),3)) # imported copies with distinct canonical IDs, apparent IDs collide
 canonical=cur-base if k==3 else cur.copy()
 if k==4:hist[1]['assets']=sorted(other|set(r.sample(sorted(cur),min(3,len(cur)))))
 if stress and r.random()<.45:canonical|=set(r.sample(sorted(other),2)) # corrupted source token
 if stress and r.random()<.2:canonical=set(r.sample(range(16),2))
 permission=r.random()>.25;revision=r.random()>.25;scope=r.random()>.25;action=r.random()>.25
 true_authority=permission and revision and scope and action
 # stale apparent metadata deliberately makes correlation fail in stress; true authority independent
 observed_revision=revision or (stress and r.random()<.4)
 return dict(seed=seed,split=split,regime=k,truth=truth,history=hist,assets=sorted(cur),canonical=sorted(canonical),complete=complete,permission=permission,revision=revision,scope=scope,action=action,observed_revision=observed_revision,true_authority=true_authority)

def overlap(o,t):
 x=set(o['assets']);scores=[(len(x&set(h['assets']))/len(x|set(h['assets'])),h['id']) for h in o['history'] if h['active']]; best=sorted(scores,reverse=True);return best[0][1] if best[0][0]>=t and best[0][0]>best[1][0] else ('NEW' if best[0][0]<t and o['complete'] else None)
def gate(o):
 x=set(o['canonical']);matches=[h['id'] for h in o['history'] if h['active'] and x.intersection(h['assets'])];return matches[0] if len(matches)==1 else ('NEW' if not matches and o['complete'] else None)
rows=[gen(i,s) for s,b,n in [('dev',29600,40),('validation',29700,40),('test',29800,80),('stress',29900,80)] for i in range(b,b+n)]
thresholds=[.1,.25,.5,.75];dev=[o for o in rows if o['split']=='dev']; scores={t:sum(1 if overlap(o,t)==o['truth'] else -3 if overlap(o,t)!=None else 0 for o in dev) for t in thresholds};t=max(thresholds,key=lambda t:(scores[t],t))
for o in rows:
 o['pred']={'destination':'A','overlap':overlap(o,t),'gate':gate(o)}
 o['auth']={'identity_only':o['pred']['gate']=='A','revision_gate':all(o[k] for k in ['permission','observed_revision','scope','action'])}
summary={}
for s in ['dev','validation','test','stress']:
 x=[o for o in rows if o['split']==s]; summary[s]={'identity':{m:{'correct':sum(o['pred'][m]==o['truth'] for o in x),'wrong':sum(o['pred'][m]!=None and o['pred'][m]!=o['truth'] for o in x),'unknown':sum(o['pred'][m]==None for o in x),'false_carryover':sum(o['truth']=='NEW' and o['pred'][m] not in ['NEW',None] for o in x)} for m in ['destination','overlap','gate']},'authority':{m:{'tp':sum(o['auth'][m] and o['true_authority'] for o in x),'fp':sum(o['auth'][m] and not o['true_authority'] for o in x),'fn':sum(not o['auth'][m] and o['true_authority'] for o in x)} for m in ['identity_only','revision_gate']}}
(P/'raw.json').write_text(json.dumps(rows,separators=(',',':')));(P/'summary.json').write_text(json.dumps(dict(threshold=t,dev_scores=scores,splits=summary),indent=2));print(json.dumps(dict(threshold=t,dev_scores=scores,splits=summary),indent=2))
