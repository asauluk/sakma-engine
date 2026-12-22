import numpy as np,sys
D=[np.load(p) for p in sys.argv[1:]]
def boot(v,g,R=2000):
    u,i=np.unique(g,return_inverse=True);s=np.bincount(i,v);c=np.bincount(i);j=np.random.default_rng(0).integers(0,len(u),(R,len(u)));b=s[j].sum(1)/c[j].sum(1);return '%.3f [%.3f %.3f]'%(v.mean(),*np.quantile(b,[.025,.975]))
bk=lambda p:np.digitize(p,[10,20,30,40,60]); names=['moves 1-5','6-10','11-15','16-20','21-30','31+']
G=[];
for a in (0,1): # baseline built from the other half of the games
    T,E=D[1-a]['A'],D[a]['A'];F=np.full((2,6,64),.05)
    np.add.at(F,((T[:,2]>0).astype(int),bk(T[:,1]),T[:,3].astype(int)),1)
    vis=np.unpackbits(E[:,6:14].astype(np.uint8),axis=1).astype(bool);P=np.where(vis,0,F[(E[:,2]>0).astype(int),bk(E[:,1])]);k=E[:,3].astype(int);r=np.arange(len(E));P/=P.sum(1,keepdims=True)
    G.append(np.c_[E[:,0],E[:,1],E[:,4],np.log2(P[r,k]),E[:,5],P.argmax(1)==k,(~vis).sum(1)])
G=np.concatenate(G);print('hidden-king positions',len(G),'| network better than usual king squares by bits:',boot(G[:,2]-G[:,3],G[:,0]))
for b in range(6):
    m=bk(G[:,1])==b;print('  %-10s network: true square gets %2.0f%% (typical), top guess right %2.0f%% | usual squares: %2.0f%%, %2.0f%% | hidden squares %.0f | n %d'%(names[b],100*2**np.median(G[m,2]),100*G[m,4].mean(),100*2**np.median(G[m,3]),100*G[m,5].mean(),G[m,6].mean(),m.sum()))
R=np.concatenate([d['R'] for d in D]);g=R[:,0];th=R[:,2]==1;seen=R[:,3]==1;vr=R[:,5]==1;dx=R[:,6]
print('information about the hidden king from the reply, beyond direct sight (bits)');
for n,m in (('ordinary moves',~th),('provocations',th),('provocation, enemy sees the attacker',th&seen),('provocation, enemy does not see it',th&~seen),('provocation, we see the reply',th&vr),('provocation, we do not see it',th&~vr),('ordinary, we see the reply',~th&vr),('ordinary, we do not see it',~th&~vr)): print('  %-38s'%n,boot(dx[m],g[m]),m.sum())
# same move number mix
w=np.zeros(len(R));B=bk(R[:,1]);
d=[];u=np.unique(g);rng=np.random.default_rng(0)
def diff(I): 
    t=0;n=0
    for b in range(6):
        a=I&(B==b);x,y=dx[a&th],dx[a&~th]
        if len(x)and len(y): t+=len(x)*(x.mean()-y.mean());n+=len(x)
    return t/n
full=diff(np.ones(len(R),bool));ix={q:np.where(g==q)[0] for q in u};bs=[]
R0=(dx,B,th)
for _ in range(400):
    j=np.concatenate([ix[q] for q in rng.choice(u,len(u))]);dx,B,th=R0[0][j],R0[1][j],R0[2][j];bs.append(diff(np.ones(len(j),bool)))
print('provocation minus ordinary, matched on move number: %.3f [%.3f %.3f]'%(full,*np.quantile(bs,[.025,.975])))
