"""R15a"""
from w import *
names=['base 16','check','18 boards','32 boards','64 boards'];ps=np.stack([P(),P(wall=1.),P(18),P(32),P(64)]);cap=20000;R=np.zeros((cap,6),np.float32)
G=int(os.environ.get('G',200));n=L.regret(f(ps),5,f(P(256)),33,G,C.c_long(385000000),4,C.c_float(.06),f(R),C.c_long(cap));R=R[:n];np.save('off.npy',R);g=R[:,0].astype(int);u,ix=np.unique(g,return_inverse=True);c=np.bincount(ix);K=np.random.default_rng(0).integers(0,len(u),(3000,len(u)))
ci=lambda v:'%.5f [%.5f %.5f]'%(v.mean(),*np.quantile(np.bincount(ix,v)[K].sum(1)/c[K].sum(1),[.025,.975]))
print(n,'turns');[print('%-10s value lost per move %s | against base %s'%(m,ci(R[:,1+j].astype(float)),ci((R[:,1+j]-R[:,1]).astype(float)))) for j,m in enumerate(names)]
