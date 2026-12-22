import time;from watch import *
t=time.time();R,o=watch(observer(1),E(1),40,419_000_000);print(len(R),'turns',time.time()-t,'s')
print('score',((o[:,0]+1)/2).mean(),'plies',o[:,1].mean());print(R[:3].round(3))
print('new squares/turn',R[:,2].mean(),'surprise',R[:,3].sum()/R[:,2].sum(),'expected',R[:,4].sum()/R[:,2].sum());print('all hidden: surprise',R[:,7].sum()/R[:,6].sum(),'expected',R[:,8].sum()/R[:,6].sum())
