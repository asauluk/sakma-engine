import time; from sq import *
for n,s,ks in(('test',197000000,range(2)),('train',196000000,range(6))):
    for k in ks:
        t=time.time();o,R=m(0,0,500,s+250*k,cap=20000,pa=.35,pb=.35);R[:,0]+=500*k;np.savez(f'/tmp/sq_{n}{k}.npz',R=R,o=o);print(n,k,len(R),'rows',np.bincount(o[:,2:4].ravel(),minlength=4),'%.0fs'%(time.time()-t),flush=True)
for n,K in(('test',2),('train',6)):
    z=[np.load(f'/tmp/sq_{n}{k}.npz') for k in range(K)];np.savez(f'/tmp/sq_{n}.npz',R=np.concatenate([q['R'] for q in z]),o=np.concatenate([q['o'] for q in z]))
print('done')
