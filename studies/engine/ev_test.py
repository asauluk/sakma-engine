# E21a-c on frozen settings
from ev_fit import *
F=json.load(open('/tmp/ev_fit2.json'));bk=lambda p:np.digitize(p,[10,20,30,40,60])
def one(fs,p):
    R,P,E=load(fs);f_=F[str(p)];h=R[:,5]==1;A=accum(R,E,f_['g'])
    # games from different files can share an id
    n=0;ids=[]
    for x in fs:a=np.load(x)['rows'][:,0];ids.append(a-a.min()+n);n+=a.max()-a.min()+1
    G=np.concatenate(ids);return R[h],gain(R,P,A[:,f_['t']],f_['b']),gain(R,P,E[:,f_['t']],f_['b']),G[h]
for p,n in((6,'king'),(5,'queen')):
    R,v,w,G=one(sorted(glob.glob(f'/tmp/ete_{p}_*.npz')),p);print(n,'own engine, bits saved',ci(v,G),len(v),'turns')
    th=R[:,4]==1;B=bk(R[:,1]);print('   after a threat',ci(w[th],G[th]),th.sum(),'| after an ordinary move',ci(w[~th],G[~th]))
    u,ix=np.unique(G,return_inverse=True);bs=[]
    def diff(W):
        t=c=0
        for b in range(6):
            a=(B==b);x,y=W*(a&th),W*(a&~th)
            if x.sum()>0 and y.sum()>0:t+=x.sum()*((w*x).sum()/x.sum()-(w*y).sum()/y.sum());c+=x.sum()
        return t/c
    for _ in range(600):bs.append(diff(np.bincount(r.integers(0,len(u),len(u)),minlength=len(u))[ix]))
    print('   threat minus ordinary, matched on move number %+.4f [%+.4f %+.4f]'%(diff(np.ones(len(w))),*np.quantile(bs,[.025,.975])))
    for o in('deep','squeeze','unlearned','greedy','misty'):
        R,v,w,G=one(sorted(glob.glob(f'/tmp/eop_{o}_{p}_*.npz')),p);print('  ',o,ci(v,G),len(v),'turns')
