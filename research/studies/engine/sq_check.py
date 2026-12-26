# secret queen rule against a separate Python version: extra moves of the secret pawn, and where the secret goes after a move
import chess,random; from fog import *
random.seed(2);buf=np.zeros(256,np.int32);o=np.zeros(2,np.int32);n=ex=bad=rev=0
for g in range(400):
    L.g_new();L.sq_set(9+random.randrange(8),49+random.randrange(8))
    for k in range(100):
        if L.g_over():break
        b=np.zeros(64,np.int32);L.g_board(i(b));s=L.g_stm();L.sq_get(i(o));me=0 if s>0 else 1;sec=int(o[me])-1
        c=L.g_moves(i(buf));mv=[(int(x)&63,int(x)>>6&63,int(x)>>12) for x in buf[:c]]
        L.sq_set(0,0);c0=L.g_moves(i(buf));base=[(int(x)&63,int(x)>>6&63,int(x)>>12) for x in buf[:c0]];L.sq_set(int(o[0]),int(o[1]));L.g_moves(i(buf))
        want=set()
        if sec>=0:
            assert b[sec]==s,(sec,b[sec],s)
            B=chess.Board(None)
            for q in range(64):
                if b[q]:B.set_piece_at(q,chess.Piece(abs(int(b[q])),bool(b[q]>0)))
            B.set_piece_at(sec,chess.Piece(chess.QUEEN,bool(s>0)))
            pawn={(f,t) for f,t,p in base if f==sec and (b[t] or (t-f)%8==0)}
            want={(sec,t) for t in B.attacks(sec) if b[t]*s<=0}-pawn
        extra=list(mv)
        for x in base:extra.remove(x)
        # en passant and a quiet diagonal queen step land on the same square: both are listed
        got={(f,t) for f,t,p in extra};n+=1;ex+=len(want);bad+=got!=want
        j=random.randrange(c);f,t,p=mv[j];isq=(f,t) in want and mv[:j].count((f,t,p))==0 and (f,t,p) not in base
        cap_sec=int(o[1-me])-1;L.g_play(j)
        if L.g_over():break
        a=np.zeros(64,np.int32);L.g_board(i(a));L.sq_get(i(o))
        if f==sec:
            if isq:rev+=1;bad+=a[t]!=5*s or o[me]!=0
            elif not p and (f,t) not in want:bad+=o[me]!=t+1 or a[t]!=s
        if t==cap_sec:bad+=o[1-me]!=0
print(n,'positions,',ex,'extra moves,',rev,'reveals,',bad,'mismatches')
