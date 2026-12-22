"""Hand-made positions with answers worked out by eye before running. One answer was corrected afterwards and is marked."""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import chess;from counters import *
bad=0
def eq(name,got,want):
    global bad;ok=got==want;bad+=not ok;print('ok  ' if ok else 'BAD ',name,got,'' if ok else 'wanted %s'%(want,))
BD=chess.Board;sq=chess.parse_square;NC={W:False,B:False}
# exchanges
b=BD('4k3/8/3p4/4p3/8/5N2/8/4K3 w - - 0 1');eq('knight takes a guarded pawn: +1-3',see(b,sq('f3'),sq('e5')),-2)
b=BD('4k3/8/8/4p3/8/5N2/8/4K3 w - - 0 1');eq('knight takes a free pawn',see(b,sq('f3'),sq('e5')),1)
b=BD('4k3/8/3p4/4p3/3P4/8/8/4R1K1 w - - 0 1');eq('pawn takes pawn, retaken, rook retakes',see(b,sq('d4'),sq('e5')),1)
b=BD('4r1k1/4r3/8/4p3/8/8/4R3/4R1K1 w - - 0 1');eq('two rooks against two guards',see(b,sq('e2'),sq('e5')),-4)
b=BD('4k3/8/8/3pP3/8/8/8/4K3 w - d6 0 1');eq('en passant wins a pawn',see(b,sq('e5'),sq('d6'),True),1)
b=BD('8/8/8/3k4/4p3/8/4R3/4K3 w - - 0 1');eq('king retakes: rook for pawn',see(b,sq('e2'),sq('e4')),-4)
# start position
s=side(BD(),W,NC);eq('start: safe moves',s['safemoves'],20);eq('start: cut-off value (2B 2R Q)',s['cutoff_own'],25);eq('start: development',s['develop'],0)
eq('start: open files at king',s['king_openfiles'],0);eq('start: unguarded men, rooks only',s['cover'],round(100*13/15))
# king exits: Black king h8, own pawns g7 h7; g8 free
b=BD('7k/6pp/8/8/8/8/8/6K1 w - - 0 1');eq('exits: only g8',side(b,B,NC)['exits_open'],1)
b=BD('7k/6pp/8/8/8/8/8/3R2K1 b - - 0 1');b2=BD('7k/6pp/8/8/2B5/8/8/6K1 b - - 0 1');eq('exits: bishop c4 closes g8',side(b2,B,NC)['exits_open'],0)
# local majority round the king: Q d3 and B c2... Black king g8, pawns f7 g7 h7, rook f8
b=BD('5rk1/5ppp/8/8/8/3Q4/2B5/6K1 w - - 0 1')
# ring f8 h8 f7 g7 h7. White: only h7, hit by Qd3 (the bishop on c2 is behind her: not counted). Black: f7 (R,K) g7 (K) h7 (K) h8 (K) f8 (K)
eq('crowd at king: 1 - 6',side(b,W,NC)['crowd_king'],-5)
# loose and stretched: Black knight b6 and pawn d6 are both held by the queen on b8? use rook: Rd8 guards d5 alone and a8 alone
b=BD('n2r2k1/8/8/3n4/8/8/8/R2R2K1 w - - 0 1');x=side(b,B,NC);eq('one rook guards two attacked knights',x['stretched'],1);eq('equal attack and guard is not loose',x['loose_own'],0)
b=BD('6k1/8/8/3n4/8/8/8/3R2K1 w - - 0 1');eq('unguarded attacked knight is loose',side(b,B,NC)['loose_own'],3);eq('targets',targets(b,W),{sq('d5'):3})
b=BD('6k1/8/8/3n4/8/8/8/3R2K1 w - - 0 1');eq('stranded: knight d5 is in its own half',side(b,B,NC)['stranded'],0)
b=BD('6k1/8/8/8/3n4/8/8/6K1 w - - 0 1');eq('stranded: knight d4 past the middle',side(b,B,NC)['stranded'],1)
# cut-off piece: Ba2 shut in by own pawn b3? bishop h7-style trap: white Bishop a7, Black pawns b6, king b7 near
b=BD('8/Bk6/1p6/8/8/8/8/6K1 w - - 0 1');eq('bishop a7: b8 loses it, Bxb6 loses it',side(b,W,NC)['cutoff_own'],3)
# pinned man may not be counted as an attacker
b=BD('4r1k1/8/8/8/2p5/4N3/8/4K3 w - - 0 1');eq('pinned knight threatens nothing',targets(b,W),{})
# stories
def play(moves,fen=None):
    z=Story(BD(fen) if fen else None)
    for m in moves.split():z.push(z.b.parse_san(m))
    return z
z=play('e4 e5 Nf3 Nc6 Bc4 Nf6 O-O');eq('castled',z.castled,{W:True,B:False});eq('development 3 v 2',z.read()['develop'],1)
eq('new threats: Nf3 hits e5',z.c[W]['forcing'],1)
z=play('e4 d5 exd5 Qxd5');eq('first capture: 1 attacker, 1 guard',(z.c[W]['fights'],z.c[W]['fight_edge']),(1,0));eq('recapture seen',z.c[B]['recaptures'],1);eq('even trade while level',z.read()['trades'],0)
z=play('e4 e5 Ke2 h6');eq('king move loses castling rights; e-pawn beside king',z.c[W]['oneway'],3)
z=play('e4 e5 Bc4 d6 Nf3 Bg4 Nc3 g6 Nxe5 Bxd1 Bxf7+ Ke7 Nd5#');eq('Legal mate: queen given, never regained in material',z.c[W].get('bait_paid',0),0)
z=play('e4 e5 Nf3 d6 d4 Bg4 dxe5 Bxf3 Qxf3 dxe5 Bc4 Nf6 Qb3 Qe7 Nc3 c6');eq('Opera Game: Qb3 is a two-front threat (b7 and f7 four files apart)',z.c[W].get('twofront',0)>=1,True)
# bait: white leaves Nd4 en prise to Rd8 while Bc7 fork... Rook takes d4, then Re8 wins rook? use knight fork: 1.Qd8+? deflection
z=play('Qd5 Rxd5 Ne7+ Kh8 Nxd5','6k1/3r1ppp/8/5N2/8/8/8/3Q2K1 w - - 0 1');eq('queen for rook is a loss, not paid bait',z.c[W].get('bait_paid',0),0)
z=play('Rd5 Rxd5 Ne7+ Kh8 Nxd5','6k1/3q1ppp/3r4/5N2/8/8/8/3R2K1 w - - 0 1');eq('rook for rook: not up',z.c[W].get('bait_paid',0),0)
z=play('Rd5 Qxd5 Ne7+ Kh8 Nxd5','6k1/3q1ppp/8/5N2/8/8/8/3R2K1 w - - 0 1');eq('rook given for queen: bait paid',z.c[W].get('bait_paid',0),1);eq('and the capture was poisoned',z.c[B].get('poisoned',0),1)
eq('a free capture was offered and taken',(z.c[B]['offered'],z.c[B]['taken']),(1,1))
# fog
b=BD();eq('fog at start: all hidden, balanced',fog(b,{W:sight(b,W),B:sight(b,B)}),{'hidden_men':0,'hidden_king':0});eq('sight at start: 16 men + 16 squares',pop(sight(b,W)),32)
b=BD('4k3/8/8/8/8/8/8/4R1K1 b - - 0 1');v={W:sight(b,W),B:sight(b,B)};eq('rook sees the king, king sees nothing',fog(b,v),{'hidden_men':2,'hidden_king':1}) # my first answer was 1 and wrong: Black's lone king sees neither the rook nor the white king, so two men are hidden
print('FAILED' if bad else 'all good',bad)
