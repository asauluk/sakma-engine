"""Opens the sealed games. Run once."""
from cells import *
R,P,T=load('study.npz');n=600;a=cells(R,P,T,R[:,0]<n);b=cells(R,P,T,R[:,0]>=n)
conf=[k for k in a if max(a[k][3:])>=200 and a[k][1]*a[k][2]>0 and b[k][1]*b[k][2]>0 and a[k][0]*b[k][0]>0];print('confirmed in study games',len(conf))
R,P,T=load('sealed.npz');c=cells(R,P,T);ok=[k for k in conf if c[k][1]*c[k][2]>0 and c[k][0]*a[k][0]>0];print('hold on sealed games',len(ok),'| did not:',[k for k in conf if k not in ok])
print('sealed mean surprise %+.4f [%+.4f %+.4f]'%ci(R[:,13]-R[:,11],R[:,0].astype(int)));print(moments(R))
