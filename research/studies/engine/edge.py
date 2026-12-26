"""E25 analysis on judged positions"""
import sys,numpy as np
R=np.concatenate([np.load(f'{sys.argv[1]}{k}.npy') for k in range(4)]); R=R[np.argsort(R[:,0]*1000+R[:,1])]
seed,y,me,w0,w1,pcs,files,lock,q,cu,ct,res=R.T; drop=np.where(me>0,w0-w1,w1-w0); ok=(w0>.05)&(w0<.95)
end=pcs<=6;op=y<24;opn=files>=2;clo=(lock>=2)&~opn
C={'opening':op,'middlegame':~op&~end,'endgame':end&~op,'open':opn,'closed':clo,'mixed':~opn&~clo,'queens on':q>0,'queens off':q==0,'both castled':(cu>0)&(ct>0),'only we castled':(cu>0)&(ct==0),'only they castled':(cu==0)&(ct>0),'neither castled':(cu==0)&(ct==0)}
pair=(seed//2).astype(int);U=np.unique(pair);H={'first':U[U%2==0],'second':U[U%2==1]};rg=np.random.default_rng(0)
def stats(ps,c):
    S=[]
    for p in ps:
        z=(pair==p)&ok;S.append([f(m) for k in(c,~c) for m in((z&k&(me==0)),(z&k&(me>0))) for f in(lambda m:drop[m].sum(),lambda m:m.sum())])
    S=np.array(S,float);e=lambda t:t[...,0]/t[...,1]-t[...,2]/t[...,3];ed=lambda t:(100*e(t[...,:4]),100*(e(t[...,:4])-e(t[...,4:])))
    B=S[rg.integers(0,len(S),(8000,len(S)))].sum(1);return ed(S.sum(0)),ed(B),S.sum(0)[3]+S.sum(0)[1]
print('positions',len(R),'judged',ok.sum(),'our score',np.mean([res[seed==s][0] for s in np.unique(seed)]),'loss per move: us %.2f them %.2f'%(100*drop[ok&(me>0)].mean(),100*drop[ok&(me==0)].mean()))
al={'first':.004,'second':.05}
for h,ps in H.items():
    print(h,'half')
    for n,c in C.items():
        (a,d),(ba,bd),N=stats(ps,c);qs=[al[h]/2,1-al[h]/2];ia,idd=np.nanquantile(ba,qs),np.nanquantile(bd,qs)
        print('  %-18s moves %5d edge %+.2f [%+.2f %+.2f] v elsewhere %+.2f [%+.2f %+.2f]'%(n,N,a,*ia,d,*idd),'STRENGTH' if ia[0]>0 and idd[0]>0 else 'WEAKNESS' if idd[1]<0 else '')
for side,wn in(('we',lambda s:w0[s]),('they',lambda s:1-w0[s])):
    for lo in(.75,.9):
        x=[]
        for s in np.unique(seed):
            z=np.where((seed==s)&(wn(slice(None))>=lo))[0]
            if len(z):x.append(res[z[0]] if side=='we' else 1-res[z[0]])
        print(side,'reach %d%%'%(100*lo),len(x),'games, then score %.2f'%np.mean(x))
