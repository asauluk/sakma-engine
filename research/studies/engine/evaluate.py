"""E1-E3. evaluate.py net.npz [older.npz]"""
import sys,time; from fog import *
load_net(sys.argv[1],0); load_net(sys.argv[2],1); S=16; P=lambda k,**a: player(k,samples=a.pop('samples',S),depth=a.pop('depth',1),**a)
def run(name,a,b,n,seed):
    t=time.time();o=match(a,b,n,seed=seed);s=score(o);w=o[o[:,0]>0]; print('%-34s score %.3f [%.3f %.3f] win %.2f draw %.2f | plies %.0f | wins after 3+ pawns down for 6+ plies %.2f | (%d games, %.0fs)'%(name,*s,o[:,1].mean(),(w[:,3]>=6).mean() if len(w) else 0,n,time.time()-t),flush=True)
run('learned v random',P('learned'),P('random'),200,9100000)
run('learned v greedy',P('learned'),P('greedy'),300,9200000)
run('learned v sight-only',P('learned'),P('sight'),300,9300000)
run('E1 learned v uniform',P('learned'),P('uniform'),600,9400000)
run('E2 learned v sees-everything',P('learned'),P('cheat'),400,9500000)
run('E2 uniform v sees-everything',P('uniform'),P('cheat'),400,9500000)
run('E3 sacrifice style v balanced',P('learned',style=SACRIFICE),P('learned'),600,9600000)
run('round 2 net v round 1 net',P('learned'),P('learned',net=1),400,9700000)
run('32 guesses v 8 guesses',P('learned',samples=32),P('learned',samples=8),300,9800000)
