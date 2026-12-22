"""Counters for fog games, at the same two moments. Usage: FOG_SO=... python fog_snap.py FOGDIR GAMES.npz OUT.npz"""
import sys,os,multiprocessing as mp;sys.path[:0]=[os.path.dirname(os.path.abspath(__file__)),sys.argv[1]]
import numpy as np,chess,counters as C,fog as E;from counters import *
C.FOG=True;AT=(24,40);G=None
def init():
    global G;E.load_net(sys.argv[1]+'/net1.npz',0);z=np.load(sys.argv[2]);G={k:z[k] for k in z.files}
def mob(b,s):return len(C.fog_moves(as_mover(b,s)))
def doubt(b,s,vis):
    """Bits our network is short of knowing the enemy's men on the squares s cannot see, and the enemy king's square."""
    pr=np.zeros(448,np.float32);E.L.g_belief(0,s*2-1,E.f(pr));pr=pr.reshape(7,64);fl=0 if s else 56;h=[q for q in range(64) if not vis>>q&1]
    a=-sum(np.log2(max(1e-6,pr[(b.piece_type_at(q) or 0) if b.color_at(q)==(not s) else 0,q^fl])) for q in h)
    k=b.king(not s);p=np.array([pr[6,q^fl] for q in h]);return a,0. if vis>>k&1 else -np.log2(max(1e-6,pr[6,k^fl]/p.sum()))
def one(k):
    E.L.g_new();z=Story();mv=np.zeros(256,np.int32);o=[];seen={s:sight(z.b,s) for s in(W,B)};own=dict(seen);n={W:0,B:0};un={W:0,B:0}
    for p,m in enumerate(G['moves'][G['start'][k]:G['start'][k+1]]):
        if p>=max(AT):break
        m=int(m);x=chess.Move(m&63,m>>6&63,m>>12 or None);s=z.b.turn;c=E.L.g_moves(E.i(mv));E.L.g_play(int(np.where(mv[:c]==m)[0][0]))
        if z.b.piece_type_at(x.to_square)==6:break
        # the victim's last look was right after its own move
        if z.b.is_capture(x) and not own[not s]>>x.from_square&1:un[s]+=1
        z.push(x);v={t:sight(z.b,t) for t in(W,B)};n[s]+=chess.popcount(v[s]&~seen[s]);seen[s]=v[s];own[s]=v[s]
        if p+1 in AT:
            d={t:doubt(z.b,t,v[t]) for t in(W,B)};f=C.fog(z.b,v)
            o.append(dict(game=k,ply=p+1,res=(int(G['res'][k])+1)/2,style=int(G['style'][k]),material=mat(z.b,W),mobility=mob(z.b,W)-mob(z.b,B),**z.read(),**f,unseen=un[W]-un[B],scout=n[W]-n[B],doubt_men=d[W][0]-d[B][0],doubt_king=d[W][1]-d[B][1]))
    return o
if __name__=='__main__':
    N=len(np.load(sys.argv[2])['res'])
    with mp.Pool(3,init) as P:S=[x for o in P.imap(one,range(N),chunksize=10) for x in o]
    K=list(S[0]);np.savez_compressed(sys.argv[3],keys=K,X=np.array([[s[k] for k in K] for s in S],np.float32));print(N,'games,',len(S),'moments,',len(K)-6,'counters')
