"""Which counters go with winning beyond the existing score? Rules in STEP2.md.
python learn.py fake SNAP.npz [SIZE]   invented results only (results in the file are thrown away): checks for false passes and for planted effects
python learn.py real SNAP.npz          practice games. Not run until the crosswalk was reviewed"""
import sys,numpy as np
# +1 or -1: the way Sun Tzu says it should point. 0: two-way test, because 7.36 (leave an outlet) and the squeeze point opposite ways.
SIGN=dict(safemoves=1,cutoff_own=-1,exits_open=0,king_castled=1,king_openfiles=-1,king_ringhits=-1,develop=1,loose_own=-1,cover=1,stranded=-1,stretched=-1,crowd_king=1,key_centre=1,key_files=1,forcing=1,crowd_fights=1,twofront=1,switch=1,bait_paid=1,poisoned=-1,oneway=-1,trades=1,taken=1,hidden_men=1,hidden_king=1,unseen=1,scout=1,doubt_men=-1,doubt_king=-1)
sig=lambda x:1/(1+np.exp(-x))
def fit(X,y,l2=1.,w=None):
    w=np.zeros(X.shape[1]) if w is None else w.copy()
    for _ in range(12):
        p=sig(X@w);g=X.T@(p-y)+l2*w;H=(X*(p*(1-p))[:,None]).T@X+l2*np.eye(len(w));d=np.linalg.solve(H,g);w-=d
        if np.abs(d).max()<1e-6:break
    return w
def loss(X,w,y):p=np.clip(sig(X@w),1e-9,1-1e-9);return -(y*np.log(p)+(1-y)*np.log(1-p))
def base(D):
    """What we already know: the score (in 20 steps, so any shape is allowed), its interaction with rating, material, ratings, clock, check."""
    n=len(D['ply'])
    if 'eval' in D:
        e=D['eval'];q=np.searchsorted(D['_edges'] if '_edges' in D else np.unique(np.quantile(e,np.linspace(0,1,21)[1:-1])),e);c=[np.eye(q.max()+1)[q],np.tanh(e/3)[:,None],(np.tanh(e/3)*(D['elo']-1600)/400)[:,None]]+[D[k][:,None]/s for k,s in(('material',3),('elodiff',200),('clock',.2),('check',.2))]
    else:
        c=[np.ones((n,1))]+[D[k][:,None]/s for k,s in(('material',4),('mobility',10),('king_ringhits',1))]+[np.tanh(D['material']/4)[:,None]]+[(D['style']==s)[:,None]*(D['material']/4)[:,None] for s in range(4)]
    if '_with' in D:c.append(D['_with'])
    return np.hstack(c)
def study(D,y,names,folds=5,boot=400,seed=0):
    """Out-of-fold gain in log loss (bits per 1000 games) from adding one counter at a time; whole games stay in one fold."""
    r=np.random.default_rng(seed);game=D['game'].astype(int);f=r.integers(folds,size=game.max()+1)[game];G=np.zeros((len(names),len(y)));B=np.zeros((len(names),2));eff=np.zeros(len(names))
    for a,ply in enumerate(np.unique(D['ply'])):
        I=np.where(D['ply']==ply)[0];X=base({k:v if k=='_edges' else v[I] for k,v in D.items()});Y=y[I];F=f[I];w0=fit(X,Y);l0=np.zeros(len(I));W=[]
        for k in range(folds):t=F!=k;w=fit(X[t],Y[t],w=w0);W.append(w);l0[~t]=loss(X[~t],w,Y[~t])
        p=sig(X@w0)
        for j,nm in enumerate(names):
            x=D[nm][I];z=np.clip((x-x.mean())/max(x.std(),1e-9),-4,4);Z=np.c_[X,z]
            for k in range(folds):t=F!=k;w=fit(Z[t],Y[t],w=np.r_[W[k],0]);G[j,I[~t]]=(l0[~t]-loss(Z[~t],w,Y[~t]))/np.log(2)
            b=fit(Z,Y,w=np.r_[w0,0])[-1];B[j,a]=b;eff[j]+=50*b*(p*(1-p)).mean()/len(np.unique(D["ply"]))
    n=game.max()+1;c=np.bincount(game,minlength=n);S=np.array([np.bincount(game,g,minlength=n)/np.maximum(c,1) for g in G])[:,c>0];m=S.mean(1)*1000
    s=S.std(1)/np.sqrt(S.shape[1])*1000;return m,s,B,eff
def table(D,y,names,quiet=False):
    from statistics import NormalDist
    m,s,B,eff=study(D,y,names);z=NormalDist().inv_cdf(1-.025/len(names));out=[]
    for j,k in enumerate(names):
        same=np.sign(B[j,0])==np.sign(B[j,1]);clear=m[j]-z*s[j]>0;ok=clear and same and (SIGN[k]==0 or np.sign(B[j,0])==SIGN[k]) and abs(eff[j])>=.5
        out.append((k,m[j],m[j]-z*s[j],m[j]+z*s[j],eff[j],'PASS' if ok else 'against Sun Tzu' if clear and same and SIGN[k] and np.sign(B[j,0])==-SIGN[k] and abs(eff[j])>=.5 else '-'))
    if not quiet:
        for r in sorted(out,key=lambda r:-r[1]):print('%-15s gain %6.2f [%6.2f %6.2f] bits/1000 games  effect %+5.2f points/100 games per step  %s'%r)
    return out
def joint(D,y,passed):
    """Is a counter only standing in for another? Test each one again with all the other passing counters already known."""
    keep=[]
    for k in passed:
        o=[q for q in passed if q!=k];E=dict(D)
        if o:E['_with']=np.stack([(D[q]-D[q].mean())/D[q].std() for q in o],1)
        if table(E,y,[k],True)[0][5]=='PASS':keep.append(k)
    return keep
def sealed(P,yp,S,ys,names,boot=4000):
    """Everything (score bands, scaling, weights) is fixed on practice games P; the sealed games S are only scored. Holm-corrected 95%."""
    from statistics import NormalDist
    P=dict(P);S=dict(S);N=len(yp);J={k:np.r_[P[k],S[k]] for k in P}
    if 'eval' in P:J['_edges']=np.unique(np.quantile(P['eval'],np.linspace(0,1,21)[1:-1]))
    game=S['game'].astype(int);n=game.max()+1;c=np.bincount(game,minlength=n);G={k:np.zeros(len(ys)) for k in names};G['all together']=np.zeros(len(ys));E={k:[] for k in G}
    for ply in (24,40):
        I=np.where(J['ply']==ply)[0];X=base({k:v if k=='_edges' else v[I] for k,v in J.items()});tr=I<N;te=I[~tr]-N;Y=yp[I[tr]];w0=fit(X[tr],Y);l0=loss(X[~tr],w0,ys[te]);p=sig(X[~tr]@w0);Z={}
        for k in names:x=J[k][I];Z[k]=np.clip((x-x[tr].mean())/x[tr].std(),-4,4)
        for k in G:
            z=np.c_[X,Z[k]] if k in Z else np.c_[tuple([X]+list(Z.values()))];w=fit(z[tr],Y,w=np.r_[w0,np.zeros(z.shape[1]-X.shape[1])]);G[k][te]=(l0-loss(z[~tr],w,ys[te]))/np.log(2)
            if k in Z: # size and direction measured afresh on the sealed games
                E[k].append((w[-1],50*fit(z[~tr],ys[te],w=w)[-1]*(p*(1-p)).mean()))
    R=[]
    for k in G:
        g=(np.bincount(game,G[k],minlength=n)/np.maximum(c,1))[c>0];m=g.mean()*1000;R.append([k,m,g.std()/np.sqrt(len(g))*1000])
    T=sorted([q for q in R if q[0] in names],key=lambda q:-q[1]/q[2]);alive=True
    for i,(k,m,s) in enumerate(T):
        z=NormalDist().inv_cdf(1-.025/(len(T)-i));same=all(np.sign(a)==np.sign(b) for a,b in E[k]);alive=alive and m-z*s>0;print('%-15s gain %6.2f [%6.2f %6.2f] bits/1000 games  points per step: move 12 %+.2f, move 20 %+.2f  %s'%(k,m,m-z*s,m+z*s,E[k][0][1],E[k][1][1],'CONFIRMED' if alive and same else 'not confirmed'))
    k,m,s=R[-1];print('%-15s gain %6.2f [%6.2f %6.2f]'%(k,m,m-1.96*s,m+1.96*s))
def read(f):z=np.load(f);D={k:c.astype(float) for k,c in zip(z['keys'],z['X'].T)};return D,D.pop('res')
if __name__=='__main__':
    if sys.argv[1]=='sealed': # learn.py sealed PRACTICE_SNAP SEALED_SNAP counter,counter,...
        P,yp=read(sys.argv[2]);S,ys=read(sys.argv[3]);sealed(P,yp,S,ys,sys.argv[4].split(','));sys.exit()
    mode,z=sys.argv[1],np.load(sys.argv[2]);D={k:c.astype(float) for k,c in zip(z['keys'],z['X'].T)};y=D.pop('res');names=[k for k in SIGN if k in D and not('eval' not in D and k=='king_ringhits')]
    names=[k for k in names if (D[k]!=0).mean()>=.05] # nearly constant counters cannot be judged
    if mode=='fake':
        del y;r=np.random.default_rng(int(sys.argv[4]) if len(sys.argv)>4 else 1);size=float(sys.argv[3]) if len(sys.argv)>3 else 0;g=D['game'].astype(int);u=r.random(g.max()+1)[g]
        lat=.45*D['eval'] if 'eval' in D else .25*D['material'] # each moment gets its own invented result, so past moments leak nothing
        planted=['crowd_king','twofront','safemoves'] if size else []
        for k in planted:x=D[k];lat+=SIGN[k]*size*(x-x.mean())/x.std()
        y=(u<sig(lat)).astype(float);print('planted:',planted,'size',size,'about %.1f points per step'%(50*size*(sig(lat)*(1-sig(lat))).mean()));o=table(D,y,names)
        ps=[r[0] for r in o if r[5]=='PASS'];print('passes:',ps,'on their own feet:',joint(D,y,ps),'| against:',[r[0] for r in o if r[5]=='against Sun Tzu'])
    elif mode=='real':o=table(D,y,names);ps=[r[0] for r in o if r[5]=='PASS'];print('on their own feet:',joint(D,y,ps))
