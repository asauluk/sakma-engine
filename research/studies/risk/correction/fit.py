"""Fits C1 (captures) and C2 (full) on train.npy, checks picks on val.npy, writes corr.npz"""
import numpy as np
N=['takes pawn','takes minor','takes rook','takes queen','taker value','taker king','average','floor-avg','ceil-avg','N','B','R','Q','K','advance','rank','new squares','cap mid','cap late','cap many hidden','distance','floor behind','floor ahead','floor middle']
def prep(p):
    R=np.load(p);R=R[np.argsort(R[:,1],kind='stable')];u,t=np.unique(R[:,1],return_inverse=True);return R[:,0].astype(int),t,R[:,2].astype(float),R[:,3].astype(float),R[:,4:].astype(float)
def fit(cols,g,t,A,V,X):
    st=np.flatnonzero(np.r_[True,t[1:]!=t[:-1]]);best=np.maximum.reduceat(A,st)[t];k=A>best-.3;t,y,x=t[k],(V-A)[k],X[k][:,cols];n=np.bincount(t,minlength=t.max()+1);w=1/np.maximum(n,1)[t]
    y=y-np.bincount(t,y,len(n))[t]*w;x=x-np.stack([np.bincount(t,x[:,j],len(n))[t]*w for j in range(x.shape[1])],1);b=np.linalg.solve((x*w[:,None]).T@x+1e-3*len(n)*np.eye(len(cols))*.01,(x*w[:,None]).T@y);return b,1-((y-x@b)**2*w).sum()/(y**2*w).sum()
def picks(b,g,t,A,V,X):
    st=np.flatnonzero(np.r_[True,t[1:]!=t[:-1]]);en=np.r_[st[1:],len(t)];s=A+X@b;p=np.array([a+A[a:e].argmax() for a,e in zip(st,en)]);q=np.array([a+s[a:e].argmax() for a,e in zip(st,en)]);d=V[q]-V[p];gg=g[p];u,ix=np.unique(gg,return_inverse=True);S,n=np.bincount(ix,d),np.bincount(ix);r=np.random.default_rng(0);k=r.integers(0,len(u),(2000,len(u)));m=S[k].sum(1)/n[k].sum(1)
    return d.mean(),*np.quantile(m,[.025,.975]),(p!=q).mean(),(V[p]-A[p]).mean()
tr,va=prep('train.npy'),prep('val.npy');print('turns',tr[1].max()+1,va[1].max()+1,'moves',len(tr[1]));W=np.zeros((2,24))
for k,(nm,cols) in enumerate([('C1 captures',[0,1,2,3,4,5]),('C2 full',list(range(24)))]):
    b,r2=fit(cols,*tr);W[k,cols]=b;print(nm,'share of within-turn shortfall explained %.3f'%r2);print('  ',', '.join('%s %+.3f'%(N[c],v) for c,v in zip(cols,b)));print('   true value gained per turn on other games %+.4f [%+.4f %+.4f], changes the move in %.2f of turns (plain shortfall %.4f)'%picks(W[k],*va))
np.savez('corr.npz',w=W)
