"""E25 judge: judge.py games.jsonl out.npy part parts"""
import sys,json,chess; from sf import SF; import numpy as np
f,o,k,K=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); e=SF(); R=[]
def cp(b):
    if b.is_checkmate(): return -1.
    if b.is_game_over(claim_draw=False): return 0.
    e.w('position fen '+b.fen());e.w('go depth 12');v=0.
    for l in e.till('bestmove'):
        t=l.split()
        if 'score' in t and 'bound' not in l: j=t.index('score');v=int(t[j+2]) if t[j+1]=='cp' else (1e5 if int(t[j+2])>0 else -1e5)
    return v
def win(b): v=cp(b);v=-1e5 if v==-1. else v;p=1/(1+10**(-max(-4000,min(4000,v))/400));return p if b.turn else 1-p # White's chance
for n,l in enumerate(open(f)):
    if n%K!=k: continue
    g=json.loads(l);b=chess.Board();cas=[0,0];us=chess.WHITE if g['white'] else chess.BLACK;mv=g['moves'].split();prev=None
    for y,u in enumerate(mv):
        m=chess.Move.from_uci(u)
        if y>=2:
            if prev is None: prev=win(b)
            pcs=sum(len(b.pieces(t,c)) for t in(2,3,4,5) for c in(0,1)); files=sum(not any((p:=b.piece_at(r*8+c)) and p.piece_type==1 for r in range(8)) for c in range(8))
            lock=sum(1 for c in range(2,6) for r in range(1,6) if b.piece_at(r*8+c)==chess.Piece(1,True) and b.piece_at(r*8+8+c)==chess.Piece(1,False)); q=sum(len(b.pieces(5,c)) for c in(0,1))
        mover=b.turn
        if b.is_castling(m): cas[mover==us]=1
        if y>=2:
            c0=tuple(cas) if not b.is_castling(m) else (cas[0]-(mover!=us),cas[1]-(mover==us))
        b.push(m)
        if y>=2:
            w=win(b); R.append([g['seed'],y,mover==us,prev if us else 1-prev,w if us else 1-w,pcs,files,lock,q,c0[1],c0[0],g['ours']]);prev=w
np.save(o,np.array(R,float)); e.p.kill()
