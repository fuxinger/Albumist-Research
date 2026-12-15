"""Synthetic independent reproduction of Claude's A1-only T2 FPR check."""
import numpy as np
from scipy.stats import beta
A=.005; M=.001

def upper(b,c,n,a):
    m=b+c
    qlo=np.where(m==0,0.,beta.ppf(a/3,m,n-m+1))
    qhi=np.where(m==n,1.,beta.ppf(1-a/3,m+1,n-m))
    p=np.where(b==m,1.,beta.ppf(1-a/3,b+1,c))
    return (2*p-1)*np.where(p>=.5,qhi,qlo)

def pairs(rng,n,pc,pa,shape,rho):
    pa=np.asarray(pa); x=rng.binomial(n,pc,size=shape)
    joint=rho*np.minimum(pc,pa)+(1-rho)*pc*pa
    y1=rng.binomial(x[...,None],np.clip(joint/pc,0,1),size=shape+(len(pa),))
    y0=rng.binomial((n-x)[...,None],np.clip((pa-joint)/(1-pc),0,1),size=shape+(len(pa),))
    return x[...,None]-y1,y0

def main():
    for i,base in enumerate((.001,.005,.01),1):
        pa=np.array([base,.8*base,.8*base,.8*base]); b,c=pairs(np.random.default_rng(i),60000,.8*base,pa,(1000,3),.3)
        up=upper(b[:,:,0],c[:,:,0],60000,A)<=M
        print(base,up[:,0].sum(),np.all(up[:,:2],axis=1).sum(),np.all(up,axis=1).sum())
    assert upper(0,0,6394,A)<=M<upper(0,0,6393,A)
    # Synthetic severe time/resolution drift: candidate adds 1% false positives.
    for k in (1,2):
        b=np.zeros((1,3),int); c=np.zeros_like(b);b[0,k]=600
        up=upper(b,c,60000,A)<=M
        assert up[0,0] and not np.all(up)
    print('3 assertions passed')
if __name__=='__main__':main()
