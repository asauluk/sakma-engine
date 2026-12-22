"""E10a/b: king.py seed games out.npz . Self-play with fog; what does each side believe about the hidden enemy king?"""
import sys,chess; from fog import *
load_net(NETS+'/net1.npz',0);seed,games=int(sys.argv[1]),int(sys.argv[2]);W=np.array([1,4,4,6,.004,.05,0,0,0,40*(seed%2)],np.float32)
buf=np.zeros(256,np.int32);v=np.zeros(64,np.int32);m_=np.zeros(64,np.int32);pr=np.zeros(448,np.float32);V=[0,1,3,3,5,9,0]
def king(s): # odds over all squares (board coordinates) for the enemy king as seen by s, and what s sees
    L.g_view(s,i(v),i(m_));L.g_belief(0,s,f(pr));p=pr[384:].copy();p=p if s>0 else p.reshape(8,8)[::-1].ravel();return p,v.astype(bool).copy()
A=[];R=[]
for G in range(games):
    L.g_new();b=chess.Board();prev=None
    while not L.g_over():
        s=L.g_stm();me=s>0;k=b.king(not me)
        if b.ply()>1:
            p,vis=king(s)
            if not vis[k]:
                q=np.where(vis,0,p);q/=q.sum();A.append((seed*1000+G,b.ply(),s,k,np.log2(q[k]+1e-9),q.argmax()==k,*np.packbits(vis)))
                if prev and not prev[1][k]: # king square was hidden before the reply too
                    p0=np.where(vis,0,prev[0]);p0/=p0.sum();R.append((seed*1000+G,b.ply(),prev[2],prev[3],prev[4]or 0,int(vis[rep.to_square] or prev[1][rep.from_square]),np.log2(q[k]+1e-9)-np.log2(p0[k]+1e-9),prev[5]==k))
        n=L.g_moves(i(buf));j=L.g_think(4,0,12,1,f(W),(seed*100003+G*1009+b.ply())&0x7fffffff);c=int(buf[j]);mv=chess.Move(c&63,c>>6&63,c>>12 or None)
        before=b.attacks(mv.from_square);L.g_view(s,i(v),i(m_));seen0=v.astype(bool).copy();b.push(mv);L.g_play(j)
        if L.g_over(): break
        # did this move newly attack an enemy piece we can see?  (a provocation if it is worth a minor piece or more)
        pv,vis=king(s);t=[q for q in b.attacks(mv.to_square) if b.color_at(q)==(not me) and vis[q] and q not in before and V[b.piece_type_at(q)]>=3]
        L.g_view(-s,i(v),i(m_));seen=bool(v[mv.to_square]);me_state=(pv,vis,bool(t),seen,0,b.king(not me))
        # rotate: the state saved by the other side is used when it moves again
        hold=globals().get('hold');nxt,prev=me_state,hold if b.ply()>1 else None;hold=nxt;rep=mv
    hold=None
np.savez(sys.argv[3],A=np.array(A,np.float64),R=np.array(R,np.float64))
