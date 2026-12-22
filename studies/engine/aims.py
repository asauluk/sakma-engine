# E13: switching aims, closing weak points, and both, against the opening rule alone; then switching against all aims at once
import sys; from fog import *
load_net(NETS+'/net1.npz',0);P=lambda **a:player('learned',samples=12,depth=1,dev=40,**a);ALL=dict(cb=60,cl=60,ln=20,find=40,close=40)
A={'switching':(P(switch=1,**ALL),P()),'weak points':(P(loose=5),P()),'switching + weak points':(P(switch=1,loose=5,**ALL),P()),'switching v all at once':(P(switch=1,**ALL),P(**ALL))}
if __name__=='__main__':
    for n,(a,b) in A.items(): print('%-26s %.3f [%.3f %.3f]'%(n,*score(match(a,b,1000,seed=183000000,rand_plies=2))[:3]),flush=True)
