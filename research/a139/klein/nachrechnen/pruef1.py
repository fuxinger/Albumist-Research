import sys; sys.path.insert(0,'/tmp/nr/mein')
from daten import *
L=lade('labels'); a1s=np.stack([L[:,spalten(APP[t])].max(1) for t in TH],1); dok=L[:,spalten(DOK)].max(1)
for t in TH: 
    f=[x for x in APP[t] if x not in LAB]
    if f: print('nicht bei Apple:',t,f)
print('nicht bei Apple: dok',[x for x in DOK if x not in LAB])
g=dict(np.load(R+'gesperrt/ergebnis/ergebnis.npz',allow_pickle=True)); k=np.array([pos[i] for i in g['id']])
print('Bilder Prüfteil gleich:',set(g['id'])==set(np.array(ids)[teil=='pruef']), len(set(g['id'])))
print('Wahrheit gleich je Quelle:',{q:int((g['wahr'][g['quelle']==q]!=wahr[k][g['quelle']==q]).sum()) for q in set(g['quelle'])})
print('Gruppe/Quelle:',(g['gruppe']!=gruppe[k]).sum(),(g['quelle']!=quelle[k]).sum())
print('utility',(g['utility']!=utility[k]).sum(),'dok max Abw.',np.abs(g['dokument']-dok[k]).max())
print('A1s max Abw. je Thema',np.abs(g['A1s'][:,:20]-a1s[k]).max(0).round(4))
print('A1s Störer gegen dok',np.abs(g['A1s'][:,20]-dok[k]).max(), 'Werte bei utility',np.unique(g['A1s'][utility[k],20])[-3:])
np.savez('/tmp/nr/mein/basis.npz',a1s=a1s,dok=dok)
rp=(quelle=='reise')&(teil=='pruef'); cp=(quelle=='coco')&(teil=='pruef')
print('ja Reise',{t:int((wahr[rp,i]==1).sum()) for i,t in enumerate(TH)}); print('ja COCO',{t:int((wahr[cp,i]==1).sum()) for i,t in enumerate(TH)})
sp=(quelle=='stoerer')&(teil=='pruef'); print('Störer',[(v,int((stoerer[sp]==v).sum())) for v in(1,0,-1)],'gute Reise',int((stoerer[rp]==0).sum()))
