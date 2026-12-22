"""run.py : plays each set once, in chunks of 500 that survive a restart"""
import os,time;from look import *
os.makedirs('games',exist_ok=True);LV={0:-1,2:.15}
def sets():
    for a,d in LV.items():
        for j,(k,net,op,n) in enumerate([('known_old',0,E(0,0.),2000),('past',0,E(0),1000),('nomove7',1,E(1,0.),1000),('long',1,E(1,40.,11.),1000),('walker',1,E(1,40.,12.),1000),('known_new',1,E(1),4000 if a else 2000)]): yield a,d,k,net,op,n,440_000_000+(a//2)*8_000_000+j*500_000
if __name__=='__main__':
    for a,d,k,net,op,n,seed in sets():
        for c in range(0,n,500):
            fn=f'games/{k}_{a}_{c}.npz'
            if os.path.exists(fn): continue
            t=time.time();R,o=look(net,op,d,500,seed+c);np.savez_compressed('/tmp/x.npz',R=R,o=o);os.system(f'cp /tmp/x.npz {fn}.part && mv {fn}.part {fn}');print(fn,round(time.time()-t),'s',flush=True)
    print('DONE',flush=True)
