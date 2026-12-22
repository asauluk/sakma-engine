from ev_fit import *
def show(n,fs):
    R,P,E=load(fs);i=np.arange(len(R));U=np.where(P>0,1.,0);U/=np.maximum(U.sum(1,keepdims=True),1)
    print(n,'turns',(R[:,5]==1).sum())
    for g in(0,.5,.85):
        A=accum(R,E,g);print('  fading',g,'on top of net:',[(t,b,round(float(gain(R,P,A[:,t],b).mean()),4)) for t in(0,1,2) for b in(.2,.5,1)])
import sys
for a in sys.argv[1:]: show(a,sorted(glob.glob(f'/tmp/{a}_*.npz')))
