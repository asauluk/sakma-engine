"""Counters at two moments of each game. Usage: python snap.py GAMES.parquet OUT.npz [LIMIT]
Moments: after ply 24 (move 12) and ply 40 (move 20). Everything is counted from moves already played."""
import sys,re,os,multiprocessing as mp,numpy as np,pyarrow.parquet as pq;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import chess;from counters import *
TOK=re.compile(r'([KQRBNa-hO][^\s{}]*)\s*\{([^}]*)\}');EV=re.compile(r'%eval (#?)(-?[\d.]+)');CK=re.compile(r'%clk (\d+):(\d+):(\d+)');AT=(24,40)
def ev(s):
    m=EV.search(s)
    return None if not m else (-10. if m[2][0]=='-' else 10.) if m[1] else max(-10,min(10,float(m[2])))
def clk(s):
    m=CK.search(s);return int(m[1])*3600+int(m[2])*60+int(m[3]) if m else None
def one(a):
    k,r=a;t=TOK.findall(r['movetext']);z=Story();o=[]
    for p,(san,c) in enumerate(t[:max(AT)]):
        try:z.push(z.b.parse_san(san.rstrip('?!')))
        except ValueError:return o
        if p+1 in AT and len(t)>p+1:
            e=ev(c)
            if e is None or z.b.is_game_over():return o
            x=z.read();base=int(r['TimeControl'].split('+')[0]);cb,cw=clk(c),clk(t[p-1][1])
            o.append(dict(game=k,ply=p+1,res={'1-0':1,'0-1':0}.get(r['Result'],.5),eval=e,material=mat(z.b,True),elo=(r['WhiteElo']+r['BlackElo'])/2,elodiff=r['WhiteElo']-r['BlackElo'],clock=((cw or 0)-(cb or 0))/max(base,1),check=int(z.b.is_check()),**x))
    return o
if __name__=='__main__':
    R=pq.read_table(sys.argv[1]).to_pylist();R=R[:int(sys.argv[3])] if len(sys.argv)>3 else R
    with mp.Pool(3) as P:S=[x for o in P.imap(one,enumerate(R),chunksize=50) for x in o]
    K=list(S[0]);np.savez_compressed(sys.argv[2],keys=K,X=np.array([[s[k] for k in K] for s in S],np.float32));print(len(R),'games,',len(S),'moments,',len(K)-9,'counters')
