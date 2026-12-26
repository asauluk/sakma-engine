"""run.py GAMES SEED arm[:opponent] ... ; each saved to res/ and printed. Same seeds for every arm."""
import sys,time,os;from fogr import *;from arms import ARMS
os.makedirs('res',exist_ok=True);n,s=int(sys.argv[1]),int(sys.argv[2])
for a in sys.argv[3:]:
    x,_,y=a.partition(':');t=time.time();o=match(player(**ARMS[x]),player(**ARMS[y or 'neutral']),n,s);np.save(f'res/{x}_v_{y or "neutral"}_{s}.npy',o)
    print('%-22s v %-10s %.3f [%.3f %.3f] draws %.2f plies %.0f games %d %.0fs'%(x,y or 'neutral',*score(o),(o[:,0]==0).mean(),o[:,1].mean(),n,time.time()-t),flush=True)
