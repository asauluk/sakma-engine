from fogr import *;import time,fog as F0
F0.load_net(D+'/../../../engine/nets/net1.npz',0)
# neutral must equal the unpatched engine, move for move
a=F0.player('learned',samples=32,depth=1,dev=40);o0=F0.match(a,a,40,seed=310000000);o1=match(player(),player(),40,310000000);print('same games as unpatched:',(o0[:,:28]==o1[:,:28]).all())
t=time.time();o=match(player(fam=0),player(),40,310100000);print(time.time()-t,o[:6,30:44])
t=time.time();R,P,T=study(player(),20,310200000);print(time.time()-t,R.shape);np.set_printoptions(suppress=True,precision=3,linewidth=170);print(R[60:63]);print(R[:, [5,10,11,13,14,16,17,21]].mean(0))
