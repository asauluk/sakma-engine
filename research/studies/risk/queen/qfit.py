"""R14a: fit on q_train.npy, one look at q_test.npy. Writes queen.npy"""
import numpy as np
N=['base','share','share new','share old','fog odds','fog lines','knight squares','defended','queen moves','rank','unseen Q','unseen R','unseen minors','middle','late','just lost one','capture']
def load(p): R=np.load(p);R=R[R[:,22]==0];return R[:,0].astype(int),R[:,1].astype(int),R[:,3].astype(float),R[:,4:21].astype(float),R[:,21].astype(float)
def logit(X,y,l=1e-6):
    m,sd=X.mean(0),X.std(0);m[0],sd[0]=0,1;sd[sd==0]=1;Z=(X-m)/sd;b=np.zeros(Z.shape[1])
    for _ in range(40):
        p=1/(1+np.exp(-Z@b));H=(Z*(p*(1-p))[:,None]).T@Z/len(y)+l*np.eye(len(b));st=np.linalg.solve(H,Z.T@(y-p)/len(y)-l*b);b+=st
        if abs(st).max()<1e-8: break
    w=b/sd;w[0]-=(b[1:]*m[1:]/sd[1:]).sum();return w
g,t,y,X,sh=load('q_train.npy');wb=logit(X[:,:2],y);w=logit(X,y);full=np.zeros(20);full[:17]=w;np.save('queen.npy',full);print('train moves',len(y),'danger %.4f'%y.mean());print(', '.join('%s %+.2f'%v for v in zip(N,w)))
g,t,y,X,sh=load('q_test.npy');P=lambda X,w:1/(1+np.exp(-X@w));pb,pl=P(X[:,:2],wb),P(X,w);bits=lambda p:-(y*np.log2(p)+(1-y)*np.log2(1-p))
rng=np.random.default_rng(0);u,ix=np.unique(g,return_inverse=True);K=rng.integers(0,len(u),(2000,len(u)))
def ci(num,den): m=num[K].sum(1)/den[K].sum(1);return '%+.4f [%+.4f %+.4f]'%(num.sum()/den.sum(),*np.quantile(m,[.025,.975]))
c=np.bincount(ix);print('test games',len(u),'moves',len(y),'dangers',int(y.sum()),'bits a move: share %.4f learned %.4f, saved'%(bits(pb).mean(),bits(pl).mean()),ci(np.bincount(ix,bits(pb)-bits(pl)),c))
# within one turn: pairs, one move dangerous and one safe
o=np.argsort(t,kind='stable');st=np.flatnonzero(np.r_[True,t[o][1:]!=t[o][:-1]]);hb=np.zeros(len(u));hl=np.zeros(len(u));n=np.zeros(len(u));mixed=dang=0
for a,b in zip(st,np.r_[st[1:],len(o)]):
    q=o[a:b];d,s=q[y[q]>0],q[y[q]==0];dang+=len(d)>0
    if len(d) and len(s):
        mixed+=1;k=ix[q[0]];n[k]+=len(d)*len(s)
        for z,h in ((sh,hb),(pl,hl)): v=z[d][:,None]-z[s][None];h[k]+=(v>0).sum()+.5*(v==0).sum()
print('turns',len(st),'with a danger among the six',dang,'of them with a safe move too',mixed);print('right order within a turn: share',ci(hb,n),'learned',ci(hl,n),'gain',ci(hl-hb,n))
lo=sh<.05;print('rated under 5%%: %d moves, real %.4f, and %.2f of all dangers'%(lo.sum(),y[lo].mean(),y[lo].sum()/y.sum()));e=np.quantile(pl[lo],[0,.2,.4,.6,.8,1]);k=np.clip(np.searchsorted(e,pl[lo],'right')-1,0,4);print('  by fifth of learned estimate: says>real',' '.join('%.4f>%.4f'%(pl[lo][k==j].mean(),y[lo][k==j].mean()) for j in range(5)))
def fa(p): T=np.quantile(p[y>0],.5);f=p>=T;return (1-y[f].mean()),f[y==0].mean()
print('catching half the dangers, false warnings: share %.2f learned %.2f; safe moves warned %.4f and %.4f'%(fa(pb)[0],fa(pl)[0],fa(pb)[1],fa(pl)[1]))
