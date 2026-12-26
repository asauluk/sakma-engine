# E26: judge_ab.py dev | one | three
import sys,time; from fog import *
load_net(NETS+'/net2.npz',0);load_judge(NETS+'/judge.npz');P=lambda d=1,**a:player('learned',samples=12,dev=40,depth=d,keep=8,danger=2.,**a);r=np.random.default_rng(0)
def rep(n,o,t):
    p=((o[:,0]+1)/2).reshape(-1,2).mean(1);b=p[r.integers(0,len(p),(20000,len(p)))].mean(1);print('%-14s %d games %.3f 95%% [%.3f %.3f] 97.5%% [%.3f %.3f] draws %.2f plies %.0f %ds'%(n,len(o),p.mean(),*np.quantile(b,[.025,.975,.0125,.9875]),(o[:,0]==0).mean(),o[:,1].mean(),time.time()-t),flush=True)
t=time.time();m=sys.argv[1]
if m=='dev':
    for w in(.5,1.):rep(f'weight {w}',match(P(judge=w),P(),400,seed=222000000,rand_plies=2),t)
else:
    w=float(sys.argv[2])
    if m=='one':rep('one ahead',match(P(judge=w),P(),1000,seed=222100000,rand_plies=2),t)
    else:
        O=[]
        for k in range(6):O.append(match(P(3,judge=w),P(3),100,seed=222200000+50*k,rand_plies=2));rep('three ahead',np.concatenate(O),t)
