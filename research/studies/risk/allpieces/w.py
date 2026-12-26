import os;os.environ['FOG_SO']=os.environ.get('FOG_SO','/tmp/fog5.so');from fog import *
load_net(D+'/../../../../engine/nets/net2.npz',0);L.regret.restype=C.c_long
def P(samples=16,wall=0.): return np.concatenate([player('learned',samples=samples,dev=40,depth=3,keep=8,danger=2.,dnet=-200),[0,0,0,wall]]).astype(np.float32)
