"""E21: evidence about the hidden king from enemy moves. ev.py out.npz self:<enemy> seed games | ev.py out.npz misty files...
One row per turn of the observer: game, ply, observer, true king square, was the last own move a threat, hidden now; net odds on 64 squares; evidence of the last reply at 3 temperatures."""
import sys,json,time; from fog import *
load_net(NETS+'/net2.npz',0);TT=np.array([.03,.1,.3],np.float32);buf=np.zeros(256,np.int32);v=np.zeros(64,np.int32);mu=np.zeros(64,np.int32);bd=np.zeros(64,np.int32);pr=np.zeros(448,np.float32);ll=np.zeros((3,64),np.float32);VALS=[0,1,3,3,5,9,0]
import chess
KINDS=dict(own=(4,12,1),deep=(4,12,3),squeeze=(4,12,1),unlearned=(3,12,1),greedy=(1,1,1))
def odds(s): L.g_view(s,i(v),i(mu));L.g_belief(0,s,f(pr));p=pr[PT*64:PT*64+64].copy();p=p if s>0 else p.reshape(8,8)[::-1].ravel();return p,v.astype(bool).copy()
def weights(e):
    w=np.zeros(22,np.float32);w[:10]=[1,4,4,6,.004,.05,0,40*(e=='squeeze'),30*(e=='squeeze'),40];w[21]=8;return w
def pyboard():
    L.g_board(i(bd));B=chess.Board(None)
    for q in range(64):
        if bd[q]:B.set_piece_at(q,chess.Piece(abs(int(bd[q])),bool(bd[q]>0)))
    return B
NB=int(__import__('os').environ.get('EV_BOARDS','6'));L.ev_oracle(int(__import__('os').environ.get('EV_ORACLE','0')))
PT=int(__import__('os').environ.get('EV_PIECE','6'))
rows=[];P=[];E=[]
def game(gid,obs,pick,cut=None):
    """obs: the sides that observe; pick(s,ply) gives the move index"""
    L.g_new();ply=0;threat={1:False,-1:False};last={1:np.zeros((3,64),np.float32),-1:np.zeros((3,64),np.float32)}
    while not L.g_over() and (cut is None or ply<cut):
        s=L.g_stm()
        if s in obs and ply>1:
            p,vis=odds(s);L.g_board(i(bd));w=np.where(bd==-PT*s)[0];k=int(w[0]) if len(w) else 0;p=np.where(vis,0,p);rows.append((gid,ply,s,k,threat[s],len(w)==1 and not vis[k]));P.append((p/max(p.sum(),1e-9)).astype(np.float32));E.append(last[s].copy())
        n=L.g_moves(i(buf));j=pick(s,ply,n);c=int(buf[j]);a,b=c&63,c>>6&63
        if -s in obs: L.g_evidence(j,0,NB,3,f(TT),(gid*331+ply)&0x7fffffff,f(ll),PT);last[-s]=ll.copy()
        if s in obs: before=pyboard().attacks(a)
        L.g_play(j);ply+=1
        if s in obs and not L.g_over():
            B=pyboard();L.g_view(s,i(v),i(mu));threat[s]=any(v[q] and q not in before and B.color_at(q)==(s<0) and VALS[B.piece_type_at(q)]>=3 for q in B.attacks(b))
out,mode=sys.argv[1:3];t=time.time()
if mode=='misty':
    gid=0
    for fn in sys.argv[3:]:
        for l in open(fn):
            g=json.loads(l)
            if g['ours'] is None or len(g['moves'].split())<8: continue
            mvs=g['moves'].split();s0=1 if g['ours_white'] else -1
            def pick(s,ply,n):
                u=mvs[ply];w=(ord(u[0])-97+8*(int(u[1])-1))|(ord(u[2])-97+8*(int(u[3])-1))<<6|(' nbrq'.index(u[4])+1 if len(u)>4 else 0)<<12;return int(np.where(buf[:n]==w)[0][0])
            gid+=1;game(gid,(s0,),pick,len(mvs))
else:
    e=mode.split(':')[1];seed,N=int(sys.argv[3]),int(sys.argv[4]);own,en=KINDS['own'],KINDS[e];wo,we=weights('own'),weights(e)
    for G in range(N):
        o=1 if G%2 else -1
        def pick(s,ply,n):
            k,w=(own,wo) if s==o else (en,we);return L.g_think(k[0],0,k[1],k[2],f(w),(seed*7+G*1009+ply)&0x7fffffff) if ply>1 else int(np.random.default_rng(seed+G*10+ply).integers(n))
        game(seed*10000+G,(1,-1) if e=='own' else (o,),pick)
np.savez_compressed(out,rows=np.array(rows,np.int64),P=np.array(P),E=np.array(E));print(out,len(rows),'rows','%.0fs'%(time.time()-t))
