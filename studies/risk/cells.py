"""Blind-spot cells (piece, zone, stage), surprise and lost-game causes for one recorded set. Shared by R8 and R11."""
import numpy as np
PC=['empty','pawn','knight','bishop','rook','queen','king'];S3=['early','middle','late'];sq=np.arange(64);rk,fl=sq//8,sq%8;C4=(fl>1)&(fl<6)
Z={'our side centre':(rk<3)&C4,'our side wings':(rk<3)&~C4,'middle centre':(rk>2)&(rk<5)&C4,'middle wings':(rk>2)&(rk<5)&~C4,'their side centre':(rk>4)&C4,'their side wings':(rk>4)&~C4}
def load(p): z=np.load(p);return z['R'],z['P'].astype(np.float32)/65535,z['T']
def bygame(v,g): u,ix=np.unique(g,return_inverse=True);return np.bincount(ix,v),np.bincount(ix)
def ci(v,g,rng=None,B=1000): rng=rng or np.random.default_rng(0);s,n=bygame(v,g);k=rng.integers(0,len(s),(B,len(s)));m=s[k].sum(1)/n[k].sum(1);return v.mean(),*np.quantile(m,[.025,.975])
def cells(R,P,T,sel=None):
    sel=np.ones(len(R),bool) if sel is None else sel;out={};H=T>=0;st=R[:,25].astype(int)
    for t in range(1,7):
        for zn,zm in Z.items():
            for s in range(3):
                m=sel&(st==s);e=(H[m][:,zm]&(T[m][:,zm]==t)).sum(1).astype(float);p=(P[m][:,t][:,zm]*H[m][:,zm]).sum(1);out[PC[t],zn,S3[s]]=(*ci(e-p,R[m,0].astype(int),B=300),e.sum(),p.sum())
    return out
def moments(R):
    """swing of the true value to our next turn, decision error, downside, and each lost game's costliest turn"""
    key=R[:,0]*2+(R[:,2]<0);nx=np.full(len(R),-1);last={}
    for k in range(len(R)-1,-1,-1): nx[k]=last.get(key[k],-1);last[key[k]]=k
    sw=np.where(nx>=0,R[nx,14],R[:,3])-R[:,14];err=R[:,10]-R[:,11];d=R[:,11]-R[:,12];dec=[]
    for kk in np.unique(key):
        ix=np.flatnonzero(key==kk)
        if R[ix[0],3]<0: dec.append(ix[np.argmin(sw[ix])])
    dec=np.array(dec);cls=np.select([err[dec]>=.1,d[dec]>=.3,(R[dec,13]-R[dec,11])<=-.2],['knew better','known gamble','not foreseen'],'fine even on the true board');uns=(R[dec,41]>0)&(R[dec,42]==0)
    return {'lost games':len(dec),**{k:round(float((cls==k).mean()),3) for k in np.unique(cls)},'struck by unseen piece':round(float(uns.mean()),3),'queen lost':round(float((R[dec,41]==5).mean()),3)}
