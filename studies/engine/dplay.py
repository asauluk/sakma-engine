# E22b
import sys,time; from fog import *
load_net(NETS+'/net2.npz',0);P=lambda d=1,**a:player('learned',samples=12,dev=40,depth=d,keep=8,**a)
def go(n,a,b,N,seed):
    t=time.time();o=match(a,b,N,seed=seed,rand_plies=2);print('%-22s %.3f [%.3f %.3f]'%(n,*score(o)[:3]),'draws %.2f plies %.0f our king lost by ply 35: %.2f, theirs %.2f'%((o[:,0]==0).mean(),o[:,1].mean(),((o[:,0]<0)&(o[:,1]<=35)).mean(),((o[:,0]>0)&(o[:,1]<=35)).mean()),'%.0fs'%(time.time()-t),flush=True)
if __name__=='__main__':
    if sys.argv[1]=='dev':
        for w in(.3,1,2):go(f'weight {w}',P(danger=w),P(),400,215000000)
    else:
        w=float(sys.argv[2]);d=int(sys.argv[3]);N=int(sys.argv[4]);go(f'weight {w} depth {d}',P(d,danger=w),P(d),N,215100000+int(sys.argv[5]))
