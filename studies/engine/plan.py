import sys; from fog import *
load_net(NETS+'/net1.npz',0);P=lambda **a:player('learned',samples=12,depth=1,dev=40,**a);S=dict(cb=60,cl=60,ln=20)
def go(n,a,b,N,seed): print('%-34s %.3f [%.3f %.3f]'%(n,*score(match(a,b,N,seed=seed,rand_plies=2))[:3]),flush=True)
if sys.argv[1]=='dev':
    for w in (40,120,300): go(f'find {w}',P(find=w),P(),240,180000000)
elif sys.argv[1]=='parts':
    w=float(sys.argv[2])
    for n,k in (('secure',S),('find',dict(find=w)),('squeeze',dict(close=40)),('all three',dict(find=w,close=40,**S))): go(n,P(**k),P(),500,181000000)
else: exec(sys.argv[2])
