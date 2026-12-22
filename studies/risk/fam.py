"""fam.py GAMES SEED family... : every level of a condition gets its own appetite, drawn each game from -0.5, 0, +0.5. Repaired network on both sides."""
import sys,time;from fogr import *
n,s=int(sys.argv[1]),int(sys.argv[2])
for fam in map(int,sys.argv[3:]):
    t=time.time();o=match(player(fam=fam,net=1),player(net=1),n,s+fam*1000000);np.save(f'res/fam{fam}_{s}.npy',o);print('batch',FAMS[fam],n,'games %.0fs'%(time.time()-t),flush=True)
