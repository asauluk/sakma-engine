from fog import *; import time
for a,b,n in [('random','random',400),('greedy','random',400),('sight','greedy',200),('uniform','sight',60),('uniform','greedy',60),('cheat','uniform',60)]:
    t=time.time();o=match(player(a),player(b),n);print(a,b,'%.3f [%.3f %.3f] W%.2f D%.2f'%score(o),'plies %.0f'%o[:,1].mean(),'%.1fs'%(time.time()-t),flush=True)
