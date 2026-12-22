# E21: fit on training games and freeze, per piece
from ev_fit import *
F={}
for p in(6,5):
    R,P,E=load(sorted(glob.glob(f'/tmp/etr_{p}_*.npz')));best=(-9,)
    for g in(0,.5,.7,.85,.95):
        A=accum(R,E,g)
        for t in range(3):
            for b in(.1,.2,.3,.45,.6,.8,1,1.3,1.7):best=max(best,(float(gain(R,P,A[:,t],b).mean()),g,t,b))
    print('king' if p==6 else 'queen','training gain %.4f bits, fading %.2f, temperature no. %d, weight %.2f'%best);F[p]=dict(g=best[1],t=best[2],b=best[3])
json.dump(F,open('/tmp/ev_fit2.json','w'))
