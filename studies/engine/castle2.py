from fog import *
load_net(NETS+'/net1.npz',0);B=lambda **a:player('learned',samples=12,depth=1,**a)
o=match(B(dev=40),B(),700,seed=150000000,threads=2,rand_plies=2);print('confirm, new seeds: opening reward 40 score %.3f [%.3f %.3f]'%score(o)[:3],'castles by move 12 %.2f'%((o[:,14]>=0)&(o[:,14]<24)).mean(),flush=True)
