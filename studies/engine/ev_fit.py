# E21a-c: fit weight, fading and temperature on training games, freeze, then test
import numpy as np,sys,glob,json,os
r=np.random.default_rng(0)
def load(fs):
    d=[np.load(x) for x in fs];off=0;R=[];
    for q in d:a=q['rows'].copy();R.append(a)
    return np.concatenate(R),np.concatenate([q['P'] for q in d]),np.concatenate([q['E'] for q in d])
def accum(R,E,g): # evidence fades by g per observer turn; starts again when the king was in sight
    A=np.zeros_like(E);key=R[:,0]*2+(R[:,2]>0);last={}
    for i in range(len(R)):
        p=last.get(key[i]);A[i]=E[i]+(g*A[p] if p is not None and R[p,5] else 0);last[key[i]]=i
    return A
def gain(R,P,A,b): # bits saved on the true square, rows with the king hidden
    k=R[:,3];n=np.arange(len(R));h=R[:,5]==1;q=P*np.exp(np.clip(b*A,-20,20));return (np.log2(q[n,k]+1e-9)-np.log2(q.sum(1)+1e-12)-np.log2(P[n,k]+1e-9))[h]
def ci(v,g,B=2000):
    u,i=np.unique(g,return_inverse=True);s=np.bincount(i,v);c=np.bincount(i);j=r.integers(0,len(u),(B,len(u)));b=s[j].sum(1)/c[j].sum(1);return '%+.4f [%+.4f %+.4f]'%(v.mean(),*np.quantile(b,[.025,.975]))
if __name__=='__main__':
    R,P,E=load(sorted(glob.glob('/tmp/ev_tr?.npz')));best=(-9,)
    for g in(0,.5,.7,.85,.95):
        A=accum(R,E,g)
        for t in range(3):
            for b in(.1,.2,.3,.45,.6,.8,1,1.3): best=max(best,(gain(R,P,A[:,t],b).mean(),g,t,b))
    print('fitted on training games: gain %.4f, fading %.2f, temperature no. %d, weight %.2f'%best);_,g,t,b=best;json.dump(dict(g=g,t=t,b=b),open('/tmp/ev_fit.json','w'))
