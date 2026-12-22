"""Is the king blind spot really castling? Study games only, by whether the hidden king has left files d-f on its back two ranks."""
import numpy as np
z=np.load('study.npz');P,T,R=z['P'].astype(np.float32)/65535,z['T'],z['R'];k=(T==6);h=k.any(1);sq=k.argmax(1);fl=sq%8
for n,m in [('king still on files d-f',h&(fl>2)&(fl<6)),('king on the wings',h&((fl<3)|(fl>5)))]:
    pk=P[:,6];hm=(T>=0);e=(pk*hm)[:,sum(([r*8+c for c in (3,4,5)] for r in range(8)),[])].sum(1);print(n,m.sum(),'median chance given to its true square %.2f'%np.median(pk[m][np.arange(m.sum()),sq[m]]),'mean chance it is on d-f %.2f'%e[m].mean())
hi=h&((P[:,6]*(T>=0)).max(1)>.45)&((P[:,6]*(T>=0)).max(1)<.95);b=(P[:,6]*(T>=0))[hi].argmax(1);print('confident but not certain',hi.sum(),'right %.2f'%(b==sq[hi]).mean(),'guess on home square e8 %.2f'%(b==60).mean(),'king really on g8/c8 when wrong %.2f'%np.isin(sq[hi][b!=sq[hi]],[62,58,63,57]).mean())
