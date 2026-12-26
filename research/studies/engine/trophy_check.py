# trophy rule against a separate Python count: what is in hand, which drops are offered, and nothing lost or invented
import random; from fog import *
L.set_trophy(1,None);random.seed(3);buf=np.zeros(256,np.int32);n=dr=bad=0
for g in range(400):
    L.g_new();hand={1:[0,0],-1:[0,0]}
    for k in range(150):
        if L.g_over():break
        b=np.zeros(64,np.int32);L.g_board(i(b));s=L.g_stm();c=L.g_moves(i(buf));mv=[(int(x)&63,int(x)>>6&63,int(x)>>12) for x in buf[:c]]
        drops=sorted(x for x in mv if x[0]==x[1]);want=sorted((q,q,p) for z,p in((0,4),(1,3)) if hand[s][z] for q in range(64) if b[q]==0)
        n+=1;bad+=drops!=want and c<250;j=random.randrange(c);f,t,p=mv[j]
        if f==t:hand[s][p==3]-=1;dr+=1
        elif abs(b[t]) in(3,4):hand[s][int(abs(b[t])==3)]+=1
        L.g_play(j)
        if f==t:
            a=np.zeros(64,np.int32);L.g_board(i(a));bad+=a[t]!=p*s or (a!=b).sum()!=1
print(n,'positions,',dr,'drops,',bad,'mismatches')
