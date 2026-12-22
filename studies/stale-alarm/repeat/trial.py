"""Development, seeds 459,500,000 on. 1: the copied engine plays exactly as before. 2: which new enemies make the guess wrong,
judged on the truth over ALL fairly sure turns. What the alarm would see is deliberately not computed."""
from look import *
z=np.load('../look/games/past_2_500.npz');R,o=look(0,E(0),.15,100,420_000_000+2*4_000_000+4*500_000+500)
print('identical to the earlier games:',np.array_equal(R,z['R']) and np.array_equal(o,z['o']),flush=True)
for net in (1,0):
  for nm,op in (('same as itself',E(net,40. if net else 0.)),('castles long',E(net,40.,11.)),('walking king',E(net,40.,12.))):
    R,o=look(net,op,-1,100,459_500_000);t=(R[:,2]>=.45)&(R[:,8]>0);print('net',net+1,nm,'said %.2f right %.2f'%(R[t,2].mean(),R[t,3].mean()),'n',t.sum(),'observer scores %.2f'%((o[:,0]+1)/2).mean(),flush=True)
