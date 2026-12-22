from cells import *
R0,P0,T0=load('study.npz');R1,P1,T1=load('study_new.npz')
for n,R in (('old',R0),('repaired',R1)):
    g=R[:,0].astype(int);print(n,'surprise %+.4f [%+.4f %+.4f]'%ci(R[:,13]-R[:,11],g),'| fell below stated floor %.3f [%.3f %.3f]'%ci((R[:,13]<R[:,12]-1e-6)*1.,g),'| value gap to clear sight %.3f'%abs(R[:,10]-R[:,14]).mean(),'| regret %.4f'%(R[:,14]-R[:,13]).mean(),'|',moments(R))
    for s in range(3): m=R[:,25]==s;print('   ',S3[s],'%+.4f [%+.4f %+.4f]'%ci(R[m,13]-R[m,11],g[m]))
r=np.random.default_rng(0);B=[]
A=[bygame(R[:,13]-R[:,11],R[:,0].astype(int)) for R in (R0,R1)]
for _ in range(4000): B.append(np.subtract(*[(s[k].sum()/n[k].sum()) for s,n in reversed(A) for k in [r.integers(0,len(s),len(s))]]))
print('repaired minus old surprise %+.4f [%+.4f %+.4f]'%(np.mean(B),*np.quantile(B,[.025,.975])))
c0,c1=cells(R0,P0,T0),cells(R1,P1,T1)
for k in sorted(c0,key=lambda k:-abs(c0[k][0]))[:12]: print('  ',k,'actual/predicted old %.2f repaired %.2f'%(c0[k][3]/c0[k][4],c1[k][3]/c1[k][4]))
