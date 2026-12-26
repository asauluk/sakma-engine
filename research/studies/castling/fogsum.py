"""Pool the rounds saved by fogtest.py. usage: PYTHONPATH=<patched copy> python3 fogsum.py"""
import glob; from fog import *; from fogtest import rep
A='never by7 by10 by13 side exact castle60 lines20 both'.split(); R={}
for a in A:
    f=[p for p in sorted(glob.glob(f'/tmp/fogc/{a}_16_1_8[2345]*.npy'))]; R[a]=np.concatenate([np.load(p) for p in f]); print(len(R[a]),end=' '); rep(a,R[a])
    c=np.concatenate([np.load(p) for p in f if '82000001' not in p]); print('      new seeds only %.3f [%.3f %.3f]'%score(c)[:3])
r=np.random.default_rng(1)
def d(a,b,sel=lambda o:np.ones(len(o)//2,bool)):
    x,y=[((R[k][:,0]+1)/2).reshape(-1,2).mean(1) for k in(a,b)]; m=min(len(x),len(y)); x=x[:m]-y[:m]; q=x[r.integers(0,m,(4000,m))].mean(1); print(f'{a} minus {b}: %.3f [%.3f %.3f]'%(x.mean(),*np.quantile(q,[.025,.975])))
d('by7','never');d('by7','by10');d('by10','by13');d('by7','by13');d('both','castle60')
# where our king fell early, by whether it had castled
for a in('castle60','both','never'):
    o=R[a];e=(o[:,0]<0)&(o[:,1]<=36);print(a,'lost king by move 18:',e.sum(),'of',len(o),'| castled before that:',(e&(o[:,5]>0)).sum())
