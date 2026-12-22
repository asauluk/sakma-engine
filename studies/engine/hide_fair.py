# E15 fair version on the main seeds, saved so that a timeout loses nothing
import time; from fog import *
load_net(NETS+'/net1.npz',0);P=lambda **a:player('learned',samples=12,depth=1,dev=40,**a);o=[]
for k in range(4):
    t=time.time();o.append(match(P(hide=.15,fair=1),P(),250,seed=185000000+125*k,rand_plies=2));print(len(o)*250,'%.3f [%.3f %.3f]'%score(np.concatenate(o))[:3],'%ds'%(time.time()-t),flush=True)
