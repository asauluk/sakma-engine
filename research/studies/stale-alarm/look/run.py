"""run.py cal|test : plays each set once, in chunks of 500 that survive a restart"""
import sys,os,time;from look import *
os.makedirs('games',exist_ok=True);LV=[-1,.05,.15,.40]
def sets(kind):
    for a,d in enumerate(LV):
        base=420_000_000+a*4_000_000
        for j,(k,net,op,n) in enumerate([('cal_old',0,E(0,0.),1000),('cal_new',1,E(1),1000),('known_old',0,E(0,0.),1000),('known_new',1,E(1),1000 if a==0 else 3000),('past',0,E(0),600),('nomove7',1,E(1,0.),600)]):
            if (k[:3]=='cal')==(kind=='cal'): yield a,d,k,net,op,n,base+j*500_000
if __name__=='__main__':
    for a,d,k,net,op,n,seed in sets(sys.argv[1]):
        for c in range(0,n,500):
            fn=f'games/{k}_{a}_{c}.npz'
            if os.path.exists(fn): continue
            t=time.time();m=min(500,n-c);R,o=look(net,op,d,m,seed+c);np.savez_compressed('/tmp/x.npz',R=R,o=o);os.system(f'cp /tmp/x.npz {fn}.part && mv {fn}.part {fn}');print(fn,m,round(time.time()-t),'s',flush=True)
    print('DONE',flush=True)
