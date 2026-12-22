"""playw.py GAMES SEED arm:opponent ... three moves ahead, parts of 100 games"""
import sys,time;from w import *
A={'base':P(),'check':P(wall=1.),'more':P(18)};n,s=int(sys.argv[1]),int(sys.argv[2]);assert 300_000_000<=s<390_000_000;os.makedirs('res',exist_ok=True)
for m in sys.argv[3:]:
    a,b=m.split(':');t=time.time();O=[]
    for k in range(n//100):
        p=f'res/{a}_v_{b}_{s}_{k}.npy'
        if not os.path.exists(p): np.save(p,match(A[a],A[b],100,seed=s+50*k,rand_plies=2))
        O.append(np.load(p))
    o=np.concatenate(O);print('%-14s %.3f [%.3f %.3f]'%(m,*score(o)[:3]),'draws %.2f plies %.0f games %d %.0fs'%((o[:,0]==0).mean(),o[:,1].mean(),len(o),time.time()-t),flush=True)
