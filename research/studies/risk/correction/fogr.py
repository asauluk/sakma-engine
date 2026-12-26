"""Python side of the risk study: builds fogr.cpp, players with risk settings, matches, study recorder."""
import ctypes as C,numpy as np,os,subprocess
D=os.path.dirname(os.path.abspath(__file__));SO=os.environ.get('FOGR_SO','/tmp/fogr2.so')
if not os.path.exists(SO) or os.path.getmtime(SO)<os.path.getmtime(D+'/fogr.cpp'): subprocess.check_call(['g++','-O3','-march=native','-ffast-math','-std=c++17','-shared','-fPIC','-pthread',D+'/fogr.cpp','-o',SO])
L=C.CDLL(SO);NF=L.nf();F=C.POINTER(C.c_float);I=C.POINTER(C.c_int);L.match.restype=L.study.restype=L.dump.restype=C.c_long
f=lambda a:a.ctypes.data_as(F);i=lambda a:a.ctypes.data_as(I)
LEV=['behind','level','ahead','early','middle','late','few hidden','some hidden','many hidden','king safe','king exposed','queen gone','queen on'];FAM0=[0,3,6,9,11,13];FAMS=['standing','stage','hidden','king','queen']
def player(r=0.,samples=32,scale=600.,sw=0.,gate=0,th=0.,fam=-1,lev=(),dev=40.,net=0,kind=4,depth=1,corr=0):
    a=np.zeros(40,np.float32);a[:20]=[kind,net,samples,depth,1,4,4,6,.004,.03,0,0,0,dev,0,0,0,0,0,0];a[20:26]=[r,scale,sw,gate,th,fam];a[39]=corr
    for k,v in dict(lev).items(): a[26+LEV.index(k)]=v
    return a
def match(a,b,games,seed,threads=4):
    assert 300_000_000<=seed<400_000_000;o=np.zeros((games,45),np.int32);L.match(f(a),f(b),games,C.c_long(seed),threads,i(o),None,None,C.c_long(0),C.c_float(0),0,0);return o
def score(o,seed=0):
    p=((o[:,0]+1)/2).reshape(-1,2).mean(1);r=np.random.default_rng(seed);b=np.array([p[r.integers(0,len(p),len(p))].mean() for _ in range(4000)]);return p.mean(),np.quantile(b,.025),np.quantile(b,.975)
def load_net(path,slot=0):
    z=np.load(path);w=z['w'].astype(np.float32);L.set_net(slot,int(z['ch']),int(z['layers']),f(w),len(w))
def study(p,games,seed,ref=128,threads=4):
    cap=games*160;R=np.zeros((cap,48),np.float32);P=np.zeros((cap,448),np.uint16);T=np.zeros((cap,64),np.int8)
    n=L.study(f(p),games,C.c_long(seed),threads,ref,f(R),P.ctypes.data_as(C.POINTER(C.c_uint16)),T.ctypes.data_as(C.POINTER(C.c_int8)),C.c_long(cap));assert n<cap
    o=np.lexsort((R[:n,1],R[:n,0]));return R[:n][o],P[:n][o].reshape(-1,7,64),T[:n][o]
NETS=os.environ.get('NETS',D+'/../../../../engine/nets'); load_net(NETS+'/net1.npz')
load_net(NETS+'/net2.npz',1)
KC=24
if os.path.exists(D+'/corr.npz'):
    for k,w in enumerate(np.load(D+'/corr.npz')['w'].astype(np.float32)): L.set_corr(k,f(w))
def dump(p,games,seed,rate,threads=4):
    cap=int(games*150*40*rate);R=np.zeros((cap,KC+4),np.float32);n=L.dump(f(p),games,C.c_long(seed),threads,C.c_float(rate),f(R),C.c_long(cap));assert n<cap;return R[:n].copy()
