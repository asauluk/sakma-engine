import os;os.environ['FOG_SO']=os.environ.get('FOG_SO','/tmp/fog4.so');from fog import *
load_net(D+'/../../../../engine/nets/net2.npz',0);L.qdump.restype=C.c_long;KQ=L.kq()
if os.path.exists(D+'/queen.npy'): L.set_queen(f(np.load(D+'/queen.npy').astype(np.float32)))
def P(rc=0.,rb=0.,wq=0.,depth=3,samples=16): return np.concatenate([player('learned',samples=samples,dev=40,depth=depth,keep=8,danger=2.,dnet=-200),[rc,rb,wq]]).astype(np.float32)
def qdump(games,seed,rate=.5):
    cap=int(games*100*6*rate*1.2);R=np.zeros((cap,KQ+4),np.float32);n=L.qdump(f(P(depth=1)),games,C.c_long(seed),4,C.c_float(rate),f(R),C.c_long(cap));assert n<cap;return R[:n].copy()
