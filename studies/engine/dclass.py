# E22a: 32 v 200 guessed boards, v 200 weighed by "the enemy did not take our king last turn"
from deval import *; from scipy.optimize import minimize
def g(f):
    d=np.load(f);C,M=d['C'].astype(float),d['M'];Y=np.unpackbits(d['Y'],axis=1);return C,M,Y[np.arange(len(Y)),M[:,0]].astype(float),d['X']
Cc,Mc,yc,Xc=g('/tmp/dc_cal.npz');C,M,y,X=g('/tmp/dc_te.npz')
def W(C,L): l=np.r_[1,np.exp(L)];return (C[:,5:10]@l)/np.maximum(C[:,:5]@l,1e-9),C[:,:5]@l
def F(C,L): p,_=W(C,L);p=np.clip(p,0,1);return np.c_[np.log((p*200+.1)/(200.2-p*200)),p*200<.5]
def loss(L): f=F(Cc,L);return bits(f,lr(f,yc),yc).mean()+1e-5*(L**2).sum()
s=minimize(loss,np.array([0,-1,0,-2.]),method='Nelder-Mead',options=dict(maxiter=250));print('weights L1-L4',np.exp(s.x).round(3))
s32=lambda M:np.c_[np.log((M[:,1]+.3)/(32.6-M[:,1])),M[:,1]==0];Z=np.zeros(4);G=M[:,3].astype(int)+128*M[:,4];nc,n=pred('/tmp/net_d2.npz',Xc,Mc),pred('/tmp/net_d2.npz',X,M)
A={'32 boards':(s32(Mc),s32(M)),'200 boards':(F(Cc,Z),F(C,Z)),'200 weighed':(F(Cc,s.x),F(C,s.x)),'200 weighed + network':(np.c_[F(Cc,s.x),nc],np.c_[F(C,s.x),n])};B={}
for k_,(a,b) in A.items():
    k=lr(a,yc);B[k_]=bits(b,k,y);sc=np.c_[b,np.ones(len(b))]@k;rr=r.random(len(sc))*1e-6;o=np.argsort(-(sc+rr));t=np.searchsorted(np.cumsum(y[o]),.5*y.sum());m=np.zeros(len(y),bool);m[o[:t+1]]=1;print('%-22s bits %.4f | half the dangers caught: %.0f%% of warnings false, %.2f%% of safe moves flagged; coefficients'%(k_,B[k_].mean(),100*(1-y[m].mean()),100*m[y==0].mean()),k.round(2))
print(len(y),'moves',int(y.sum()),'dangers')
for a,b in(('32 boards','200 boards'),('200 boards','200 weighed'),('200 weighed','200 weighed + network'),('32 boards','200 weighed + network')):print(b,'saves over',a,ci(B[a]-B[b],G))
