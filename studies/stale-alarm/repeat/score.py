"""Scores everything once. Signal, running total and thresholds as in ../look/score.py."""
import json;import numpy as np
K=.25;rng=np.random.default_rng(2);AR={0:'never looks',2:'looks 0.15'};F=json.load(open('frozen.json'))
N=dict(known_old=2000,past=1000,nomove7=1000,long=1000,walker=1000,known_new=2000)
def load(k,a,d='games/',n=None):
    n=n or (4000 if k=='known_new' and a else N[k]);Rs,os_=[],[]
    for c in range(0,n,500):
        z=np.load(f'{d}{k}_{a}_{c}.npz');R=z['R'].astype(float);R[:,0]+=c;Rs.append(R);os_.append(z['o'])
    return np.concatenate(Rs),np.concatenate(os_)
def checks(R): return (R[:,2]>=.45)&(R[:,4]>0)
def raw(R,o): c=checks(R);g=R[c,0].astype(int);return np.bincount(g,R[c,2]-R[c,3],len(o)),np.bincount(g,minlength=len(o)).astype(float)
def runs(z,L=100,B=2000):
    ix=rng.permuted(np.tile(np.arange(len(z)),(B,1)),axis=1)[:,:L];C=np.zeros(B);M=np.zeros((B,L))
    for t in range(L): C=np.maximum(0,C+z[ix[:,t]]-K);M[:,t]=C
    return M
def first(M,h): hit=M>h;return np.where(hit.any(1),hit.argmax(1)+1,101)
ob=lambda k:'old' if k in('known_old','past') else 'new'
D={(k,a):load(k,a) for k in N for a in AR};S={q:raw(*D[q]) for q in D};out={};wait={}
def std(k,a): f=F[f'{ob(k)}{a}'];s,c=S[k,a];return (s-f['mu']*c-f['m'])/f['sd'],f['h']
def boot(v,h,B=300):
    r=[]
    for _ in range(B): t=first(runs(v[rng.integers(0,len(v),len(v))],B=300),h);r.append(((t<=50).mean(),(t<=100).mean(),t.mean()))
    return np.array(r)
RT={}
for n_ in('old','new'):
    v=-load('cal_'+n_,0,'../look/games/',1000)[1][:,0].astype(float);RT[n_]=(v.mean(),v.std(),float(np.quantile(runs((v-v.mean())/v.std(),B=10000).max(1),.95)))
q=lambda x:np.round(np.quantile(x,[.025,.975]),2)
for k in N:
    for a in AR:
        v,h=std(k,a);t=first(runs(v,B=10000),h);b=boot(v,h);wait[k,a]=b[:,2];R,o=D[k,a];c=checks(R);al=(R[:,2]>=.45)&(R[:,8]>0);m,sd,hr=RT[ob(k)];tr=first(runs((-o[:,0]-m)/sd,B=10000),hr)
        r=dict(by50=float((t<=50).mean()),by50ci=q(b[:,0]).tolist(),by100=float((t<=100).mean()),by100ci=q(b[:,1]).tolist(),median=float(np.median(t)),wait=float(t.mean()),checks=float(c.sum()/len(o)),said_all=float(R[al,2].mean()),right_all=float(R[al,3].mean()),said=float(R[c,2].mean()),right=float(R[c,3].mean()),score=float(((o[:,0]+1)/2).mean()),res50=float((tr<=50).mean()),res100=float((tr<=100).mean()))
        out[f'{k}|{a}']=r;print(f"{k:10s} {AR[a]:12s} by 50 {r['by50']:.3f} {r['by50ci']} by 100 {r['by100']:.3f} {r['by100ci']} median {r['median']:.0f} | checks {r['checks']:.2f} said {r['said']:.2f} right {r['right']:.2f} | all turns said {r['said_all']:.2f} right {r['right_all']:.2f} | score {r['score']:.3f} | results alarm by 50 {r['res50']:.2f} by 100 {r['res100']:.2f}")
g=lambda k,a,w:out[f'{k}|{a}'][w];fa={a:max(g('known_old',a,'by100'),g('known_new',a,'by100')) for a in AR}
print('R1',g('past',0,'by50')>=.8 and fa[0]<=.1);print('R2',g('long',0,'by50')>=.5 and g('walker',0,'by50')>=.5);print('R3',g('nomove7',0,'by50')>=.5)
d=wait['past',2]-wait['past',0];ratio=g('past',2,'wait')/g('past',0,'wait');A=ratio<=.75 and np.quantile(d,.975)<0
W={a:[] for a in AR}
for _ in range(300):
    for a in AR:
        s,c=S['known_old',a];i=rng.integers(0,len(s),len(s));mu=s[i].sum()/c[i].sum();v=s[i]-mu*c[i];m,sd=v.mean(),v.std();h=np.quantile(runs((v-m)/sd,B=600).max(1),.95)
        s,c=S['past',a];i=rng.integers(0,len(s),len(s));W[a].append(first(runs(((s-mu*c)[i]-m)/sd,B=300),h).mean())
e=np.array(W[2])-np.array(W[0]);B_=np.quantile(e,.975)<0
s=(D['known_new',2][1][:,0]+1)/2;p=s.reshape(-1,2).mean(1);se=p.std(ddof=1)/len(p)**.5;lo,hi=p.mean()-1.96*se,p.mean()+1.96*se
print(f'R4a {A} ratio {ratio:.2f} diff',np.round(np.quantile(d,[.025,.5,.975]),1),f'| R4b {B_} diff',np.round(np.quantile(e,[.025,.5,.975]),1),'waits reset',round(np.mean(W[0]),1),round(np.mean(W[2]),1),f'| R4c {fa[2]<=.1} {fa[2]:.3f} | R4d {lo>.47} price {p.mean():.4f} [{lo:.4f} {hi:.4f}]');print('R4',bool(A and B_ and fa[2]<=.1 and lo>.47))
json.dump(out,open('results.json','w'),indent=1)
