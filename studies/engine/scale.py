from fog import *
load_net(NETS+'/net1.npz',0);B=lambda s:player('learned',samples=s,depth=1)
for a,b,n in ((128,32,240),(512,128,100)): print(a,'guesses v',b,'%.3f [%.3f %.3f]'%score(match(B(a),B(b),n,seed=130000000))[:3],n,'games',flush=True)
