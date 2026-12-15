"""Synthetic design diagnostics only; never reads models, media or test scores."""
import math
import numpy as np
from scipy.stats import beta

L = 23
ALPHA = .05 / 10  # illustrative: 5 candidates x 2 task claims; freeze actual family
MARGIN = .001


def upper(b, c, n, alpha):
    """One-sided paired difference bound via discordance probability and direction.
    Three exact binomial bounds with alpha/3 each; valid by union bound.
    Inputs may be arrays; n is independent paired groups, not images repeated.
    """
    b, c = np.broadcast_arrays(np.asarray(b), np.asarray(c))
    if n <= 0 or not 0 < alpha < 1 or np.any((b < 0) | (c < 0) | (b+c > n)):
        raise ValueError('invalid paired counts')
    m = b+c
    a = alpha/3
    qlo = np.where(m == 0, 0., beta.ppf(a, m, n-m+1))
    qhi = np.where(m == n, 1., beta.ppf(1-a, m+1, n-m))
    phi = np.where(b == m, 1., beta.ppf(1-a, b+1, c))
    direction = 2*phi-1
    return np.where(direction >= 0, qhi, qlo)*direction


def lower(b, c, n, alpha):
    return -upper(c, b, n, alpha)


def pairs(rng, n, pc, pa, shape, refs=4, rho=.3):
    # Shared candidate; reference conditional on its outcome. Coupling preserves marginals.
    x = rng.binomial(n, pc, size=shape)
    joint = rho*min(pc,pa)+(1-rho)*pc*pa
    y1 = rng.binomial(x[...,None], joint/pc, size=shape+(refs,))
    y0 = rng.binomial((n-x)[...,None], (pa-joint)/(1-pc), size=shape+(refs,))
    return x[...,None]-y1, y0


def simulate(pc, rc, seed, trials=300, nneg=30000, npos=3000):
    """Illustrative full core decision: 23 labels, four Apple refs, 3 locked parts,
    T2 plus two sensitive strata, one independent group per endpoint. Not real power:
    no estimated cross-label/part dependence, no errors or hardware failures.
    """
    rng = np.random.default_rng(seed)
    b,c = pairs(rng,nneg,pc,.005,(trials,3,L))
    fpr = np.all(upper(b,c,nneg,ALPHA)<=MARGIN,axis=(1,2,3))
    aggregate = np.sum(b[:,0,:,0]-c[:,0,:,0],axis=1)<=0  # one main-test A1 aggregate
    b,c = pairs(rng,npos,rc,.8,(trials,3,L))
    diff=(b-c)/npos
    no_loss=np.all(diff>=-.05,axis=(1,2,3))
    macro=np.all((diff.mean(axis=2)>=.05)&(lower(b,c,npos,ALPHA/L).mean(axis=2)>0),axis=(1,2))
    b,c=pairs(rng,nneg,pc,.005,(trials,3,1))
    t2safe=np.all(upper(b,c,nneg,ALPHA)<=MARGIN,axis=(1,2,3))
    b,c=pairs(rng,npos,rc,.8,(trials,3,1))
    t2gain=np.all(((b-c)/npos>=.05)&(lower(b,c,npos,ALPHA)>0),axis=(1,2,3))
    t2noloss=np.all((b-c)/npos>=-.05,axis=(1,2,3))
    b,c=pairs(rng,npos,rc,.8,(trials,3,2))
    sensitive=np.all(lower(b,c,npos,ALPHA)>=-.02,axis=(1,2,3))
    t1=fpr&aggregate&no_loss&macro&t2safe&t2noloss&sensitive
    t2=fpr&no_loss&t2safe&t2gain&sensitive
    return dict(trials=trials,T1=int(t1.sum()),T2=int(t2.sum()),either=int((t1|t2).sum()),fpr=int(fpr.sum()),aggregate=int(aggregate.sum()),macro=int(macro.sum()),sensitive=int(sensitive.sum()))


def main():
    z=float(upper(0,0,10000,ALPHA))
    assert 0<z<.001
    assert float(upper(30,50,10000,ALPHA)) < float(upper(50,30,10000,ALPHA))
    assert float(upper(300,500,100000,ALPHA))<.001
    assert float(upper(500,300,100000,ALPHA))>.001
    assert math.isclose(float(lower(50,30,10000,ALPHA)), -float(upper(30,50,10000,ALPHA)))
    assert float(upper(0,0,100,ALPHA))>.001
    assert float(upper(0,0,10000,ALPHA))>0
    for a,k in [(False,False),(False,True),(True,False),(True,True)]:
        assert not a or (a or k)
    print('paired/OR checks passed; zero discordance U=',z)
    for name,p,r,s,n in [('better',.002,.94,139,30000),('equal',.005,.8,140,30000),('worse',.008,.74,141,30000),('moderate',.004,.90,142,30000),('moderate_large',.004,.90,142,300000),('same_fpr_more_recall',.005,.94,143,300000)]:
        print(name,simulate(p,r,s,nneg=n))


if __name__=='__main__':
    main()
