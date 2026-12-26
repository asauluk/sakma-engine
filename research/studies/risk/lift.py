"""Lift the fog: the four measures (R1) and right and wrong guesses (R6). lift.py study.npz"""
import sys,numpy as np
z=np.load(sys.argv[1]);R,P,T=z['R'],z['P'].astype(np.float32)/65535,z['T'];g=R[:,0].astype(int);ng=g.max()+1;half=(g>=ng//2).astype(int) if ng>=1000 else np.zeros(len(g),int);rng=np.random.default_rng(0)
C=dict(ply=1,side=2,res=3,nm=4,A=6,evpi=9,rb=10,rA=11,rW=12,tA=13,tb=14,trb=15,H0=16,H1=17,hid=18,vis0=19,vis1=20,bits=21,khid=22,pk=23,mat=29,dev=30,sd=35,sc=36,scmax=37,isrb=44,down=45,cont=47);c={k:R[:,v] for k,v in C.items()}
stage=R[:,25].astype(int);S3=['early','middle','late'];PC=['empty','pawn','knight','bishop','rook','queen','king']
def boot(v,gg,B=1000):
    """mean with interval, whole games resampled"""
    u,ix=np.unique(gg,return_inverse=True);s=np.bincount(ix,v);n=np.bincount(ix);k=rng.integers(0,len(u),(B,len(u)));m=s[k].sum(1)/n[k].sum(1);return v.mean(),*np.quantile(m,[.025,.975])
F=lambda t:'%+.4f [%+.4f %+.4f]'%t
def halves(name,v,m=None):
    m=np.ones(len(v),bool) if m is None else m
    print('  %-46s'%name,' | '.join('half %d: %s n=%d'%(h+1,F(boot(v[m&(half==h)],g[m&(half==h)])),(m&(half==h)).sum()) for h in np.unique(half)))
nx=np.full(len(R),-1);key=g*2+(c['side']<0);last={}
for k in range(len(R)-1,-1,-1): nx[k]=last.get(key[k],-1);last[key[k]]=k
nextv=np.where(nx>=0,c['tb'][nx],c['res']);swing=nextv-c['tb'];surprise=c['tA']-c['rA'];err=c['rb']-c['rA']
print(ng,'games',len(R),'turns')
print('\n1 RECONNAISSANCE');m=c['cont']>0;y=c['H0']-c['H1'];print('  uncertainty before a move, bits: median %.1f; by stage'%np.median(c['H0']),[round(float(np.median(c['H0'][stage==s])),1) for s in range(3)])
halves('yield of a move, bits',y,m);qs=np.quantile(c['sc'][m],[.25,.5,.75,.9]);print('  bits on newly seen squares, quartiles',qs.round(2),'corr with yield %.3f'%np.corrcoef(c['sc'][m],y[m])[0,1])
top=m&(c['sc']>=qs[3]);halves('top tenth scouting moves: yield',y,top);halves('  their average value given up',err,top);halves('  other moves: value given up',err,m&~top);cap=R[:,31]>0;halves('  share that are captures',cap*1.,top);halves('  other moves',cap*1.,m&~top)
halves('  quiet scouting moves: surprise',surprise,top&~cap);halves('  quiet other moves: surprise',surprise,m&~top&~cap)
print('\n2 INFERENCE');hid=T>=0
for t in range(7):
    p=P[:,t][hid];y1=(T==t)[hid];gg=np.repeat(g,hid.sum(1));b=np.minimum((p*10).astype(int),9);ece=sum(abs(p[b==k].mean()-y1[b==k].mean())*(b==k).mean() for k in range(10) if (b==k).any())
    print('  %-7s predicted %.3f actual %.3f ECE %.4f |'%(PC[t],p.mean(),y1.mean(),ece),'says>right: '+' '.join('%.2f>%.2f'%(p[b==k].mean(),y1[b==k].mean()) for k in range(10) if (b==k).sum()>200))
print('  bits per hidden piece by stage',[round(float(c['bits'][(stage==s)&(c['bits']>=0)].mean()),2) for s in range(3)])
print('\n3 POSITIONAL AWARENESS (fog value v same search with fog lifted)');a=c['rb'];t=c['tb'];print('  correlation %.3f mean gap %.3f bias (fog - true) %+.3f'%(np.corrcoef(a,t)[0,1],abs(a-t).mean(),(a-t).mean()))
for n,m in [(S3[s],stage==s) for s in range(3)]: print('   %-7s corr %.3f gap %.3f bias %+.3f'%(n,np.corrcoef(a[m],t[m])[0,1],abs(a[m]-t[m]).mean(),(a[m]-t[m]).mean()),'| corr with result: fog %.3f true %.3f'%(np.corrcoef(a[m],c['res'][m])[0,1],np.corrcoef(t[m],c['res'][m])[0,1]))
bn=[-1,-.8,-.6,-.4,-.2,-.05,.05,.2,.4,.6,.8,1.01];print('  engine value > average result:',' '.join('%+.2f>%+.2f'%(a[m].mean(),c['res'][m].mean()) for l,h in zip(bn,bn[1:]) for m in [(a>=l)&(a<h)] if m.sum()>50))
print('\n4 RISK');halves('mean surprise (0 = pure luck)',surprise)
for s in range(3): halves('  '+S3[s],surprise,stage==s)
halves('  the move with best reference average',c['trb']-c['rb']);halves('  captures',surprise,cap);halves('  quiet moves',surprise,~cap)
halves('decision error',err);halves('hindsight regret',c['tb']-c['tA']);halves('promised average minus reference (winner\'s curse)',c['A']-c['rA']);halves('value of full sight',c['evpi'])
d=c['rA']-c['rW'];
for l,h in [(0,.02),(.02,.05),(.05,.1),(.1,.2),(.2,.4),(.4,3)]: halves('surprise when downside %.2f-%.2f'%(l,h),surprise,(d>=l)&(d<h))
halves('true value fell below the stated floor',(c['tA']<c['rW']-1e-6)*1.);q=(half==0);print('  first half: median value of full sight %.4f; 75th pct of favourite\'s downside %.4f'%(np.median(c['evpi'][q]),np.quantile(c['down'][q],.75)))
print('\n5 FOUR WAYS');m=(c['bits']>=0);good=np.zeros(len(R),bool);hb=np.minimum(c['hid']//3,5).astype(int)
for s in range(3):
    for k in range(6): w=(stage==s)&(hb==k)&m; good[w]=c['bits'][w]<=np.median(c['bits'][w]) if w.any() else False
for nm,w in [('all turns',m),('big moments',m&(abs(swing)>=.3))]: print('  %s: %d'%(nm,w.sum()),{('good' if a else 'bad')+' guess, '+('good' if b else 'bad')+' result':round(float(((good==a)&((swing>0)==b)&w).sum()/w.sum()),3) for a in (1,0) for b in (1,0)})
for nm,w in [('good guess',good),('bad guess',~good)]: halves(nm+': chance of a big fall',(swing<=-.3)*1.,m&w);halves(nm+': swing',swing,m&w)
halves('good guess: final result',c['res'],m&good);halves('bad guess: final result',c['res'],m&~good)
f=(swing<=-.3);dn=R[:,38]>0;hcap=dn&(R[:,41]>0)&(R[:,42]==0);print('  big falls %d; enemy replied with a capture %.2f; by a piece we could not see %.2f'%(f.sum(),(R[f,41]>0).mean(),hcap[f].mean()))
print('  who struck unseen > what it took:',sorted([(int(((R[:,38]==a)&(R[:,41]==b)&hcap&f).sum()),PC[a]+' took '+PC[b]) for a in range(1,7) for b in range(1,7)],reverse=True)[:10])
w=hcap&f;print('  chance the engine gave that piece on that square: median %.3f; share under 5%%: %.2f'%(np.median(R[w,43]),(R[w,43]<.05).mean()))
dec=[]
for kk in np.unique(key):
    ix=np.flatnonzero(key==kk)
    if c['res'][ix[0]]<0: dec.append(ix[np.argmin(swing[ix])])
dec=np.array(dec);cls=np.select([err[dec]>=.1,d[dec]>=.3,surprise[dec]<=-.2],['knew better move','took a known gamble','not foreseen by the guess'],'judged fine even on the true board');print('  lost games %d, their costliest turn:'%len(dec),{k:round(float((cls==k).mean()),3) for k in np.unique(cls)});print('   struck by an unseen piece %.2f:'%hcap[dec].mean(),sorted([(round(float(((R[dec,38]==a)&hcap[dec]).mean()),3),PC[a]) for a in range(1,7)],reverse=True),'| what was lost',sorted([(round(float((R[dec,41]==b).mean()),3),PC[b] if b else 'nothing') for b in range(0,7)],reverse=True))
print('\n6 BLIND SPOTS (piece, zone, stage): half 1 finds, half 2 confirms');sq=np.arange(64);rk,fl=sq//8,sq%8;zones={'our side centre':(rk<3)&(fl>1)&(fl<6),'our side wings':(rk<3)&((fl<2)|(fl>5)),'middle centre':(rk>2)&(rk<5)&(fl>1)&(fl<6),'middle wings':(rk>2)&(rk<5)&((fl<2)|(fl>5)),'their side centre':(rk>4)&(fl>1)&(fl<6),'their side wings':(rk>4)&((fl<2)|(fl>5))}
H=T>=0;found=[]
for t in range(1,7):
    for zn,zm in zones.items():
        for s in range(3):
            r=[]
            for h in np.unique(half):
                m=(stage==s)&(half==h);e=(H[m][:,zm]&(T[m][:,zm]==t)).sum(1).astype(float);p=(P[m][:,t][:,zm]*H[m][:,zm]).sum(1);r.append((boot(e-p,g[m],300),e.sum(),p.sum()))
            if len(r)==2:
                a,b=r
                if max(a[1],a[2])>=200 and a[0][1]*a[0][2]>0: found.append((abs(b[0][0]),PC[t],zn,S3[s],a[1]/a[2],b[1]/b[2],b[0][1]*b[0][2]>0 and b[0][0]*a[0][0]>0))
print('  found %d, confirmed %d'%(len(found),sum(x[6] for x in found)))
for x in sorted(found,reverse=True)[:16]: print('   %-7s %-18s %-7s actual/predicted %.2f then %.2f'%x[1:6],'confirmed' if x[6] else 'no')
