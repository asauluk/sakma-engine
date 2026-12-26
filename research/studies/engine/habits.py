"""E4: learn one opponent's habit, then let the opponent change it. habits.py net.npz"""
import sys,subprocess,time; from fog import *
net=sys.argv[1]; load_net(net,0); H=.06; me=lambda k=0: player('learned',net=k,samples=16,depth=1); op=lambda h: player('learned',samples=16,depth=1,habit=h)
t=time.time(); X=[];Y=[]
for k in range(3):
    o,x,y=match(player('learned',samples=6,depth=1,open_temp=.08),player('learned',samples=6,depth=1,habit=H,open_temp=.08),500,seed=20000000+k*10000,rec=1,cap=22000,who=1);X.append(x);Y.append(y)
np.savez('/tmp/data_habit.npz',X=np.concatenate(X),Y=np.concatenate(Y)); print('games',time.time()-t,sum(map(len,X)),flush=True)
print(subprocess.run([sys.executable,'train.py','/tmp/net_habit.npz',net,'4','8e-4','/tmp/data_habit.npz'],capture_output=True,text=True).stdout,flush=True); load_net('/tmp/net_habit.npz',1)
R={}
for hn,h in (('A right wing',H),('B left wing',-H)):
    for nn,k in (('general',0),('studied A',1)):
        o=match(me(k),op(h),800,seed=21000000);R[hn,nn]=(o[:,0]+1)/2;print(hn,nn,'%.3f [%.3f %.3f]'%score(o)[:3],flush=True)
    d=(R[hn,'studied A']-R[hn,'general']).reshape(-1,2).mean(1);b=d[np.random.default_rng(0).integers(0,len(d),(4000,len(d)))].mean(1);print(hn,'studying A changes the score by %.3f [%.3f %.3f]'%(d.mean(),*np.quantile(b,[.025,.975])),flush=True)
