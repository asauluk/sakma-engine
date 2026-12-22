from ev_fit import *
R,P,E=load(sorted(glob.glob('/tmp/evq_?.npz')));h=R[:,5]==1;print('queen hidden rows',h.sum(),'net miss %.2f bits'%-np.log2(P[np.arange(len(R)),R[:,3]]+1e-9)[h].mean())
for g in(0,.5,.85):
    A=accum(R,E,g);print('  fading',g,[(t,b,round(float(gain(R,P,A[:,t],b).mean()),4)) for t in range(3) for b in(.2,.5,1)])
