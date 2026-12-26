# E18a and b
import sys,time; from fog import *
load_net(NETS+'/net1.npz',0);load_net(NETS+'/net2.npz',1);P=lambda net=1,d=1,**a:player('learned',net=net,samples=12,dev=40,depth=d,keep=8,**a);r=np.random.default_rng(0)
def go(n,a,b,N,seed):
    t=time.time();o=match(a,b,N,seed=seed,rand_plies=2);p=((o[:,0]+1)/2).reshape(-1,2).mean(1);b=p[r.integers(0,len(p),(20000,len(p)))].mean(1)
    print('%-16s %.3f 95%% [%.3f %.3f] 98.3%% [%.3f %.3f] %ds'%(n,p.mean(),*np.quantile(b,[.025,.975,.00833,.99167]),time.time()-t),flush=True)
if 'a' in sys.argv[1]: go('net2 v net1 d3',P(1,3),P(0,3),600,192000000)
if 'b' in sys.argv[1]:
    go('find',P(find=40),P(),1000,193000000);go('switching',P(switch=1,cb=60,cl=60,ln=20,find=40,close=40),P(),1000,193001000);go('guessed danger',P(hide=.15,fair=3),P(),1000,193002000)
