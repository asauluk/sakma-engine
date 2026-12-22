# E22b at three moves ahead, in saved parts
import sys,time; from dplay import *
for k in range(6):
    t=time.time();np.save(f'/tmp/e22_{k}.npy',match(P(3,danger=2.),P(3),100,seed=215101000+50*k,rand_plies=2));o=np.concatenate([np.load(f'/tmp/e22_{j}.npy') for j in range(k+1)]);print(len(o),'%.3f [%.3f %.3f]'%score(o)[:3],'draws %.2f plies %.0f our king lost by ply 35: %.2f, theirs %.2f'%((o[:,0]==0).mean(),o[:,1].mean(),((o[:,0]<0)&(o[:,1]<=35)).mean(),((o[:,0]>0)&(o[:,1]<=35)).mean()),'%.0fs'%(time.time()-t),flush=True)
print('done')
