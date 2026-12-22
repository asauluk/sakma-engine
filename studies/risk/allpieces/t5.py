from w import *;import time
o=match(P(),P(),16,seed=375000000,rand_plies=2);print('check off, same games:',(o==np.load('/tmp/s2.npy')).all())
for _ in range(2):
    for n,p in [('base',P()),('check',P(wall=1.)),('24',P(24)),('32',P(32))]:
        t=time.perf_counter();o=match(p,p,8,seed=389100000,threads=1,rand_plies=2);print(n,'ms/move %.2f'%(1000*(time.perf_counter()-t)/o[:,1].sum()),flush=True)
