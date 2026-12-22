"""usage: python3 -I analyse.py OUTDIR"""
import sys,glob,numpy as np,pandas as pd
from concurrent.futures import ThreadPoolExecutor
COLS='gid side move elo opp base res ev0 ev1 ev6 ev12 legK legQ act own oppst eown eopp down dopp queens minor ominor mat incheck cap clk nchk'.split()
CC='gid victim move elo kind checker line gain res'.split()
def ld(f):
    z=np.load(f); return z['r'].astype(np.int32),z['c'],int(z['n'])
with ThreadPoolExecutor(4) as P: L=list(P.map(ld,sorted(glob.glob(sys.argv[1]+'/*.npz'))))
d=pd.DataFrame(np.concatenate([a for a,_,_ in L]),columns=COLS); c=pd.DataFrame(np.concatenate([a for _,a,_ in L]),columns=CC)
for k in COLS[1:]: d[k]=d[k].astype(np.int32 if k in('elo','opp','base','clk') else np.int16)
print('games parsed',sum(n for *_,n in L),'game ids with rows',d.gid.nunique(),'rows',len(d),'checks on home king',len(c)); del L
d['y']=d.res/2-1/(1+10**((d.opp-d.elo)/400)); d['band']=pd.cut(d.elo,[0,1200,1500,1800,2100,4000],labels=False)
d['evb']=np.floor_divide(d.ev0+25,50); d['crash']=(d.ev12<=d.ev0-200).astype(float); d['loss']=(d.ev0-d.ev1).clip(0,400).astype(float)
d['centre']=np.where((d.eown==1)&(d.eopp==1),0,np.where((d.eown==0)&(d.eopp==0),2,1))
d['devlag']=d.ominor-d.minor
d=d[(d.ev0.abs()<=300)&(d.incheck==0)]
KEY=['side','move','band','evb','oppst']
def diff(x,t,out,key=KEY,by=None):
    """treated-weighted within-cell difference, normal 95% interval"""
    x=x.assign(t=t.astype(int),o=x[out].astype(float)); res=[]
    g=x.groupby(([by] if by else [])+[k for k in key if k!=by]+['t'],observed=True)['o'].agg(['sum','count',lambda v:(v**2).sum()] if False else ['mean','count','var']).unstack('t').dropna(subset=[('count',0),('count',1)])
    g=g[(g[('count',0)]>1)&(g[('count',1)]>1)]
    def f(h):
        w=h[('count',1)]; W=w.sum(); D=(w*(h[('mean',1)]-h[('mean',0)])).sum()/W
        se=np.sqrt((w**2*(h[('var',1)]/w+h[('var',0)]/h[('count',0)])).sum())/W
        return f'{100*D:+6.2f} [{100*(D-1.96*se):+.2f},{100*(D+1.96*se):+.2f}] n1={int(W)} n0={int(h[("count",0)].sum())}'
    if by is None: return f(g)
    return '\n'.join(f'   {by}={k}: {f(h)}' for k,h in g.groupby(level=0))
print('\n== timing of castling (first castle, share of game-sides alive at that move)')
e=d[(d.own==0)]; 
print((d[d.act>0].groupby(['band','move']).size()/d.groupby(['band','move']).size()).unstack(0).round(3).to_string())
can=d[(d.own==0)&((d.legK==1)|(d.legQ==1))&(d.move<=16)]
T=can.act>0
print('\n== A. castle now vs wait: final score (points per 100 games, rating-adjusted)'); print(diff(can,T,'y')); print(diff(can,T,'y',by='move')); print(diff(can,T,'y',by='band'))
print(' crash within 6 moves (pct pts)'); print(diff(can,T,'crash')); print(' cp loss of the move x100'); print(diff(can,T,'loss'))
s=can[can.loss<=20]; Ts=s.act>0
print('\n== A2. both moves sound by Stockfish (loss<=20cp)'); print('share sound: castle',(can[T].loss<=20).mean().round(3),'wait',(can[~T].loss<=20).mean().round(3))
print(diff(s,Ts,'y')); 
for b in ['move','band','centre','oppst','devlag','queens','cap']: print(diff(s,Ts,'y',by=b))
print(' by eval before (evb, 50cp bins)'); print(diff(s,Ts,'y',by='evb'))
q=can[can.cap==0]; print('\n quiet waits only, all'); print(diff(q,q.act>0,'y'))
print('\n mean cp loss of castling by move / centre'); print(can[T].groupby(['move','centre']).loss.mean().unstack().round(1).to_string()); print(can[~T].groupby(['move','centre']).loss.mean().unstack().round(1).to_string())
print('\n== side: K vs Q castle when both legal, sound'); b2=can[T&(can.legK==1)&(can.legQ==1)]; print(diff(b2,b2.act==2,'y'))
print('\n== B. move 7 rule: king still home with rights (t=1) vs castled, same eval, rating, opp state')
u=d[d.own.isin([0,1,2])]; U=u.own==0
for o in ['y','crash']:
    print(o); print(diff(u,U,o,by='move'))
l=d[d.own!=0]; print('lost rights vs castled, y'); print(diff(l,l.own==3,'y',by='move'))
v=u[(u.move>=8)&(u.move<=12)]; V=v.own==0
print('\n moves 8-12, what it depends on')
for o in ['y','crash']:
    for b in ['centre','queens','oppst','devlag','band','side']: print(o); print(diff(v,V,o,by=b))
print('\n raw eval gap (cp), uncastled minus castled, not matched on eval'); 
k2=['side','band','oppst']; print(diff(u.assign(e=u.ev0/100.),U,'e',key=k2,by='move'))
print(' matched also on material and minor development'); print(diff(u.assign(e=u.ev0/100.),U,'e',key=k2+['mat','minor','ominor'],by='move'))
print('\n== C. reading the opponent: where does an uncastled king end up?')
fin=d[d.act>0].groupby(['gid','side']).act.first(); a=d[(d.own==0)].set_index(['gid','side']); a=a.assign(f=fin.reindex(a.index).fillna(0).values)
print(a.groupby(['move','f']).size().unstack().pipe(lambda x:x.div(x.sum(1),axis=0)).round(3).to_string(), '\n(0 never by move 20 or game over, 1 king side, 2 queen side)')
print('\n== D. checks on a king still at home, move<=18'); c=c[(c.move<=18)]
nm={0:'knight',1:'diagonal a4-e8 side',2:'diagonal h5-e8 side',3:'e-file',4:'back rank'}; KN='.PNBRQK'
c['ln']=c.line.map(nm); c['big']=c.gain>=150; c['pc']=c.kind.map(lambda k:KN[k])
print(c.groupby('ln').agg(n=('big','size'),big=('big','mean'),victim_score=('res',lambda v:v.mean()/2)).assign(share=lambda x:x.n/x.n.sum()).round(3).to_string())
print(c.groupby(['victim','ln']).size().unstack(0).pipe(lambda x:x/x.sum()).round(3).to_string())
bg=c[c.big]; print('after a blunder of 1.5+, share:'); print((bg.groupby(['ln','pc']).size()/len(bg)).sort_values(ascending=False).head(12).round(3).to_string())
print((c.groupby(['ln','pc']).size()/len(c)).sort_values(ascending=False).head(12).round(3).to_string())
