# E23
import sys,time; from fog import *
load_net(NETS+'/net2.npz',0);P=lambda d=1,**a:player('learned',samples=12,dev=40,depth=d,keep=8,danger=2.,**a);r=np.random.default_rng(0)
def rep(n,o,t):
    p=((o[:,0]+1)/2).reshape(-1,2).mean(1);b=p[r.integers(0,len(p),(20000,len(p)))].mean(1);print('%-16s %d games %.3f 95%% [%.3f %.3f] 97.5%% [%.3f %.3f] %ds'%(n,len(o),p.mean(),*np.quantile(b,[.025,.975,.0125,.9875]),time.time()-t),flush=True)
if __name__=='__main__':
    t=time.time()
    if sys.argv[1]=='dev':
        for w in(.05,.15,.3):rep(f'weight {w}',match(P(balance=w),P(),400,seed=216000000,rand_plies=2),t)
    else:
        w=float(sys.argv[2]);rep('one move ahead',match(P(balance=w),P(),1000,seed=216100000,rand_plies=2),t);O=[]
        for k in range(6):O.append(match(P(3,balance=w),P(3),100,seed=216101000+50*k,rand_plies=2));rep('three ahead',np.concatenate(O),t)
        print('done')
