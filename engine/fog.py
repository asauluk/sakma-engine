"""Python side of the fog of war engine: loads fog.cpp, runs matches, loads networks."""
import ctypes as C, numpy as np, os, subprocess, tempfile
D=os.path.dirname(os.path.abspath(__file__)); NETS=D+'/nets'; SO=os.environ.get('FOG_SO',os.path.join(tempfile.gettempdir(),'libfog.so'))
if not os.path.exists(SO) or os.path.getmtime(SO)<os.path.getmtime(D+'/fog.cpp'):
    subprocess.check_call(['g++','-O3','-march=native','-ffast-math','-std=c++17','-shared','-fPIC','-pthread',D+'/fog.cpp','-o',SO])
L=C.CDLL(SO); NF=L.nf(); F=C.POINTER(C.c_float); I=C.POINTER(C.c_int); U=C.POINTER(C.c_uint8); L.match.restype=C.c_long; L.king_odds.restype=C.c_double
f=lambda a:a.ctypes.data_as(F); i=lambda a:a.ctypes.data_as(I); u=lambda a:None if a is None else a.ctypes.data_as(U)
KIND=dict(random=0,greedy=1,sight=2,uniform=3,learned=4,cheat=5)
# eval weights: material, own mobility, enemy mobility, king pressure
NORMAL=(1.,4.,4.,6.); SACRIFICE=(.7,4.,12.,24.)  # first attempt at the style, sacrifice first
def player(kind,net=0,samples=12,depth=2,style=NORMAL,temp=.004,open_temp=.03,habit=0.,squeeze=0.,expose=0.,dev=0.,close=0.,false=0.,cb=0.,cl=0.,ln=0.,find=0.,loose=0.,switch=0.,hide=0.,fair=0.,leaf=0.,keep=0.,drook=0.,danger=0.,dnet=-200,balance=0.,judge=0.,jslot=0.): return np.array([KIND[kind],net,samples,depth,*style,temp,open_temp,habit,squeeze,expose,dev,close,false,cb,cl,ln,find,loose,switch,hide,fair,leaf,keep,drook,danger,dnet,balance,judge,jslot],np.float32)
def match(a,b,games,seed=1,threads=4,rec=0,cap=0,who=3,rand_plies=0):
    out=np.zeros((games,30),np.int32); X=np.zeros((cap,NF,64),np.uint8) if cap else None; Y=np.zeros((cap,64),np.uint8) if cap else None
    n=L.match(f(a),f(b),games,C.c_long(seed),threads,i(out),u(X),u(Y),C.c_long(cap),C.c_float(rec),who,rand_plies)
    return (out,X[:n],Y[:n]) if cap else out
def score(out,rng=np.random.default_rng(0)):
    """Score for A (win 1, draw .5) with a 95% interval, resampling colour-swapped pairs."""
    s=(out[:,0]+1)/2; p=s[:len(s)//2*2].reshape(-1,2).mean(1); b=p[rng.integers(0,len(p),(2000,len(p)))].mean(1)
    return s.mean(),np.quantile(b,.025),np.quantile(b,.975),(out[:,0]>0).mean(),(out[:,0]==0).mean()
def load_net(path,slot):
    z=np.load(path); w=z['w'].astype(np.float32); L.set_net(slot,int(z['ch']),int(z['layers']),f(w),len(w))
def load_judge(path,slot=0):
    z=np.load(path); L.set_judge(slot,*[f(np.ascontiguousarray(z[k],np.float32)) for k in('e','b','o')],C.c_float(float(z['c'])))

def handicap(piece=0,tempo=0.,sight=0.): L.set_handicap(piece,C.c_float(tempo),C.c_float(sight))
