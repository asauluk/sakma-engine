# E16: depth and squeeze; depth.py dev | depth.py main leaf | saves raw results so parts can be combined
import sys,time,os; from fog import *
load_net(NETS+'/net1.npz',0);P=lambda d,**a:player('learned',samples=12,dev=40,depth=d,keep=8,**a)
def go(n,a,b,N,seed):
    fn=f'/tmp/d_{n}_{seed}.npy'; t=time.time()
    if not os.path.exists(fn): np.save(fn,match(a,b,N,seed=seed,rand_plies=2))
    print('%-18s %.3f [%.3f %.3f] %ds'%(n,*score(np.load(fn))[:3],time.time()-t),flush=True)
if sys.argv[1]=='dev':
    for w in (10,20,40): go(f'leaf{w}',P(2,leaf=w),P(2),240,189000000)
elif sys.argv[1]=='main':
    w=float(sys.argv[2])
    for d in (1,2,3):
        for part in range(2):
            s=190000000+150*part
            if d>1: go(f'plain{d}v1',P(d),P(1),300,s)
            go(f'squeeze{d}',P(d,leaf=w),P(d),300,s)
