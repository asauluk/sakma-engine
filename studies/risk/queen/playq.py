"""playq.py GAMES SEED arm...: queen estimate on top of today's engine, three moves ahead, parts of 100 games"""
import sys,time;from q import *
ARMS={'learned1':('queen.npy',1.),'learned2':('queen.npy',2.),'share1':('share.npy',1.)};n,s=int(sys.argv[1]),int(sys.argv[2]);assert 300_000_000<=s<390_000_000;os.makedirs('res',exist_ok=True)
for a in sys.argv[3:]:
    file,w=ARMS[a];L.set_queen(f(np.load(file).astype(np.float32)));t=time.time();O=[]
    for k in range(n//100):
        p=f'res/{a}_{s}_{k}.npy'
        if not os.path.exists(p): np.save(p,match(P(wq=w),P(),100,seed=s+50*k,rand_plies=2))
        O.append(np.load(p))
    o=np.concatenate(O);print('%-9s %.3f [%.3f %.3f]'%(a,*score(o)[:3]),'draws %.2f plies %.0f games %d %.0fs'%((o[:,0]==0).mean(),o[:,1].mean(),len(o),time.time()-t),flush=True)
