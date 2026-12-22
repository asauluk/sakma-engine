"""Lift the fog on saved Misty games: grade every position with Stockfish (true board), find the turning point."""
import json,sys,chess,chess.engine
from concurrent.futures import ThreadPoolExecutor
G=[json.loads(l) for l in open(sys.argv[1])]; mode=sys.argv[2]
V={1:1,2:3,3:3,4:5,5:9,6:0}
def king_en_prise(b): k=b.king(not b.turn); return k is not None and b.is_attacked_by(b.turn,k)
def grade(g):
    E=chess.engine.SimpleEngine.popen_uci('/usr/games/stockfish');b=chess.Board();s=chess.WHITE if g['ours_white'] else chess.BLACK;R=[]
    for u in g['moves'].split():
        m=chess.Move.from_uci(u);san=b.piece_at(m.from_square).symbol().upper()+u;cap=b.piece_at(m.to_square)
        if cap and cap.piece_type==6: R.append((b.ply(),san,'takes king',None));break
        b.push(m);mat=sum(V[p.piece_type]*(1 if p.color==s else -1) for p in b.piece_map().values())
        if king_en_prise(b): v='mover left king hanging'  # the side that just moved can lose its king now
        else:
            try: v=E.analyse(b,chess.engine.Limit(depth=12))['score'].pov(s).score(mate_score=3000)
            except Exception: E=chess.engine.SimpleEngine.popen_uci('/usr/games/stockfish');v=None
        R.append((b.ply()-1,san,v,mat))
    E.quit();return R
if mode=='short':
    for g in G:
        if g['plies']<=35 and g['ours']==0: print(g['seed'],'white' if g['ours_white'] else 'black',g['moves'])
else:
    S=[g for g in G if g['ours']]
    with ThreadPoolExecutor(3) as p:
        for g,R in zip(S,p.map(grade,S)):
            print('\nGAME',g['seed'],'ours white' if g['ours_white'] else 'ours black',g['ours'],g['plies']);bel={a:(n,t) for a,n,t in g['belief']}
            print(' eval every 10 plies:',' '.join(f'{r[0]}:{r[2] if not isinstance(r[2],str) else "K!"}({r[3]:+d})' for r in R[::10] if r[3] is not None))
            pv=0
            for r in R:
                ourm=(r[0]%2==0)==g['ours_white'];b=bel.get(r[0])
                if r[2] is None or isinstance(r[2],str): print('  ply',r[0],'ours' if ourm else 'MISTY',r[1],r[2],'belief',b);continue
                if abs(r[2]-pv)>=300 and abs(pv)<2500: print('  ply',r[0],'ours' if ourm else 'MISTY',r[1],pv,'->',r[2],'belief',b)
                pv=r[2]
            lost=[a for a,n,t in g['belief'] if t is False];print(' true position missing from Misty belief at',len(lost),'of',len(bel),'first',lost[:1],'belief max',max(n for _,n,_ in g['belief']))
