# E15: hiding our own king
import sys,time; from fog import *
load_net(NETS+'/net1.npz',0);P=lambda **a:player('learned',samples=12,depth=1,dev=40,**a)
def go(n,a,N,seed):
    t=time.time();r=score(match(a,P(),N,seed=seed,rand_plies=2))[:3];print('%-16s %.3f [%.3f %.3f] %ds'%(n,*r,time.time()-t),flush=True)
if sys.argv[1]=='dev':
    for w in (.05,.15,.4): go(f'ceiling {w}',P(hide=w),240,184000000)
else:
    w=float(sys.argv[2]); go('ceiling',P(hide=w),1000,185000000); go('fair',P(hide=w,fair=1),1000,185000000)
L.set_diag(1)
for n,a in dict(none=P(),ceiling=P(hide=.15 if sys.argv[1]=='dev' else w),fair=P(hide=.15 if sys.argv[1]=='dev' else w,fair=1)).items(): match(a,P(),100,seed=186000000,rand_plies=2);print('mean odds on our king',n,'%.3f'%L.king_odds())
