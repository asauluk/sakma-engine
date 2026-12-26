"""E6: fog first, then normal chess?  e6.py gen | e6.py run"""
import sys,time,ctypes as C,numpy as np,subprocess,torch,torch.nn as nn
subprocess.check_call('g++ -O3 -march=native -ffast-math -std=c++17 -shared -fPIC -pthread e6.cpp -o /tmp/e6.so',shell=True)
from fog import player; L=C.CDLL('/tmp/e6.so');L.vgen.restype=C.c_long;p=lambda a:a.ctypes.data_as(C.c_void_p)
if sys.argv[1]=='gen':
    cap=1400000;X=np.zeros((cap,64),np.int8);V=np.zeros((cap,64),np.uint8);Z=np.zeros(cap,np.int8);t=time.time()
    n=L.vgen(p(player('cheat',depth=1,temp=.03,open_temp=.06)),int(sys.argv[2]),C.c_long(31000000),p(X),p(V),p(Z),C.c_long(cap));print(n,time.time()-t,'results',np.bincount(Z[:n]+1)/n);np.savez('/tmp/e6.npz',X=X[:n],V=V[:n],Z=Z[:n]);sys.exit()
d=np.load('/tmp/e6.npz');X,V,Z=d['X'],d['V'].astype(bool),d['Z'];N=len(X);rs=np.random.default_rng(0)
enemy=X<0;hid=enemy&~V;print('rows',N,'share of enemy pieces hidden in fog',hid.sum()/enemy.sum())
def rand_hide(I): # hide the same number of enemy pieces and empty squares, chosen at random
    x,v=X[I],V[I];o=np.ones_like(v);r=rs.random(x.shape)
    for cls in (x<0,x==0):
        k=(cls&~v).sum(1);q=np.where(cls,r,2).argsort(1).argsort(1);o&=~(cls&(q<k[:,None]))
    return o
def feats(I,mode): # feature ids, 832 = padding
    x=X[I].astype(int);v=np.ones_like(V[I]) if mode=='N' else V[I] if mode=='F' else rand_hide(I);sq=np.arange(64)
    piece=np.where(x>0,(x-1)*64+sq,np.where((x<0)&v,(5-x.astype(int))*64+sq,832));return torch.from_numpy(np.concatenate([piece,np.where(v,832,768+sq)],1).astype(np.int64))
class Val(nn.Module):
    def __init__(s): super().__init__();s.e=nn.EmbeddingBag(833,256,mode='sum',padding_idx=832);nn.init.normal_(s.e.weight,0,.06);s.e.weight.data[832]=0;s.b=nn.Parameter(torch.zeros(256));s.h=nn.Linear(256,32);s.o=nn.Linear(32,1)
    def forward(s,i): return s.o(torch.relu(s.h(torch.relu(s.e(i)+s.b))))[:,0]
    def flat(s): return np.concatenate([a.detach().numpy().ravel() for a in (s.e.weight[:832],s.b,s.h.weight,s.h.bias,s.o.weight,s.o.bias)]).astype(np.float32)
def train(arm,budget,seed):
    torch.manual_seed(seed);net=Val();opt=torch.optim.Adam(net.parameters(),lr=1e-3);B=256;T=budget//B;I=np.random.default_rng(seed).permutation(N)[:T*B]
    for k in range(T):
        for g in opt.param_groups:g['lr']=1.5e-3*min(1,(k+1)/20)*(1-k/T)+1e-5
        J=I[k*B:k*B+B];m=arm if arm!='N' and k<T//2 else 'N';l=nn.functional.binary_cross_entropy_with_logits(net(feats(J,m)),torch.from_numpy((Z[J]+1)/2).float());opt.zero_grad();l.backward();opt.step()
    return net.flat()
def play(a,b,n,seed): o=np.zeros(n,np.int32);L.vmatch(p(a),p(b),n,C.c_long(seed),4,p(o));return ((o+1)/2).reshape(-1,2).mean(1)
def ci(M): # resample seeds, then game pairs inside each seed
    r=np.random.default_rng(0);M=np.array(M);b=[np.mean([M[s][r.integers(0,M.shape[1],M.shape[1])].mean() for s in r.integers(0,len(M),len(M))]) for _ in range(1000)];return '%.3f [%.3f %.3f] by seed %s'%(M.mean(),*np.quantile(b,[.025,.975]),np.round(M.mean(1),2))
if __name__=='__main__':
    torch.set_num_threads(4);keep={}
    for bud in (20000,80000,320000,1280000):
        t=time.time();fn=[];rn=[];fr=[]
        for s in range(int(sys.argv[2])):
            W={a:train(a,bud,s) for a in 'NFR'};keep[bud,s]=W['N'];q=40000000+s*10000;fn.append(play(W['F'],W['N'],1000,q));rn.append(play(W['R'],W['N'],1000,q));fr.append(play(W['F'],W['R'],1000,q))
        print(bud,'%.0fs'%(time.time()-t));print('  fog-first v normal ',ci(fn));print('  random-hide-first v normal',ci(rn));print('  fog-first v random-hide-first',ci(fr),flush=True)
        if bud>20000: print('  more data helps: normal at this budget v 4x less',ci([play(keep[bud,s],keep[bud//4,s],1000,50000000) for s in range(int(sys.argv[2]))]),flush=True)
