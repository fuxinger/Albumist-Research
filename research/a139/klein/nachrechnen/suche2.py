import sys; sys.path.insert(0,'/tmp/nr/mein')
from daten import *
tx=json.load(open(R+'texte.json')); a=json.load(open(R+'anfragen.json'))['anfragen']; saetze=[s for v in tx.values() for s in v]
e=json.load(open(R+'gesperrt/ergebnis/ergebnis.json'))['5']; off={q['de']:q for q in e['anfragen']}
m=np.flatnonzero((quelle=='reise')&(teil=='pruef')); M={}
for x,f in(('B','siglip2'),('C','pe')):
    z=np.load(H+f'modelle/{f}.npz'); v=lade(f)[m]; M[x]=(v/np.linalg.norm(v,axis=1,keepdims=True),z['texte']/np.linalg.norm(z['texte'],axis=1,keepdims=True))
print('Sätze',len(saetze),'Texte',list(tx)[-3:]); ab=[]; mi={}
for q in a:
    ja=[ALLE.index(t) for t in q['ja']]; ne=[ALLE.index(t) for t in q['nein']]; w=wahr[m]
    r=(w[:,ja]==1).all(1)&(w[:,ne]==0).all(1); n=int(r.sum()); falsch=(w[:,ja]==0).any(1)|(w[:,ne]==1).any(1); unk=(w[:,ja+ne]==-1).any(1)
    if n<5: print('fällt weg',q['de'],n, q['de'] in off); continue
    o=off.get(q['de']); 
    if o is None or o['richtige_fotos']!=n: ab.append((q['de'],n,o and o['richtige_fotos']))
    for sp in('de','en'):
        k=[i for i,s in enumerate(saetze) if s==q[sp]]
        for x in M:
            if not k: print('Text fehlt',q[sp]); continue
            s=M[x][0]@M[x][1][k[0]]; s=np.where(unk,-9,s); top=np.argsort(-s,kind='stable')[:10]; p=r[top].sum()/min(10,n); mi.setdefault(f'{x} {sp}',[]).append(p)
            if o and abs(round(p,2)-o[f'{x} {sp}'])>.011: ab.append((q['de'],x,sp,round(p,2),o[f'{x} {sp}']))
print('Abweichungen',ab); print({k:(round(100*np.mean(v),1),len(v)) for k,v in mi.items()}); print({k:round(v[0],1) for k,v in e['unter_den_ersten_zehn'].items()},len(off))
