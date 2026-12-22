"""E22a: danger network v share of guessed boards, on held-out games. deval.py net [calibration file] """
import sys; from dtrain import *
r=np.random.default_rng(0)
def pred(w,X,M):
    net=Net();net.load_flat(np.load(w)['w']);net.eval();o=[]
    with torch.no_grad():
        for k in range(0,len(X),1000):
            q=net(torch.from_numpy(X[k:k+1000]).float().div_(255).view(-1,31,8,8)).flatten(2);j=torch.from_numpy(M[k:k+1000,0].astype(np.int64));i=torch.arange(len(j));q=q[i,:,j];o.append((q[:,1]-torch.logsumexp(q[:,[0,2,3,4,5,6]],1)).numpy())
    return np.concatenate(o)
def lr(F,y,it=200):
    F=np.c_[F,np.ones(len(F))];w=np.zeros(F.shape[1])
    for _ in range(it):
        p=1/(1+np.exp(-F@w));g=F.T@(p-y);H=(F*(p*(1-p))[:,None]).T@F+1e-6*np.eye(len(w));d=np.linalg.solve(H,g);w-=d
        if abs(d).max()<1e-8:break
    return w
bits=lambda F,w,y:-np.where(y,np.log2(1/(1+np.exp(-np.c_[F,np.ones(len(F))]@w))+1e-12),np.log2(1/(1+np.exp(np.c_[F,np.ones(len(F))]@w))+1e-12))
def ci(v,g):
    u,i=np.unique(g,return_inverse=True);s=np.bincount(i,v);c=np.bincount(i);j=r.integers(0,len(u),(3000,len(u)));b=s[j].sum(1)/c[j].sum(1);return '%.4f [%.4f %.4f]'%(v.mean(),*np.quantile(b,[.025,.975]))
if __name__=='__main__':
    w=sys.argv[1];Xc,Yc,Mc=load([sys.argv[2]]);X,Y,M=load(['/tmp/dd_te.npz']);yc=Yc[np.arange(len(Yc)),Mc[:,0]];y=Y[np.arange(len(Y)),M[:,0]];sh=lambda M:np.c_[np.log((M[:,1]+.3)/(32.6-M[:,1])),M[:,1]==0]
    lc,l=pred(w,Xc,Mc),pred(w,X,M);G=M[:,3].astype(int)+128*M[:,4]
    A={'share of guessed boards':(sh(Mc),sh(M)),'danger network':(lc[:,None],l[:,None]),'both':(np.c_[lc,sh(Mc)],np.c_[l,sh(M)])};B={}
    for n,(a,b) in A.items():
        k=lr(a,yc);B[n]=bits(b,k,y);s=np.c_[b,np.ones(len(b))]@k;o=np.argsort(-s,kind='stable');yo=y[o];c=np.cumsum(yo);t=np.searchsorted(c,.5*y.sum());m=s>=s[o][t]
        print('%-24s bits %.4f | catching %.0f%% of dangers: %.0f%% of warnings false, %.2f%% of safe moves flagged'%(n,B[n].mean(),100*(m&(y==1)).sum()/y.sum(),100*(1-y[m].mean()),100*m[y==0].mean()))
    pz=y.mean();print('always the base rate: %.4f bits;'%(-(pz*np.log2(pz)+(1-pz)*np.log2(1-pz))),len(y),'moves,',int(y.sum()),'dangerous')
    print('network saves over share',ci(B['share of guessed boards']-B['danger network'],G));print('both over share',ci(B['share of guessed boards']-B['both'],G))
    b=M[:,5]==0;print("engine's own best move only: network saves",ci((B['share of guessed boards']-B['danger network'])[b],G[b]));q=1/(1+np.exp(-l))
    print('raw network odds against truth:',[(a,round(float(q[(q>=a)&(q<z)].mean()),3),round(float(y[(q>=a)&(q<z)].mean()),3),int(((q>=a)&(q<z)).sum())) for a,z in((0,.01),(.01,.05),(.05,.2),(.2,.5),(.5,1.01))])
