"""E8c: does the squeeze (safe-move edge) predict the winner beyond handicaps and material?"""
import numpy as np,torch
d=np.load('/tmp/asym.npz');o,h=d['o'],d['h'];g=np.arange(len(o))//2;ok=(o[:,10]>=0)&(o[:,0]!=0);print('games',len(o),'usable',ok.sum());o,h,g=o[ok],h[ok],g[ok]
y=(o[:,0]>0).astype(float);P=np.stack([(h[:,0]==k)*1. for k in (1,2,4,5)],1);T=np.sqrt(h[:,1:2]);S=np.sqrt(h[:,2:3]);H=np.concatenate([P,T,S,P*T,P*S,o[:,13:14]],1);M=o[:,12:13]/300.;Q=(o[:,10:11]-o[:,11:12])/100.;A=o[:,10:11]/100.
def fit(X,y,l2=1.):
    X=torch.tensor(np.c_[X,np.ones(len(X))]);w=torch.zeros(X.shape[1],dtype=torch.double,requires_grad=True);t=torch.tensor(y);opt=torch.optim.LBFGS([w],max_iter=200,line_search_fn='strong_wolfe')
    def c(): opt.zero_grad();l=torch.nn.functional.binary_cross_entropy_with_logits(X@w,t,reduction='sum')+l2/2*(w[:-1]**2).sum();l.backward();return l
    opt.step(c);return w.detach().numpy()
def cv(X):
    L=np.zeros(len(y));f=np.random.default_rng(0).permutation(g.max()+1)[g]%5
    for k in range(5): w=fit(X[f!=k],y[f!=k]);z=np.c_[X[f==k],np.ones((f==k).sum())]@w;L[f==k]=np.logaddexp(0,-z*(2*y[f==k]-1))/np.log(2)
    return L
def boot(v): u,i=np.unique(g,return_inverse=True);s=np.bincount(i,v);c=np.bincount(i);j=np.random.default_rng(0).integers(0,len(u),(3000,len(u)));b=s[j].sum(1)/c[j].sum(1);return '%.4f [%.4f %.4f]'%(v.mean(),*np.quantile(b,[.025,.975]))
R={n:cv(X) for n,X in dict(handicap=H,plus_material=np.c_[H,M],plus_squeeze=np.c_[H,Q],both=np.c_[H,M,Q]).items()}
for n,v in R.items(): print(n,'%.4f bits a game'%v.mean())
print('squeeze adds beyond handicap+material',boot(R['plus_material']-R['both']));print('material adds beyond handicap+squeeze',boot(R['plus_squeeze']-R['both']))
w0,w1=fit(H,y),fit(np.c_[H,Q],y);print('tempo weight %.2f -> %.2f, sight weight %.2f -> %.2f once the squeeze is known'%(w0[4],w1[4],w0[5],w1[5]))
print('win rate by safe-move edge at plies 16-23:');q=Q[:,0]*10
for a,b in ((-99,-10),(-10,-5),(-5,0),(0,5),(5,10),(10,99)): m=(q>=a)&(q<b);print('  %4d to %4d: %.2f (%d games)'%(a,b,y[m].mean(),m.sum()))
even=np.abs(o[:,12])<100;print('same, material level only:');
for a,b in ((-99,-5),(-5,0),(0,5),(5,99)): m=even&(q>=a)&(q<b);print('  %4d to %4d: %.2f (%d games)'%(a,b,y[m].mean(),m.sum()))
