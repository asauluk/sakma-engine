# E19a: position alone v position plus treatment, who is the secret queen?
import numpy as np,torch
def load(n):
    R=np.load(f'/tmp/sq_{n}.npz')['R'];X=R[:,3:].reshape(len(R),8,9).astype(float);return R[:,0],R[:,1],R[:,2],X
def feats(X,treat):
    a=X[...,0];oh=lambda v,k:np.stack([(np.clip(v,0,k-1)==j) for j in range(k)],-1).astype(float)
    F=[oh(X[...,1],8),oh(X[...,2],6),oh(X[...,3],5),oh(X[...,4],4),X[...,5:6]/10,(X[...,5:6]/10)**2,X[...,6:7]/10,oh(X[...,3],3)[...,:1]*(X[...,4:5]>0)]
    if treat:
        T=X[...,7:9]/100;mx=np.where(a[...,None]>0,T,-1e9).max(1,keepdims=True);F.append(np.where(a[...,None]>0,T-mx,0).clip(-60,0)/np.array([4,1]))
    return torch.tensor(np.concatenate(F,-1)),torch.tensor(a>0)
def fit(F,A,y,l2=1e-3):
    w=torch.zeros(F.shape[-1],dtype=torch.double,requires_grad=True);op=torch.optim.LBFGS([w],max_iter=200,line_search_fn='strong_wolfe')
    def c():
        op.zero_grad();l=bits(F,A,y,w).mean()+l2*(w**2).sum();l.backward();return l
    op.step(c);return w.detach()
def bits(F,A,y,w): return -torch.log_softmax((F@w).masked_fill(~A,-1e9),1)[torch.arange(len(y)),y]/np.log(2)
g,p,y,X=load('train');gt,pt,yt,Xt=load('test');y=torch.tensor(y).long();yt=torch.tensor(yt).long();r=np.random.default_rng(0)
B={'equal odds':torch.log2(torch.tensor(Xt[...,0].sum(1)))};top={}
for n,t in(('position',0),('position + treatment',1)):
    w=fit(*feats(X,t),y);F,A=feats(Xt,t);B[n]=bits(F,A,yt,w);top[n]=((F@w).masked_fill(~A,-1e9).argmax(1)==yt).double().numpy()
B={k:v.numpy() for k,v in B.items()}
ug,ix=np.unique(gt,return_inverse=True)
def ci(d):
    s=np.bincount(ix,d);c=np.bincount(ix);k=r.integers(0,len(ug),(4000,len(ug)));b=s[k].sum(1)/c[k].sum(1);return '%+.3f [%+.3f %+.3f]'%(d.mean(),*np.quantile(b,[.025,.975]))
print(len(ug),'test games,',len(yt),'turns; bits:',{k:round(v.mean(),3) for k,v in B.items()},'top guess right:',{k:round(v.mean(),3) for k,v in top.items()},'chance %.3f'%(1/Xt[...,0].sum(1)).mean())
print('position better than equal odds',ci(B['equal odds']-B['position']));print('treatment adds',ci(B['position']-B['position + treatment']))
L=np.where(Xt[...,0]>0,Xt[...,8]/100,-1e9);L-=L.max(1,keepdims=True);q=np.exp(L);q/=q.sum(1,keepdims=True);b=-np.log2(q[np.arange(len(yt)),yt.numpy()]);print('treatment odds as is (hot): bits %.3f, gain over equal odds'%b.mean(),ci(B['equal odds']-b))
L=np.where(Xt[...,0]>0,Xt[...,7]/100,-1e9);L-=L.max(1,keepdims=True);q=np.exp(L);q/=q.sum(1,keepdims=True);b=-np.log2(q[np.arange(len(yt)),yt.numpy()].clip(1e-9));print('treatment odds as is (cold): bits %.3f, gain'%b.mean(),ci(B['equal odds']-b))
for a,z in((6,12),(12,18),(18,26),(26,40),(40,300)):
    k=(pt>=a)&(pt<z)
    if k.sum()>30:print('ply',a,z,k.sum(),'top right: position %.2f, plus treatment %.2f'%(top['position'][k].mean(),top['position + treatment'][k].mean()),'chance %.2f'%(1/Xt[k][...,0].sum(1)).mean())
