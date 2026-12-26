"""records q_train.npy (2,000 games) and q_test.npy (1,000 games)"""
from q import *
def rec(out,games,seed):
    A=[]
    for k in range(games//500):
        R=qdump(500,seed+k*1000).astype(np.float64);R[:,0]+=k*500;R[:,1]+=k*1e6;A.append(R)
    np.save(out,np.concatenate(A));print(out,flush=True)
rec('q_train.npy',2000,305000000);rec('q_test.npy',1000,306000000)
