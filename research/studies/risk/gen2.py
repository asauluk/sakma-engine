"""Training rows for the repaired guess: neutral engine (opening rule on) against itself, a little more random than in matches."""
from fogr import *
XS,YS=[],[]
for k in range(8):
    a=player(samples=16);a[8]=.01;a[9]=.08;b=a.copy();n=600;cap=n*70;o=np.zeros((n,45),np.int32);X=np.zeros((cap,NF,64),np.uint8);Y=np.zeros((cap,64),np.uint8);u=lambda v:v.ctypes.data_as(C.POINTER(C.c_uint8))
    m=L.match(f(a),f(b),n,C.c_long(330_000_000+k*100000),4,i(o),u(X),u(Y),C.c_long(cap),C.c_float(.5),3,k%3*2);XS.append(X[:m].copy());YS.append(Y[:m].copy());print(k,m,'castled %.2f'%(o[:,14:16]>0).mean(),flush=True)
np.savez('/tmp/data_new.npz',X=np.concatenate(XS),Y=np.concatenate(YS))
