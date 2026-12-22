from ev_fit import *
for n,fs in(('6 boards',['/tmp/ev_tr1.npz','/tmp/ev_tr2.npz']),('40 boards',['/tmp/evm_1.npz','/tmp/evm_2.npz']),('true board, king unknown',['/tmp/evo_1.npz','/tmp/evo_2.npz'])):
    R,P,E=load(fs);h=R[:,5]==1;H=-(P*np.log2(P+1e-12)).sum(1)[h].mean();print(n,'hidden rows',h.sum(),'net doubt %.2f bits, net miss %.2f bits'%(H,-np.log2(P[np.arange(len(R)),R[:,3]]+1e-9)[h].mean()),'evidence on true square non-zero %.2f'%(E[np.arange(len(R)),0,R[:,3]]!=0)[h].mean())
    for g in(0,.85):
        A=accum(R,E,g);print('  fading',g,[(t,b,round(gain(R,P,A[:,t],b).mean(),4)) for t in range(3) for b in(.2,.5,1)])
