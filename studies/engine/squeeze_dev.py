"""Tune the squeeze style on development seeds only."""
import sys; from fog import *
load_net(NETS+'/net1.npz',0); B=lambda **a: player('learned',samples=10,depth=1,**a)
def rep(name,o):
    w=o[:,0]>0;s=score(o);print('%-26s score %.3f [%.3f %.3f] | safe moves left to enemy %.1f | squeezed turns %.2f/game | squeeze->king opened by own move %.3f | full sequence to king capture: %.3f of games, %.3f of wins | wins 3+ down 6+ plies %.2f'%(name,*s[:3],o[:,8].mean()/10,o[:,5].mean(),o[:,6].mean(),o[:,7].mean(),o[w,7].mean(),(o[w,3]>=6).mean()),flush=True)
if __name__=='__main__':
    L.set_squeeze(int(sys.argv[1]) if len(sys.argv)>1 else 5)
    rep('balanced',match(B(),B(),240,seed=62000000))
    for wm,sq,ex in ((1,8,20),(1,20,20),(1,40,30),(.8,20,40)): rep(f'mat {wm} squeeze {sq} open {ex}',match(B(style=(wm,4.,4.,6.),squeeze=sq,expose=ex),B(),240,seed=62000000))
