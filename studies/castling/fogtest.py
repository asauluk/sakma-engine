"""usage: PYTHONPATH=<patched copy> python3 fogtest.py ROUND GAMES THREADS arm..."""
import sys,os,time; from fog import *
D=os.environ['PYTHONPATH']; load_net(D+'/net1.npz',0); SM=int(os.environ.get('SM',16)); DP=int(os.environ.get('DP',1))
B=lambda **a: player('learned',samples=SM,depth=DP,**a)
ARMS=dict(base={},castle60=dict(cb=60,cl=60),castle120=dict(cb=120,cl=60),lines20=dict(ln=20),lines40=dict(ln=40),both=dict(cb=60,cl=60,ln=20),both2=dict(cb=120,cl=60,ln=40),
 never=dict(cm=99),by5=dict(cm=5),by7=dict(cm=7),by10=dict(cm=10),by13=dict(cm=13),by16=dict(cm=16),side=dict(ks=1),exact=dict(ks=2))
def rep(n,o):
    s=score(o); w=o[:,13]>0; c=o[:,5]; e=(o[:,0]<0)&(o[:,1]<=36); eb=(o[:,0]>0)&(o[:,1]<=36)
    print('%-10s score %.3f [%.3f %.3f] white %.3f black %.3f | castled %.2f median move %.0f queen side %.2f | king lost by move 18: ours %.3f (black %.3f) theirs %.3f | opp castled %.2f | plies %.0f'%(n,*s[:3],((o[w,0]+1)/2).mean(),((o[~w,0]+1)/2).mean(),(c>0).mean(),np.median(c[c>0]) if (c>0).any() else 0,(o[c>0,6]==2).mean() if (c>0).any() else 0,e.mean(),e[~w].mean(),eb.mean(),(o[:,7]>0).mean(),o[:,1].mean()),flush=True)
if __name__=='__main__':
    seed=int(sys.argv[1]); assert seed<900000000
    for a in sys.argv[4:]:
        t=time.time(); o=match(B(**ARMS[a]),B(),int(sys.argv[2]),seed=seed,threads=int(sys.argv[3])); np.save(f'/tmp/fogc/{a}_{SM}_{DP}_{seed}.npy',o); rep(a,o); print('   %.0fs'%(time.time()-t))
