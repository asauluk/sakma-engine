"""R9a: bits per hidden piece and king calibration, old and repaired network, on 400 fresh games in 40 blocks"""
from fogr import *
u=lambda v:v.ctypes.data_as(C.POINTER(C.c_uint8));d=[];kc=np.zeros((2,2));tot=np.zeros(2);n=0
for b in range(40):
    cap=2000;o=np.zeros((10,45),np.int32);X=np.zeros((cap,NF,64),np.uint8);Y=np.zeros((cap,64),np.uint8);p=player(samples=16)
    m=L.match(f(p),f(p),10,C.c_long(340_000_000+b*100),4,i(o),u(X),u(Y),C.c_long(cap),C.c_float(.3),3,0);s=np.zeros(2);c=0
    for k in range(m):
        x=X[k].astype(np.float32)/255;hid=(x[12]<.5);q=np.flatnonzero(hid&(Y[k]>0));c+=len(q)
        for j in (0,1):
            pr=np.zeros(448,np.float32);L.net_forward(j,f(x),f(pr));pr=pr.reshape(7,64);s[j]-=np.log2(np.maximum(pr[Y[k][q],q],1e-6)).sum()
            kp=pr[6]*hid;z=kp.argmax()
            if .45<kp[z]<.95: kc[j]+=[Y[k][z]==6,1]
    d.append(s/c);tot+=s;n+=c
d=np.array(d);g=d[:,0]-d[:,1];r=np.random.default_rng(0);bs=g[r.integers(0,40,(4000,40))].mean(1)
print('bits per hidden piece old %.3f new %.3f | gain %.3f [%.3f %.3f]'%(*d.mean(0),g.mean(),*np.quantile(bs,[.025,.975])),'| king, 45-95%% sure: right old %.2f (n=%d) new %.2f (n=%d)'%(kc[0,0]/kc[0,1],kc[0,1],kc[1,0]/kc[1,1],kc[1,1]))
