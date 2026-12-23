import sys,os; os.environ['OMP_NUM_THREADS']='1'; os.environ['OPENBLAS_NUM_THREADS']='1'; sys.argv=['x','10']; exec(open('/tmp/nr/mein/kenn2.py').read().split("unsicher={'sonne'")[0])
from sklearn.linear_model import LogisticRegression as LR
from sklearn.model_selection import GroupKFold
from sklearn.metrics import average_precision_score as AP
import time,warnings; warnings.filterwarnings('ignore')
n=lambda x:x/np.maximum(np.linalg.norm(x,axis=1,keepdims=True),1e-9)
L=lade('labels'); A=n(lade('abdruck')); X={'A2':L*3,'A3':A*np.sqrt(20),'A4':np.hstack([L*3,A*np.sqrt(20)]),'B':n(lade('siglip2'))*np.sqrt(20),'C':n(lade('pe'))*np.sqrt(20),'D':n(lade('dinov2'))*np.sqrt(20)}
YA=np.column_stack([wahr[:,:20],stoerer]); dev=teil=='entwicklung'
def lern(a):
    x,t=a; t0=time.time(); j=T.index(t); q=['reise','stoerer'] if t=='stoerer' else ['reise','coco']
    m=np.flatnonzero(dev&np.isin(quelle,q)&(YA[:,j]>=0)); y=YA[m,j]
    if len(m)>7000:   # nur zum Tempo: alle Ja, dazu zufaellig 5.000 Nein, danach wieder richtig gewichtet
        r=np.random.default_rng(1); ne=m[y==0]; k=np.sort(np.r_[m[y==1],r.choice(ne,5000,replace=False)]); wn=len(ne)/5000; m=k; y=YA[m,j]; w=np.where(y==0,wn,1.)
    else: w=np.ones(len(m))
    F=X[x][m]; best=None
    for C in(.3,3.):
        p=np.zeros(len(m))
        for tr,te in GroupKFold(3).split(F,y,gruppe[m]): p[te]=LR(C=C,max_iter=300).fit(F[tr],y[tr],sample_weight=w[tr]).decision_function(F[te])
        s=AP(y,p,sample_weight=w); best=max(best or(-1,0),(s,C))
    s=LR(C=best[1],max_iter=500).fit(F,y,sample_weight=w).decision_function(X[x][K])
    mm=np.flatnonzero(np.isin(Q,q)&(W[:,j]>=0)); yy=W[mm,j]; ein=np.ones((1,len(mm)),np.float32); a1=((g['dokument'][mm]>=.5)|g['utility'][mm]) if t=='stoerer' else g['A1s'][mm,j]>=.8
    aus={}
    for q1 in q:
        z=(Q[mm]==q1)&(yy==1)
        if z.sum()>=40: aus[q1]=(round(100*gef(s[mm],yy,a1,ein,Q[mm]==q1)[0],1),round(100*gef(g[x][mm,j],yy,a1,ein,Q[mm]==q1)[0],1))
    from scipy.stats import spearmanr
    np.save(f'/tmp/nr/mein/kopf-{x}-{t}.npy',s)
    return x,t,aus,round(AP(yy,s[mm]),3),round(AP(yy,g[x][mm,j]),3),round(spearmanr(s[mm],g[x][mm,j])[0],3),round(time.time()-t0)
if __name__=='__main__':
    auf=[(x,t) for t in('meer','essen','berge','hund','auto','katze','pferd','motorrad','flug','zug','boote','kunst','wald','blumen','stoerer') for x in('A4','B','C','D','A3','A2')]
    print('Arm Thema | gefunden eigen/offiziell je Quelle | mittlere Praezision eigen, offiziell | Rang-Uebereinstimmung | s',flush=True)
    with PE(4) as ex:
        for e in ex.map(lern,auf): print(*e,flush=True)
