from fogr import *;import time
x=np.random.rand(NF*64).astype(np.float32);p=np.zeros(448,np.float32);t=time.time()
for _ in range(500):L.net_forward(0,f(x),f(p))
print('forward ms',(time.time()-t)*2,p[:3])
for S in (4,32):
  t=time.time();o=match(player(samples=S),player(samples=S),8,399000000,1);print(S,'ms/move',1000*(time.time()-t)/o[:,1].sum())
