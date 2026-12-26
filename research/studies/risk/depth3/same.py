import sys;sys.path.insert(0,sys.argv[1]);from fog import *;import time
load_net(D+'/../../../../engine/nets/net2.npz',0);a=player('learned',samples=16,dev=40,depth=3,keep=8,danger=2.,dnet=-200);a=np.concatenate([a,np.zeros(2,np.float32)]);t=time.time();o=match(a,a,16,seed=375000000,rand_plies=2);np.save(sys.argv[2],o);print(time.time()-t)
