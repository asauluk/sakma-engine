"""Independent checks on random positions: exchanges against brute force, sight and safe moves against the fog engine.
Usage: python cross_check.py FOGDIR   (FOGDIR = a private copy of fog-chess)"""
import sys,os,random,ctypes;sys.path[:0]=[os.path.dirname(os.path.abspath(__file__)),sys.argv[1]]
import chess,numpy as np;from counters import *;import fog as E
rnd=random.Random(5)
def brute(b,m):
    """Best result for the mover when both sides may only capture on this square, or stop. Uses real legal moves except that checks elsewhere are ignored."""
    v=VAL[b.piece_type_at(m.to_square)] if b.piece_type_at(m.to_square) else (1 if b.is_en_passant(m) else 0)
    c=b.copy(stack=False);c.push(m)
    if m.promotion:c.set_piece_at(m.to_square,chess.Piece(1,b.turn)) # promotion gain is not part of our count
    r=[x for x in c.pseudo_legal_moves if x.to_square==m.to_square and x.promotion in(None,5) and not (c.piece_type_at(x.from_square)==6 and c.is_into_check(x))]
    return v-max([0]+[brute(c,x) for x in r])
def boards(n):
    for _ in range(n):
        b=chess.Board()
        for _ in range(rnd.randrange(6,90)):
            l=list(b.legal_moves)
            if not l:break
            b.push(rnd.choice(l))
        if not b.is_game_over():yield b
n=d=0;ex=[]
for b in boards(1500):
    for m in b.legal_moves:
        if m.promotion not in(None,5) or b.is_castling(m) or b.piece_type_at(m.from_square)==6:continue
        if rnd.random()>.25:continue
        n+=1;x=see(b,m.from_square,m.to_square,b.is_en_passant(m));y=brute(b,m)
        if x!=y:d+=1;ex.append((b.fen(),m.uci(),x,y))
print('exchanges: %d moves, %d differ'%(n,d));[print('  ',*e) for e in ex[:5]]
# sight: play random games in the engine and compare every square
n=d=ep=0;mv=np.zeros(256,np.int32);bo=np.zeros(64,np.int32);vi=np.zeros(64,np.int32);mu=np.zeros(64,np.int32);sm=[]
out=np.zeros(5,np.int32)
for g in range(60):
    E.L.g_new();last=None
    while not E.L.g_over() and n<6000:
        k=E.L.g_moves(E.i(mv));E.L.g_board(E.i(bo));b=chess.Board(None)
        for q in range(64):
            if bo[q]:b.set_piece_at(q,chess.Piece(abs(int(bo[q])),bool(bo[q]>0)))
        b.turn=E.L.g_stm()>0;cr=0
        for i in range(k):
            f,t=int(mv[i])&63,int(mv[i])>>6&63
            if abs(int(bo[f]))==6 and abs(f-t)==2:cr|=chess.BB_SQUARES[t+(1 if t>f else -2)]
        b.castling_rights=cr
        for s in(W,B):
            if s!=b.turn:continue
            E.L.g_view(1 if s else -1,E.i(vi),E.i(mu));e=sum(1<<q for q in range(64) if vi[q]);p=sight(b,s);n+=1
            d+=e!=p;
            if e!=p:
                b.ep_square=next((q for q in range(64) if chess.square_rank(q)==(5 if s else 2) and last and last[1]==q+(-8 if s else 8) and last[0]==q+(8 if s else -8)),None);ep+=sight(b,s)==e
        j=rnd.randrange(k);last=(int(mv[j])&63,int(mv[j])>>6&63);E.L.g_play(j)
print('sight: %d views, %d differ, %d of those match once the last double pawn step is supplied'%(n,d,ep))
# safe moves: ours is stricter arithmetic than the engine's quick rule, so ask for close agreement, not equality
for b in boards(800):
    if b.is_check():continue
    a=np.zeros(64,np.int32)
    for q,p in b.piece_map().items():a[q]=p.piece_type*(1 if p.color else -1)
    E.L.measure(E.i(a),1 if b.turn else -1,-1,1,E.i(out));c=b.copy(stack=False);c.castling_rights=0
    if out[0]<90:sm.append((safe_moves(c,c.turn)[0],int(out[0])))
sm=np.array(sm);print('safe moves: %d positions, correlation %.3f, mean gap %.2f'%(len(sm),np.corrcoef(sm.T)[0,1],(sm[:,0]-sm[:,1]).mean()))
