from fog import *; import time
for d in (1,2):
    t=time.time();o=match(player('uniform',samples=6,depth=d),player('uniform',samples=6,depth=d),120,seed=9);print(d,time.time()-t,o[:,1].mean(),flush=True)
o=match(player('uniform',samples=12,depth=2),player('uniform',samples=12,depth=1),120,seed=9);print('d2 v d1',score(o))
