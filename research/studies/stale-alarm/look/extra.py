"""Exploratory, after the results. Uses the games already played."""
import sys;sys.argv=['x','none']
src=open('score.py').read().split("if sys.argv[1]=='cal':")[0];exec(src)
print('1. calibration games resampled too: past failure wait, looking minus passive; share by 50; false alarms by 100 (old, new)')
def thr(k,a):
    R,o=D[k,a];c=checks(R);g=R[c,0].astype(int);n=len(o);return np.bincount(g,R[c,2]-R[c,3],n),np.bincount(g,minlength=n)
D={(k,a):load(k,a) for k in N for a in range(4)};S={k:thr(*k) for k in D}
W={}
for a in range(4):
    out=[]
    for _ in range(300):
        def cal(ob):
            s,c=S['cal_'+ob,a];i=rng.integers(0,1000,1000);mu=s[i].sum()/c[i].sum();v=s[i]-mu*c[i];return mu,v.mean(),v.std(),np.quantile(runs((v-v.mean())/v.std(),B=400).max(1),.95)
        r=[]
        co,cn=cal('old'),cal('new')
        for k,(mu,m,sd,h) in (('past',co),('known_old',co),('known_new',cn)):
            s,c=S[k,a];i=rng.integers(0,len(s),len(s));t=first(runs(((s-mu*c)[i]-m)/sd,B=300),h);r+=[t.mean(),(t<=50).mean(),(t<=100).mean()]
        out.append(r)
    out=np.array(out);W[a]=out[:,0];q=lambda x:np.round(np.quantile(x,[.025,.5,.975]),2)
    print(LV[a],'by 50',q(out[:,1]),'false alarms old',q(out[:,5]),'new',q(out[:,8]),'wait diff 98.3%',np.round(np.quantile(W[a]-W[0],[.0083,.5,.9917]),1),'share of draws shorter %.3f'%(W[a]<W[0]).mean(),'at least a quarter shorter %.2f'%(W[a]<=.75*W[0]).mean())
print('2. stated and right: all fairly sure turns with king hidden, against the turns that got checked')
for k in ('known_new','nomove7','known_old','past'):
    for a in (0,2):
        R,o=D[k,a];t=(R[:,2]>=.45)&(R[:,8]>0);c=checks(R);l=c&(R[:,5]>0)
        print(k,LV[a],'all turns: said %.2f right %.2f (n %d)'%(R[t,2].mean(),R[t,3].mean(),t.sum()),'| checked: said %.2f right %.2f (n %d)'%(R[c,2].mean(),R[c,3].mean(),c.sum()),('| by a look: said %.2f right %.2f (n %d)'%(R[l,2].mean(),R[l,3].mean(),l.sum())) if a else '')
print('3. checks until the median warning',{LV[a]:round(m*q,1) for a,(m,q) in enumerate(((25,.52),(20,.76),(17,.90),(14,1.24)))})
