"""Counters for the Sun Tzu lines that fit (see measures.csv). Board counters work on a chess.Board; story counters on the moves so far.
Every value is White's count minus Black's, except where the key ends in _w or _b. Nothing here looks past the snapshot."""
import chess
VAL={1:1,2:3,3:3,4:5,5:9,6:100}
W,B=True,False
FOG=False # True: fog rules. No duty to answer check, no pins, castling through attack allowed
def pop(x):return chess.popcount(x)
def attackers(b,s,q,occ=None):return b.attackers_mask(s,q) if occ is None else b.attackers_mask(s,q,occ)
def see(b,frm,to,ep=False):
    """Material (pawns) the mover wins on square `to` if both sides keep recapturing with their cheapest man and may stop."""
    s=b.color_at(frm);t=b.piece_type_at(to);gain=[VAL[t] if t else (1 if ep else 0)];occ=b.occupied&~chess.BB_SQUARES[frm]
    if ep:occ&=~chess.BB_SQUARES[to-8 if s else to+8]
    on=VAL[b.piece_type_at(frm)];side=not s;occ|=chess.BB_SQUARES[to]
    while True:
        a=attackers(b,side,to,occ)&occ&b.occupied_co[side]&~chess.BB_SQUARES[to]
        if not a:break
        q=min(chess.scan_forward(a),key=lambda x:VAL[b.piece_type_at(x)])
        if b.piece_type_at(q)==6 and attackers(b,not side,to,occ&~chess.BB_SQUARES[q])&occ&b.occupied_co[not side]&~chess.BB_SQUARES[to]:break
        gain.append(on-gain[-1]);on=VAL[b.piece_type_at(q)];occ&=~chess.BB_SQUARES[q];side=not side
    for i in range(len(gain)-2,-1,-1):gain[i]=-max(-gain[i],gain[i+1])
    return gain[0]
def as_mover(b,s):
    """The board with side s to move (a pass if needed)."""
    if b.turn==s:return b
    c=b.copy(stack=False);c.turn=s;c.ep_square=None;return c
def mat(b,s):return sum(VAL[t]*(pop(b.pieces_mask(t,s))-pop(b.pieces_mask(t,not s))) for t in range(1,6))
def ring(b,s):
    k=b.king(s);return chess.BB_KING_ATTACKS[k] if k is not None else 0
def targets(b,s):
    """Enemy men that side s could win material on right now, square -> gain. The king counts when attacked."""
    c=as_mover(b,s);o={}
    for q in chess.scan_forward(b.occupied_co[not s]):
        a=attackers(b,s,q)
        if not a:continue
        if b.piece_type_at(q)==6:o[q]=100;continue
        g=max((see(b,f,q) for f in chess.scan_forward(a) if not pinned_off(b,s,f,q)),default=0)
        if g>0:o[q]=g
    return o
def pinned_off(b,s,f,to):return not FOG and bool(b.is_pinned(s,f)) and not (b.pin_mask(s,f)&chess.BB_SQUARES[to])
def safe_moves(b,s):
    """Legal moves that do not lose material at once on the square moved to; also the squares whose man has such a move."""
    c=as_mover(b,s);n=0;free=set()
    for m in (fog_moves(c) if FOG else c.legal_moves):
        if m.promotion and m.promotion!=5:continue
        if c.is_castling(m) or see(c,m.from_square,m.to_square,c.is_en_passant(m))>=0:n+=1;free.add(m.from_square)
    return n,free
def fog_moves(c):
    """All moves of the side to move under fog rules. The library refuses castling out of or through attack, so that is added here."""
    o=[m for m in c.generate_pseudo_legal_moves() if not c.is_castling(m)];h=chess.E1 if c.turn else chess.E8
    if c.king(c.turn)==h:
        for rk,to,path in((h+3,h+2,(h+1,h+2)),(h-4,h-2,(h-1,h-2,h-3))):
            if c.castling_rights&chess.BB_SQUARES[rk] and not any(c.piece_type_at(q) for q in path):o.append(chess.Move(h,to))
    return o
CENTRE=chess.BB_D4|chess.BB_E4|chess.BB_D5|chess.BB_E5
HOME={W:((2,1),(2,6),(3,2),(3,5)),B:((2,57),(2,62),(3,58),(3,61))}
KFILE=lambda q:[f for f in range(8) if abs(f-chess.square_file(q))<=1]
def side(b,s,castled):
    """Board counters for one side."""
    o={};e=not s;men=b.occupied_co[s];foe=b.occupied_co[e];k=b.king(s)
    n,free=safe_moves(b,s);o['safemoves']=n
    big=[q for t in(2,3,4,5) for q in chess.scan_forward(b.pieces_mask(t,s))]
    o['cutoff_own']=sum(VAL[b.piece_type_at(q)] for q in big if q not in free)                                    # bad for s
    o['exits_open']=sum(1 for q in chess.scan_forward(ring(b,s)&~men) if not attackers(b,e,q,b.occupied&~chess.BB_SQUARES[k]))
    o['king_castled']=int(castled[s])
    o['king_openfiles']=sum(1 for f in KFILE(k) if not b.pieces_mask(1,s)&chess.BB_FILES[f])                       # bad for s
    o['king_ringhits']=sum(1 for q in chess.scan_forward(ring(b,s)) if attackers(b,e,q))                           # bad for s
    o['develop']=4-sum(1 for t,q in HOME[s] if b.piece_type_at(q)==t and b.color_at(q)==s)+int(castled[s])
    att={q:pop(attackers(b,e,q)) for q in chess.scan_forward(men)};dfn={q:pop(attackers(b,s,q)) for q in chess.scan_forward(men)}
    nk=[q for q in att if q!=k]
    o['loose_own']=sum(VAL[b.piece_type_at(q)] for q in nk if att[q]>dfn[q])                                       # bad for s
    o['cover']=round(100*sum(1 for q in nk if dfn[q])/max(1,len(nk)))
    half=chess.BB_RANK_5|chess.BB_RANK_6|chess.BB_RANK_7|chess.BB_RANK_8 if s else chess.BB_RANK_1|chess.BB_RANK_2|chess.BB_RANK_3|chess.BB_RANK_4
    o['stranded']=sum(1 for q in nk if chess.BB_SQUARES[q]&half and not dfn[q])                                    # bad for s
    duty={}
    for q in nk:
        if att[q] and dfn[q]==1:
            g=chess.lsb(attackers(b,s,q));duty[g]=duty.get(g,0)+1
    o['stretched']=sum(1 for v in duty.values() if v>=2)                                                           # bad for s
    o['crowd_king']=sum(pop(attackers(b,s,q))-pop(attackers(b,e,q)) for q in chess.scan_forward(ring(b,e)))        # our men minus theirs around the enemy king
    o['key_centre']=sum(pop(attackers(b,s,q)) for q in chess.scan_forward(CENTRE))
    o['key_files']=sum(1 for t in(4,5) for q in chess.scan_forward(b.pieces_mask(t,s)) if not b.pieces_mask(1,s)&chess.BB_FILES[chess.square_file(q)])
    return o
class Story:
    """Counters built from the moves played so far. Call push(move) for each move, then read()."""
    WIN=12 # plies allowed for bait to pay
    def __init__(z,b=None):
        z.b=(b or chess.Board()).copy(stack=False);z.ply=0;z.castled={W:False,B:False};z.c={W:{},B:{}};z.last={W:None,B:None}
        z.bait=[];z.pois=[];z.prev=None;z.tg={s:set(targets(z.b,s)) for s in(W,B)};z.offer={}
    def add(z,s,k,n=1):z.c[s][k]=z.c[s].get(k,0)+n
    def push(z,m):
        b=z.b;s=b.turn;e=not s;before=z.tg[s];cap=b.is_capture(m);ep=b.is_en_passant(m);to=m.to_square;m0=mat(b,s);p=b.piece_type_at(m.from_square)
        gains=[see(b,x.from_square,x.to_square,b.is_en_passant(x)) for x in (fog_moves(b) if FOG else b.legal_moves) if b.is_capture(x)]
        if gains and max(gains)>=1:
            z.add(s,'offered');z.add(s,'taken',int(cap and see(b,m.from_square,to,ep)>=1))
        if cap:
            recapture=z.prev is not None and z.prev[1]==to
            if not recapture:
                a=pop(attackers(b,s,to));d=pop(attackers(b,e,to));z.add(s,'fights');z.add(s,'fight_edge',a-d)
                z.pois.append([s,z.ply,m0]);z.add(s,'captured')
                # the victim left it there although it could be won, by a move of its own that was not itself a capture
                if see(b,m.from_square,to,ep)>=1 and z.offer.get(e) is not None and to in z.offer[e]:z.bait.append([e,z.ply,-m0,to])
                f=chess.square_file(to);l=z.last[s]
                if l and all(abs(f-x)>=4 for x in l):z.add(s,'switch')
            else:
                v=z.prev[2]
                if VAL[v]==VAL[b.piece_type_at(to)]:z.add(s,'even_trade_ahead',int(z.prev[3]<0));z.add(s,'even_trade_behind',int(z.prev[3]>0));z.add(e,'even_trade_ahead',int(z.prev[3]>0));z.add(e,'even_trade_behind',int(z.prev[3]<0))
                z.add(s,'recaptures')
            z.prev=(s,to,1 if ep else b.piece_type_at(to),m0)
        else:z.prev=None
        ks=b.king(s);had=b.has_castling_rights(s)
        if p==1 and abs(chess.square_file(m.from_square)-chess.square_file(ks))<=1:z.add(s,'oneway')
        c=b.is_castling(m);b.push(m);z.ply+=1
        if c:z.castled[s]=True
        elif had and not b.has_castling_rights(s) and not z.castled[s]:z.add(s,'oneway',2)
        t={q for q in targets(b,s)};z.add(s,'moves');z.add(s,'forcing',int(bool(t-before)))
        fs=[chess.square_file(q) for q in t]
        if fs and max(fs)-min(fs)>=4:z.add(s,'twofront')
        if fs:z.last[s]=fs
        z.tg[s]=t;z.tg[e]=set(targets(b,e));z.offer[s]=z.tg[e]-{b.king(s)}
        # close the books on earlier captures, using only what has happened
        for x in list(z.bait):
            if z.ply-x[1]>=3 and mat(b,x[0])>x[2]:
                z.add(x[0],'bait_paid');z.bait.remove(x)
            elif z.ply-x[1]>z.WIN:z.bait.remove(x)
        for x in list(z.pois):
            if 1<z.ply-x[1]<=8 and b.turn==x[0] and mat(b,x[0])<x[2] and not any(q>0 for q in targets(b,x[0]).values()):
                z.add(x[0],'poisoned');z.pois.remove(x)
            elif z.ply-x[1]>8:z.pois.remove(x)
    def read(z):
        o={};a=side(z.b,W,z.castled);d=side(z.b,B,z.castled)
        for k in a:o[k]=a[k]-d[k]
        g=lambda s,k:z.c[s].get(k,0);r=lambda s,x,y:100*g(s,x)/g(s,y) if g(s,y) else 0
        o['forcing']=r(W,'forcing','moves')-r(B,'forcing','moves')
        o['crowd_fights']=r(W,'fight_edge','fights')/100-r(B,'fight_edge','fights')/100
        for k in('twofront','switch','bait_paid','poisoned','oneway'):o[k]=g(W,k)-g(B,k)
        o['trades']=(g(W,'even_trade_ahead')-g(W,'even_trade_behind'))-(g(B,'even_trade_ahead')-g(B,'even_trade_behind'))
        o['taken']=(r(W,'taken','offered') if g(W,'offered') else 50)-(r(B,'taken','offered') if g(B,'offered') else 50)
        return o
# ---- fog only. Sight is a set of squares as a bitmask, the rule our fog engine uses.
def sight(b,s):
    c=as_mover(b,s);v=b.occupied_co[s]
    for m in fog_moves(c):
        v|=chess.BB_SQUARES[m.to_square]
        if c.is_en_passant(m):v|=chess.BB_SQUARES[m.to_square+(-8 if s else 8)]
    return v
def fog(b,seen):
    """hidden_men: our men the enemy cannot see. hidden_king: 1 if the enemy cannot see our king. seen={W:mask,B:mask}."""
    o={}
    for k,f in(('hidden_men',lambda s:pop(b.occupied_co[s]&~seen[not s])),('hidden_king',lambda s:int(not chess.BB_SQUARES[b.king(s)]&seen[not s]))):o[k]=f(W)-f(B)
    return o
