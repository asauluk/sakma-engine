# does the evidence say anything on its own (candidate squares equally likely), before the network's odds are used?
from ev_fit import *
for n,fs in(('king',['/tmp/evm_1.npz','/tmp/evm_2.npz']),('king, true board',['/tmp/evo_1.npz','/tmp/evo_2.npz']),('queen',sorted(glob.glob('/tmp/evq_?.npz'))),('king, move fully seen',sorted(glob.glob('/tmp/evc6_?.npz'))),('queen, move fully seen',sorted(glob.glob('/tmp/evc5_?.npz')))):
    R,P,E=load(fs);i=np.arange(len(R));c=E[:,0]!=0;ok=(R[:,5]==1)&c[i,R[:,3]];U=c/np.maximum(c.sum(1,keepdims=True),1);R2=R.copy();R2[:,5]=ok
    PC=np.where(c,P,0);PC/=np.maximum(PC.sum(1,keepdims=True),1e-9)
    print(n,'turns',ok.sum(),'doubt over candidates %.2f bits; network saves %.3f'%(np.log2(c.sum(1)[ok]).mean(),(np.log2(PC[i,R[:,3]]+1e-9)[ok]+np.log2(c.sum(1)[ok])).mean()))
    for g in(0,.85):
        A=accum(R2,E,g);print('  evidence alone, fading',g,[(t,b,round(float(gain(R2,U,A[:,t],b).mean()),3)) for t in(0,1) for b in(.5,1)])
