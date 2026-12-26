import os,sys;os.environ['FOG_SO']='/tmp/fog_repeat.so';sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from fog import *
L.look.restype=C.c_long;P0=os.path.dirname(os.path.abspath(__file__))+'/../../../../engine/nets/';load_net(P0+'net1.npz',0);load_net(P0+'net2.npz',1)
def E(net=1,dev=40.,habit=0.): return player("learned",net=net,samples=16,depth=1,dev=dev,habit=habit)
def look(net,op,delta,games,seed,rest=4,minp=.3,threads=4):
    cap=games*150;R=np.zeros((cap,9),np.float32);o=np.zeros((games,2),np.int32)
    n=L.look(f(E(net)),f(op),C.c_double(delta),rest,C.c_double(minp),games,C.c_long(seed),threads,f(R),C.c_long(cap),i(o));assert n<cap;R=R[:n];return R[np.lexsort((R[:,1],R[:,0]))],o
