import sys;from fogr import *
r=np.random.default_rng(0);s=sys.argv[1]
for fam in map(int,sys.argv[2:]):
    o=np.load(f'res/fam{fam}_{s}.npy');y=((o[:,0]+1)/2).reshape(-1,2).mean(1);code=o[::2,43];assert (o[::2,43]==o[1::2,43]).all();k=FAM0[fam+1]-FAM0[fam];D_=np.stack([(code//3**j)%3 for j in range(k)],1)
    print(FAMS[fam],'overall %.3f'%y.mean(),'all neutral %.3f'%y[(D_==1).all(1)].mean())
    # regression with one bold and one cautious effect per level; interval by resampling game pairs
    X=np.column_stack([np.ones(len(y))]+[D_[:,j]==v for j in range(k) for v in (0,2)]).astype(float);b=np.linalg.lstsq(X,y,rcond=None)[0]
    B=np.array([np.linalg.lstsq(X[q],y[q],rcond=None)[0] for q in (r.integers(0,len(y),len(y)) for _ in range(1000))]);lo,hi=np.quantile(B,[.025,.975],0);tn=o[:,30+FAM0[fam]:30+FAM0[fam+1]];sh=tn.sum(0)/tn.sum()
    for j in range(k): print('  %-13s %4.0f%% of turns | bold %+.3f [%+.3f %+.3f]%s | cautious %+.3f [%+.3f %+.3f]%s'%(LEV[FAM0[fam]+j],100*sh[j],b[1+2*j],lo[1+2*j],hi[1+2*j],' LEAD' if lo[1+2*j]>0 else '',b[2+2*j],lo[2+2*j],hi[2+2*j],' LEAD' if lo[2+2*j]>0 else ''))
