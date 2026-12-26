from fog import *; import time
F=lambda d:player('cheat',depth=d)
for a,b,n in ((1,1,200),(2,1,200),(3,2,100),(4,3,24)):
    t=time.time();o=match(F(a),F(b),n,seed=5,rand_plies=4);print(a,b,'%.3f [%.3f %.3f]'%score(o)[:3],o[:,1].mean(),time.time()-t,flush=True)
load_net(NETS+'/net1.npz',0);B=player('learned',samples=10,depth=1)
for h in ((0,0,0),(2,0,0),(2,.1,0),(2,0,.5),(0,0,1)): handicap(*h);t=time.time();print(h,'%.3f [%.3f %.3f]'%score(match(B,B,200,seed=7,rand_plies=2))[:3],time.time()-t,flush=True)
