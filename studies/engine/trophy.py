# E20 trophy chess
import time; from fog import *
P=player('cheat',depth=2);L.set_trophy.argtypes=[C.c_int,C.POINTER(C.c_long)];r=np.random.default_rng(0);Z={}
for z in(0,1):
    t=time.time();S=np.zeros((1500,16),np.int64);L.set_trophy(z,S.ctypes.data_as(C.POINTER(C.c_long)));L.set_diag(3);o=match(P,P,1500,seed=199000000,rand_plies=4);Z[z]=S;print('trophy' if z else 'normal','plies %.0f'%o[:,1].mean(),'draws %.2f'%(o[:,0]==0).mean(),'drops a game %.1f'%S[:,12].mean(),'%.0fs'%(time.time()-t),flush=True)
ix=r.integers(0,1500,(4000,1500))
def rate(S,a,b,k=slice(None)): return S[k,b].sum(-1)/S[k,a].sum(-1)
for n,a in(('rook guarded',0),('bishop guarded',2),('knight guarded',4),('rook trade taken',6),('bishop trade taken',8),('knight trade taken',10)):
    d=[rate(Z[1],a,a+1,ix)-rate(Z[0],a,a+1,ix)];print('%-20s normal %.3f trophy %.3f diff %+.3f [%+.3f %+.3f] chances %d %d'%(n,rate(Z[0],a,a+1),rate(Z[1],a,a+1),rate(Z[1],a,a+1)-rate(Z[0],a,a+1),*np.quantile(d,[.025,.975]),Z[0][:,a].sum(),Z[1][:,a].sum()),flush=True)
L.set_diag(0);L.set_handicap(4,C.c_float(0),C.c_float(0));L.set_handicap_b(2)
for z in(0,1):L.set_trophy(z,None);print('no rook v no knight','trophy' if z else 'normal','%.3f [%.3f %.3f]'%score(match(P,P,1000,seed=199001000,rand_plies=4))[:3],flush=True)
