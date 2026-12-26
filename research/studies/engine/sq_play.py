import time,sys; from sq import *
def go(n,a,b,N,s): t=time.time();o,_=m(a,b,N,s,temp=0,pa=.35,pb=.35);print('%-28s %.3f [%.3f %.3f] %ds'%(n,*score(o)[:3],time.time()-t),flush=True)
go('watches treatment v equal odds',1,0,1000,198100000);go('told the answer v equal odds',2,0,1000,198101000)
def cold(R):
    X=R[:,3:].reshape(len(R),8,9);T=np.where(X[...,0]>0,X[...,7]/100,-1e9);return (T.argmax(1)==R[:,2]).mean(),(1/X[...,0].sum(1)).mean()
for n,p,d,w,wd in(('right about the owner',.35,2,-1,0),('wrong price',.1,2,.35,0),('wrong depth',.35,1,-1,2)):
    L.sq_watch(C.c_double(w),wd);o,R=m(0,0,300,198200000,cap=20000,depth=d,pa=p,pb=p);a,c=cold(R);print(n,len(R),'turns, top guess right %.2f, chance %.2f'%(a,c),flush=True)
print('done')
