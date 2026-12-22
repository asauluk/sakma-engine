from q import *;import time
o=match(P(),P(),16,seed=375000000,rand_plies=2);print('risk and queen estimate off, same games:',(o==np.load('/tmp/s2.npy')).all());t=time.time();R=qdump(20,307000000);print(time.time()-t,R.shape,'danger',R[:,3].mean(),'visible',R[:,22].mean());h=R[:,22]==0;print('hidden only',R[h,3].mean(),'share',R[h,21].mean(),'old',R[h,23].mean())
