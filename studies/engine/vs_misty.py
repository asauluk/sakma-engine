"""Our engine v Misty (GPL, separate program, used only as a sparring partner). Every game is saved in full as one JSON line.
vs_misty.py out.jsonl games misty_seconds seed our_guesses [squeeze expose] [--fen FEN --start N]"""
import sys,os,time,json,chess; os.environ.setdefault('FOW_STOCKFISH','/usr/games/stockfish')
from fog import *; from fow_chess.engine_profile import PROFILES; from fow_chess.selfplay import play_game; from fow_chess.p_enum import belief_fen
DEPTH=int(os.environ.get('FOG_DEPTH','1'))
buf=np.zeros(256,np.int32); a=sys.argv; load_net(os.environ.get('FOG_NET',NETS+'/net1.npz'),0)
if os.environ.get('FOG_DNET'): load_net(os.environ['FOG_DNET'],1)
out,games,sec,seed,S=a[1],int(a[2]),float(a[3]),int(a[4]),int(a[5]); sq,ex=(float(x) for x in (a[6:8] or (0,0))); W=np.array([1,4,4,6,.004,.03,0,sq,ex,float(os.environ.get('FOG_DEV','0')),*[float(x) for x in os.environ.get('FOG_PLAN','0,0,0,0,0,0,0,0,0,0,0,0,0,-200,0').split(',')]],np.float32)
def uci():
    n=L.g_moves(i(buf)); return [chess.Move(int(b)&63,int(b)>>6&63,int(b)>>12 or None) for b in buf[:n]]
class Ours: # keeps its own fogged memory inside fog.cpp; only uses what it could see
    n=0
    def reset(s,p): L.g_new()
    def observe_own_move(s,*a): pass
    def observe_opp_move(s,*a): pass
    def pick_move(s,view): s.n+=1; return uci()[L.g_think(4,0,S,DEPTH,f(W),(seed*1000+s.n)&0x7fffffff)]
pr=PROFILES['v1.6']; me=Ours()
for g in range(games):
    ms=pr.build_strategy(seed=seed+g,time_budget_seconds=sec,p_max_size=200000); w=(g+seed)%2==0; bel=[]; mvs=[]
    def before(prev,m,c): # game record only: is the real position still among the ones Misty considers possible?
        mvs.append(m.uci())
        if (c==chess.WHITE)!=w:
            P=ms._engine.enumerator
            bel.append([prev.ply(),P.size if P is not None else -1,(belief_fen(prev) in P) if P is not None else None])
        L.g_play(uci().index(m))
    ev=[]; err=None
    try: r=play_game(me if w else ms,ms if w else me,seed=seed+g,analyzer=before,events_sink=ev); res=.5 if r.winner is None else float((r.winner=='white')==w); why=r.end_reason
    except Exception as e: res=None;why='crash: '+repr(e)[:200]
    mv=[e for e in ev if e['type']=='move-played']; t=[[e['compute_ms'] for e in mv if (e['color']=='white')==(w if k else not w)] for k in (1,0)]
    rec=dict(seed=seed+g,misty_seconds=sec,our_guesses=S,net=os.environ.get('FOG_NET','net1'),squeeze=sq,ours_white=w,ours=res,end=why,plies=len(mv),our_ms=round(np.mean(t[0])) if t[0] else 0,misty_ms=round(np.mean(t[1])) if t[1] else 0,moves=' '.join(mvs),belief=bel)
    open(out,'a').write(json.dumps(rec)+'\n'); print(rec['seed'],'white' if w else 'black',res,why,rec['plies'],'ms/move ours %d misty %d'%(rec['our_ms'],rec['misty_ms']),flush=True)
    c=getattr(ms,'close',None); c and c()
