import os;os.environ.setdefault('FOG_SO','/tmp/fog_alarm.so')
from fog import *
L.watch.restype=C.c_long
P0=os.path.dirname(os.path.abspath(__file__))+'/../../../engine/nets/'
load_net(P0+'net1.npz',0);load_net(P0+'net2.npz',1)
def E(net=1,**k):
    k={**dict(samples=16,depth=1,dev=40.),**k};return player(k.pop('kind','learned'),net=net,**k)
def watch(a,b,games,seed,threads=4):
    cap=games*150;R=np.zeros((cap,12),np.float32);o=np.zeros((games,2),np.int32)
    n=L.watch(f(a),f(b),games,C.c_long(seed),threads,f(R),C.c_long(cap),i(o));assert n<cap;R=R[:n];return R[np.lexsort((R[:,1],R[:,0]))],o
OBS={'new':E(1),'old':E(0,dev=0.)}
CASES={ # name: observer net, opponent, games, seed
 'cal_new':(1,E(1),1000,400_000_000),'cal_old':(0,E(0,dev=0.),1000,401_000_000),
 'known_new':(1,E(1),1000,402_000_000),'known_old':(0,E(0,dev=0.),1000,403_000_000),
 'PAST old v castling':(0,E(0),600,404_000_000),
 'no move 7 rule':(1,E(1,dev=0.),600,405_000_000),'right wing':(1,E(1,habit=.06),600,406_000_000),'left wing':(1,E(1,habit=-.06),600,407_000_000),
 'squeeze':(1,E(1,squeeze=40.,expose=30.),600,408_000_000),'three ahead':(1,E(1,depth=3,keep=8.),600,409_000_000),'sacrifice first':(1,E(1,style=SACRIFICE),600,410_000_000),
 'random guesser':(1,E(kind='uniform'),600,411_000_000),'32 boards (harmless)':(1,E(1,samples=32),600,412_000_000)}
def observer(net): return E(net)   # the observer itself plays the same way in every case
