"""Ratings from saved games, see RATINGS_RULES.md. Writes RATINGS.md. rate.py"""
import json,math,os,collections,numpy as np
D=os.path.dirname(os.path.abspath(__file__))+'/games/'; rg=np.random.default_rng(0)
J=lambda f:[json.loads(l) for l in open(D+f)] if os.path.exists(D+f) else []
E=lambda d:1/(1+10**(-d/400))
def fit(G,fixed,it=60): # G: (a,b,score of a). Maximum likelihood by coordinate steps; a tiny pull to 1500 keeps 100% scores finite
    names={x for g in G for x in g[:2]}-set(fixed); R={**fixed,**{n:1500. for n in names}}
    T=collections.defaultdict(lambda:[0,0.])
    for a,b,s in G: T[a,b][0]+=1;T[a,b][1]+=s
    for _ in range(it):
        for n in names:
            g=h=0.
            for (a,b),(c,s) in T.items():
                if n not in(a,b): continue
                d=R[a]-R[b]; p=E(d); g+=(s-c*p)*(1 if n==a else -1); h+=c*p*(1-p)
            R[n]+=max(-200,min(200,(g-(R[n]-1500)*1e-5)/(h*math.log(10)/400+1e-5)))
    return {n:R[n] for n in names}
def boot(P,fixed,n=300): # P: list of pairs of games
    r=[fit([g for k in rg.integers(0,len(P),len(P)) for g in P[k]],fixed,25) for _ in range(n)]
    return {k:np.quantile([x[k] for x in r if k in x],[.025,.975]) for k in r[0]}
# Lichess-style Glicko-2: constants from scalachess (tau .75, first-move advantage 11.782457), start 1500/500/.09, deviation kept in 45 to 500
Q=173.7178
def g2(r,rd,v,ro,rdo,s,tau=.75):
    mu,ph,mo,po=(r-1500)/Q,rd/Q,(ro-1500)/Q,rdo/Q; g=1/math.sqrt(1+3*po*po/math.pi**2); e=1/(1+math.exp(-g*(mu-mo))); V=1/(g*g*e*(1-e)); d=V*g*(s-e); a=math.log(v*v)
    f=lambda x:math.exp(x)*(d*d-ph*ph-V-math.exp(x))/(2*(ph*ph+V+math.exp(x))**2)-(x-a)/tau**2
    A=a
    if d*d>ph*ph+V:B=math.log(d*d-ph*ph-V)
    else:
        k=1
        while f(a-k*tau)<0:k+=1
        B=a-k*tau
    fA,fB=f(A),f(B)
    while abs(B-A)>1e-6:
        c=A+(A-B)*fA/(fB-fA);fc=f(c)
        if fc*fB<=0:A,fA=B,fB
        else:fA/=2
        B,fB=c,fc
    v=min(.1,math.exp(A/2)); ps=math.sqrt(ph*ph+v*v); pn=1/math.sqrt(1/ps**2+1/V); return mu*Q+1500+Q*pn*pn*g*(s-e),min(500,max(45,pn*Q)),v
def glicko(games,orders=200): # (opponent rating, score, we have White)
    o=[]
    for _ in range(orders):
        r,rd,v=1500.,500.,.09
        for k in rg.permutation(len(games)):
            ro,s,w=games[k]; a=11.782457/2; r2,rd,v=g2(r+(a if w else -a),rd,v,ro-(a if w else -a),50,s); r=r2-(a if w else -a)
        o.append(r)
    return np.mean(o),rd
LB=[1225,1290,1360,1425,1490,1525,1555,1590,1620,1655,1685,1720,1755,1785,1820,1850,1885,1915,1950,1980,2015,2045,2080,2145,2210]
CB=[700,800,900,1000,1100,1150,1200,1250,1300,1350,1400,1450,1500,1550,1600,1650,1700,1750,1800,1850,1900,1950,2000,2100,2200]
conv=lambda x:float(np.interp(x,LB,CB)) if LB[0]<=x<=LB[-1] else float('nan')
def pairs(L,key,mk):
    P=collections.defaultdict(list)
    for g in L:P[key(g)].append(mk(g))
    return list(P.values())
def normal(anchors):
    """anchors: Lichess blitz rating of each Maia. Rows: version, rating, range, games, glicko"""
    L=[g for f in('rate_normal.jsonl','rate_normal_judge.jsonl') for g in [dict(z,ver=('judge ' if 'judge' in f else 'plain ')+z['opt'][0]) for z in J(f)] if g['ours'] is not None]
    P=pairs(L,lambda g:(g['ver'],g['opt'][1],g['seed']//2),lambda g:(g['ver'],g['opt'][1],g['ours'])); R=fit([g for p in P for g in p],anchors); B=boot(P,anchors)
    return {v:(R[v],*B[v],sum(g['ver']==v for g in L),glicko([(anchors[g['opt'][1]],g['ours'],g['white']) for g in L if g['ver']==v],60)[0]) for v in sorted(R)},L
def fog():
    P=pairs(J('ladder.jsonl'),lambda g:(g['a'],g['b'],g['seed']),lambda g:(g['a'],g['b'],g['score']))
    for f,v in(('e24.jsonl','strong'),('e26d_without.jsonl','strong'),('e26d_with.jsonl','judge')):
        P+=pairs([g for g in J(f) if g['mode']=='fog' and g['opt']==['24','5'] and g['ours'] is not None],lambda g:g['seed']//2,lambda g:(v,'stockfish',g['ours']))
    for v in('strong','judge'): P+=pairs([g for g in J(f'l_{v}.jsonl') if g['ours'] is not None],lambda g:g['seed']//2,lambda g:(v,'misty',g['ours']))
    G=[g for p in P for g in p]; R=fit(G,{'first':1000.}); B=boot(P,{'first':1000.}); return {k:(R[k],*B[k],sum(k in g[:2] for g in G)) for k in R},collections.Counter((a,b) for a,b,_ in G)
