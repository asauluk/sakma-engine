"""run.py cal | test : plays the games once and saves them"""
import sys,os,time;from watch import *
os.makedirs('games',exist_ok=True)
for k,(net,op,n,seed) in CASES.items():
    if (k[:3]=='cal')!=(sys.argv[1]=='cal'): continue
    fn='games/'+k.replace(' ','_')+'.npz'
    if os.path.exists(fn): continue
    t=time.time();R,o=watch(observer(net),op,n,seed);np.savez_compressed(fn,R=R,o=o);print(k,len(R),round(time.time()-t),'s',flush=True)
