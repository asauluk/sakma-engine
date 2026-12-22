"""score.py cal : set and freeze thresholds. score.py test : score everything once."""
import sys,json,glob;import numpy as np
K=.25;rng=np.random.default_rng(1);LV=['passive','0.05','0.15','0.40'];N=dict(cal_old=1000,cal_new=1000,known_old=1000,known_new=3000,past=600,nomove7=600)
def load(k,a):
    Rs,os_=[],[];n=1000 if (k=='known_new' and a==0) else N[k]
    for c in range(0,n,500):
        z=np.load(f'games/{k}_{a}_{c}.npz');R=z['R'].astype(float);R[:,0]+=c;Rs.append(R);os_.append(z['o'])
    return np.concatenate(Rs),np.concatenate(os_)
def checks(R): return (R[:,2]>=.45)&(R[:,4]>0)
def sig(R,o,mu): c=checks(R);return np.bincount(R[c,0].astype(int),R[c,2]-R[c,3]-mu,len(o))
def runs(z,L=100,B=2000):
    ix=rng.permuted(np.tile(np.arange(len(z)),(B,1)),axis=1)[:,:L] if len(z)>=L else None;C=np.zeros(B);M=np.zeros((B,L))
    for t in range(L): C=np.maximum(0,C+z[ix[:,t]]-K);M[:,t]=C
    return M
def first(M,h): hit=M>h;return np.where(hit.any(1),hit.argmax(1)+1,101)
if sys.argv[1]=='cal':
    F={}
    for ob in ('old','new'):
        for a in range(4):
            R,o=load('cal_'+ob,a);c=checks(R);mu=(R[c,2]-R[c,3]).mean();v=sig(R,o,mu)
            F[f'{ob}{a}']=dict(mu=mu,m=v.mean(),sd=v.std(),h=float(np.quantile(runs((v-v.mean())/v.std(),B=10000).max(1),.95)));print(ob,LV[a],F[f'{ob}{a}'],'checks/game',c.sum()/len(o))
    json.dump(F,open('frozen.json','w'));sys.exit()
F=json.load(open('frozen.json'));out={};wait={}
def z(k,a):
    ob='old' if k in('known_old','past') else 'new';f=F[f'{ob}{a}'];R,o=load(k,a);return (sig(R,o,f['mu'])-f['m'])/f['sd'],f['h'],R,o
for k in ('known_old','known_new','past','nomove7'):
    for a in range(4):
        v,h,R,o=z(k,a);t=first(runs(v,B=10000),h);c=checks(R)
        boot=[]
        for _ in range(300):
            tb=first(runs(v[rng.integers(0,len(v),len(v))],B=300),h);boot.append(((tb<=50).mean(),(tb<=100).mean(),tb.mean()))
        boot=np.array(boot);wait[k,a]=boot[:,2]
        r=dict(by50=float((t<=50).mean()),by50ci=np.quantile(boot[:,0],[.025,.975]).tolist(),by100=float((t<=100).mean()),by100ci=np.quantile(boot[:,1],[.025,.975]).tolist(),wait=float(t.mean()),median=float(np.median(t)),checks=float(c.sum()/len(o)),looks=float(R[:,5].sum()/len(o)),said=float(R[c,2].mean()),right=float(R[c,3].mean()),z=float(v.mean()),score=float(((o[:,0]+1)/2).mean()))
        out[f'{k}|{LV[a]}']=r;print(f"{k:10s} {LV[a]:8s} checks/game {r['checks']:.2f} looks {r['looks']:.2f} | said {r['said']:.2f} right {r['right']:.2f} | by 50 {r['by50']:.3f} {np.round(r['by50ci'],2)} by 100 {r['by100']:.3f} {np.round(r['by100ci'],2)} median {r['median']:.0f} mean wait {r['wait']:.1f} | score {r['score']:.3f}")
ok=[];price={};q4={}
for a in range(4):
    p=out['past|'+LV[a]];fa=max(out[k+'|'+LV[a]]['by100'] for k in('known_old','known_new'));ok.append(p['by50']>=.8 and fa<=.1)
    if a:
        s=np.concatenate([(load(k,a)[1][:,0]+1)/2 for k in('cal_new','known_new')]);pr=s[:len(s)//2*2].reshape(-1,2).mean(1);se=pr.std(ddof=1)/len(pr)**.5
        price[a]=(s.mean(),s.mean()-2.394*se,s.mean()+2.394*se)
        d=wait['past',a]-wait['past',0];w0=out['past|passive']['wait'];lo,hi=np.quantile(d,[.0083,.9917]);q4[a]=(p['wait']/w0,lo,hi,bool(p['wait']<=.75*w0 and hi<0));print(LV[a],'false alarms max %.3f'%fa,'price score %.4f [%.4f %.4f]'%price[a],'wait vs passive %.2f diff [%.1f %.1f] %s'%q4[a])
print('Q0',ok[0]);print('Q1',ok[1:]);q2=[bool(ok[a] and price[a][1]>.47) for a in(1,2,3)];print('Q2',q2);print('Q3',[bool(ok[a] and out['nomove7|'+LV[a]]['by50']>=.5) for a in(1,2,3)]);print('Q4',[q4[a][3] for a in(1,2,3)]);print('WHOLE',any(q2[a-1] and q4[a][3] for a in(1,2,3)))
json.dump(dict(out=out,price=price,q4=q4),open('results.json','w'),indent=1)
