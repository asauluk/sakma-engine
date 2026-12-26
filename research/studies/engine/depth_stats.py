# E16 results over both halves, and whether depth helps the squeeze more than the plain engine (same seeds, by pair)
from fog import *
G=lambda n:np.concatenate([np.load(f'/tmp/d_{n}_{190000000+150*p}.npy') for p in(0,1)]);pr=lambda o:((o[:,0]+1)/2).reshape(-1,2).mean(1);r=np.random.default_rng(0)
ci=lambda d:'%+.3f [%+.3f %+.3f]'%(d.mean(),*np.quantile(d[r.integers(0,len(d),(9999,len(d)))].mean(1),[.025,.975]))
for n in('plain2v1','plain3v1','squeeze1','squeeze2','squeeze3'):print(n,'%.3f [%.3f %.3f]'%score(G(n))[:3])
print('squeeze gain, depth 3 minus depth 1',ci(pr(G('squeeze3'))-pr(G('squeeze1'))));print('squeeze gain, depth 2 minus depth 1',ci(pr(G('squeeze2'))-pr(G('squeeze1'))));print('plain 3 v 1 minus plain 2 v 1',ci(pr(G('plain3v1'))-pr(G('plain2v1'))))
