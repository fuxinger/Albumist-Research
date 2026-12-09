import json,sys,itertools,hashlib
from pathlib import Path
import numpy as np, sklearn
from scipy.special import expit
from sklearn.linear_model import LogisticRegression
from statistics import mean
REGIMES=('known','hidden','drift')
ARMS=('generic','naive','seen','ips','oracle_ips','explicit','hybrid')
def make(seed,regime):
    rng=np.random.default_rng(seed)
    # Dimensions: aesthetic, recency, broad motif attributes (all synthetic).
    personal=rng.normal(0,1,4);personal/=max(np.linalg.norm(personal),.001)
    def photos(n,test):
        x=rng.normal(0,1,(n,6));latent=rng.normal(0,1,n)
        beta=personal if not (test and regime=='drift') else -.5*personal+.5*rng.normal(0,1,4)
        utility=.35*x[:,0]+.15*x[:,1]+1.7*(x[:,2:]@beta)+(1.25 if regime=='hidden' else .65)*latent
        rel=expit(utility)
        y=rng.random(n)<rel
        visible=expit(-.7+1.6*x[:,0]+.9*x[:,1]);actual=expit(-.7+1.6*x[:,0]+.9*x[:,1]+(1.8*latent if regime=='hidden' else 0))
        exposed=rng.random(n)<actual
        # Imperfect implicit response even for exposed photos.
        click=exposed & (rng.random(n)<np.where(y,.80,.08))
        # Explicit labels: fixed 24, independent sampling except drift stress where preferentially exposed.
        prob=np.where(exposed,1.,.15) if regime=='drift' else np.ones(n)
        explicit=rng.choice(n,24,replace=False,p=prob/prob.sum());ratings=y[explicit] ^ (rng.random(24)<.05)
        return dict(x=x,rel=rel,y=y,visible=visible,actual=actual,exposed=exposed,click=click,explicit=explicit,ratings=ratings)
    return photos(240,False),photos(120,True)
def fit_predict(train,test,arm,c=1,cap=10,ew=4):
    x=train['x'];e=train['exposed'];click=train['click'];ix=train['explicit'];ratings=train['ratings']
    if arm=='generic':return test['x'][:,0]
    if arm=='naive':X=x;Y=click;W=np.ones(len(x))
    elif arm=='explicit':X=x[ix];Y=ratings;W=np.ones(len(ix))
    else:
        X=x[e];Y=click[e];W=np.ones(e.sum())
        if arm in ('ips','oracle_ips','hybrid'):
            prop=train['actual' if arm=='oracle_ips' else 'visible'];W=np.minimum(1/np.maximum(prop[e],1e-6),cap)
        if arm=='hybrid':X=np.concatenate([X,x[ix]]);Y=np.concatenate([Y,ratings]);W=np.concatenate([W,np.full(len(ix),ew)])
    # Fallback for degenerate class distribution; weights normalized for comparable regularization.
    if len(np.unique(Y))<2:return np.full(len(test['x']),float(np.mean(Y)) if len(Y) else .5)
    model=LogisticRegression(C=c,solver='lbfgs',max_iter=300).fit(X,Y,sample_weight=W/W.mean());return model.decision_function(test['x'])
def score(test,pred):
    order=np.argsort(-pred,kind='stable')[:10];true=np.argsort(-test['rel'],kind='stable')[:10];gains=test['rel'];discount=1/np.log2(np.arange(2,12))
    return {'ndcg':float((gains[order]*discount).sum()/(gains[true]*discount).sum()),'top10_recall':len(set(order)&set(true))/10,'utility':float(gains[order].mean()),'chosen':order.tolist(),'truth':true.tolist()}
def opts(arm):
    if arm=='generic':return [(1,10,4)]
    return list(itertools.product((.1,1,10),(3,10,30) if arm in ('ips','oracle_ips','hybrid') else (10,),(1,4,16) if arm=='hybrid' else (4,)))
def run():
    dev=[(reg,10000+100*i+j,*make(10000+100*i+j,reg)) for i,reg in enumerate(REGIMES) for j in range(12)]
    test=[(reg,20000+100*i+j,*make(20000+100*i+j,reg)) for i,reg in enumerate(REGIMES) for j in range(32)]
    rows=[];params={};tuning={}
    for arm in ARMS:
        results=[]
        for opt in opts(arm):results.append({'opt':opt,'ndcg':mean(score(te,fit_predict(tr,te,arm,*opt))['ndcg'] for _,_,tr,te in dev)})
        best=max(results,key=lambda r:r['ndcg']);params[arm]=best;tuning[arm]=results
        for reg,seed,tr,te in test:
            pred=fit_predict(tr,te,arm,*best['opt']);rows.append({'regime':reg,'seed':seed,'arm':arm,**score(te,pred),'relevance':te['rel'].tolist()})
    summary={reg:{arm:{metric:mean(r[metric] for r in rows if r['regime']==reg and r['arm']==arm) for metric in ('ndcg','top10_recall','utility')} for arm in ARMS} for reg in REGIMES}
    feedback={reg:{'mean_exposed':mean(int(tr['exposed'].sum()) for re,_,tr,te in test if re==reg),'mean_clicks':mean(int(tr['click'].sum()) for re,_,tr,te in test if re==reg),'unexposed_relevant_fraction':mean(float(tr['y'][~tr['exposed']].mean()) for re,_,tr,te in test if re==reg),'explicit':24} for reg in REGIMES}
    # Profile-level paired bootstrap of ndcg difference (descriptive synthetic distribution only).
    rng=np.random.default_rng(246250);intervals={}
    for reg in REGIMES:
        base={r['seed']:r['ndcg'] for r in rows if r['regime']==reg and r['arm']=='seen'}
        intervals[reg]={}
        for arm in ('ips','oracle_ips','explicit','hybrid'):
            d=np.array([r['ndcg']-base[r['seed']] for r in rows if r['regime']==reg and r['arm']==arm]);b=d[rng.integers(0,len(d),(2000,len(d)))].mean(1);intervals[reg][arm]={'delta':float(d.mean()),'percentile':[float(x) for x in np.quantile(b,[.025,.975])]}
    out=dict(versions={'numpy':np.__version__,'sklearn':sklearn.__version__},params=params,tuning=tuning,summary=summary,feedback=feedback,intervals=intervals,rows=rows,dev_profiles=len(dev),test_profiles=len(test),witness={'same_history':True,'two_new_photo_features_identical':True,'latent_meaning_a':[1,0],'latent_meaning_b':[0,1],'claim':'same observable evidence permits opposite memory preference; no algorithm can identify both'})
    Path(sys.argv[1]).write_text(json.dumps(out,indent=2));print(json.dumps({k:out[k] for k in ('params','summary','feedback','intervals')},indent=2))
if __name__=='__main__':run()
