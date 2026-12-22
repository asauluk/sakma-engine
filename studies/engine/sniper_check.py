# sniper rule: move generator against a separate plain Python version on random positions, using python-chess for guards
import chess,random; from fog import *
import ctypes; L.set_sniper(1); random.seed(1); buf=np.zeros(256,np.int32); n=sn=bad=0
for g in range(400):
    L.g_new()
    for k in range(120):
        if L.g_over():break
        b=np.zeros(64,np.int32);L.g_board(i(b));s=L.g_stm();c=L.g_moves(i(buf));got={(int(x)&63,int(x)>>6&63) for x in buf[:c] if abs(b[int(x)&63])==1 and abs((int(x)>>6&7)-(int(x)&7))>1}
        B=chess.Board(None)
        for q in range(64):
            if b[q]:B.set_piece_at(q,chess.Piece(abs(int(b[q])),bool(b[q]>0)))
        want=set()
        for q in range(64):
            if b[q]!=s:continue
            for d in(-1,1):
                f0,r0=q&7,q>>3
                for z in range(1,8):
                    ff,rr=f0+d*z,r0+s*z
                    if not(0<=ff<8 and 0<=rr<8):break
                    t=rr*8+ff
                    if b[t]:
                        if z>1 and b[t]==-4*s and not B.attackers(bool(s<0),t):want.add((q,t))
                        break
        n+=1;sn+=len(want);bad+=got!=want
        L.g_play(random.randrange(c))
print(n,'positions,',sn,'sniper shots expected,',bad,'mismatches')
