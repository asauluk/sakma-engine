"""gen.py name seed games A.kind A.net B.kind B.net -> /tmp/data_name.npz ; both sides recorded"""
import sys; from fog import *
name,seed,games,ka,na,kb,nb=sys.argv[1:8]; NETF=sys.argv[8:]
for s,p in enumerate(NETF): load_net(p,s)
# mix styles so the network does not learn just one way of playing
S=[NORMAL,SACRIFICE,(1.,8.,2.,3.),(1.2,3.,3.,15.)]
XS,YS=[],[]; per=int(games)//8
for k in range(8):
    a=player(ka,int(na),6,1,style=S[k%4],open_temp=.08,temp=.01); b=player(kb,int(nb),6,1,style=S[(k*3+1)%4],open_temp=.08,temp=.01)
    o,X,Y=match(a,b,per,seed=int(seed)+k*100000,rec=.5,cap=per*60,rand_plies=k%3*2); XS.append(X);YS.append(Y)
X=np.concatenate(XS);Y=np.concatenate(YS); np.savez(f'/tmp/data_{name}.npz',X=X,Y=Y); print(name,X.shape)
