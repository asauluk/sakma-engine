# E19 secret queen: sq.py speed | data | play
import sys,time; from fog import *
L.sq_match.restype=C.c_long;W=3+8*9
def m(a,b,N,seed,temp=0,cap=0,depth=2,pa=0.,pb=0.):
    out=np.zeros((N,8),np.int32);R=np.zeros((max(cap,1),W),np.int32);k=L.sq_match(a,b,N,C.c_long(seed),4,depth,temp,C.c_double(pa),C.c_double(pb),i(out),i(R) if cap else None,C.c_long(cap));return out,R[:k]
if __name__=='__main__':
    if sys.argv[1]=='speed':
        for x in((0,0,0),(1,0,0),(0,0,5000)):
            t=time.time();o,R=m(x[0],x[1],40,195000000,cap=x[2]);print(x,'%.1fs'%(time.time()-t),o[:,1].mean(),np.bincount(o[:,2:4].ravel(),minlength=4),len(R),flush=True)
    if sys.argv[1]=='price':
        for p in(.1,.2,.35,.5):
            t=time.time();o,_=m(0,0,400,195100000,pa=p);print('price',p,'%.3f [%.3f %.3f]'%score(o)[:3],'secret ends (hidden, used, captured, promoted)',np.bincount(o[:,2],minlength=4),'median ply used',np.median(o[o[:,2]==1,4]),'v no price',np.median(o[o[:,3]==1,5]),'%.0fs'%(time.time()-t),flush=True)
    if sys.argv[1]=='data':
        o,_=m(0,0,1000,198000000,pa=.35);print('price .35 v none, fresh %.3f [%.3f %.3f]'%score(o)[:3],flush=True)
        for n,N,s in(('train',3000,196000000),('test',1000,197000000)):
            t=time.time();o,R=m(0,0,N,s,cap=80000,pa=.35,pb=.35);np.savez(f'/tmp/sq_{n}.npz',R=R,o=o);print(n,len(R),'rows',np.bincount(o[:,2:4].ravel(),minlength=4),'%.0fs'%(time.time()-t),flush=True)
