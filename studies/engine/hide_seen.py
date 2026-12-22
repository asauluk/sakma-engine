# E15 follow-up: how much of the ceiling is hiding, and how much is only knowing whether our king is attacked?
from fog import *
load_net(NETS+'/net1.npz',0);P=lambda **a:player('learned',samples=12,depth=1,dev=40,**a)
for n,k in (('real sight only',2),('guessed sight only',3)): print(n,'%.3f [%.3f %.3f]'%score(match(P(hide=.15,fair=k),P(),1000,seed=185000000,rand_plies=2))[:3],flush=True)
