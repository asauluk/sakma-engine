"""Summary of saved Misty games, with the balance of material on the true board."""
import json,numpy as np,chess,sys
V={1:1,2:3,3:3,4:5,5:9,6:0}
for f in sys.argv[1:]:
    G=[json.loads(l) for l in open(f)];r=np.array([g['ours'] for g in G]);print(f,len(G),'games W',(r==1).sum(),'D',(r==.5).sum(),'score %.3f'%r.mean(),'ms/move ours %.0f misty %.0f'%tuple(np.mean([[g['our_ms'],g['misty_ms']] for g in G],0)))
    for w in (True,False): q=[g for g in G if g['ours_white']==w];print('  ours white' if w else '  ours black',len(q),'score %.3f'%np.mean([g['ours'] for g in q]),'king lost by ply 35:',sum(g['ours']==0 and g['plies']<=35 for g in q),'| taken on e8 by ply 35:',sum(g['ours']==0 and g['plies']<=35 and g['moves'].endswith('e8') for g in q))
    for g in G:
        if not g['ours']: continue
        b=chess.Board();s=g['ours_white'];m=[];cas=[None,None]
        for u in g['moves'].split():
            mv=chess.Move.from_uci(u)
            if b.is_castling(mv): cas[b.turn==s]=b.ply()
            if b.king(not b.turn) is None: break
            b.push(mv);m.append(sum(V[p.piece_type]*(1 if p.color==s else -1) for p in b.piece_map().values()))
        k=next((i for i in range(len(m)-6) if min(m[i:i+7])>=3),None);print('   seed',g['seed'],'score',g['ours'],'plies',g['plies'],'| ahead by 3+ for good from ply',k,'| balance at 20,40,60,end',[m[min(x,len(m)-1)] for x in (20,40,60,999)],'| last move',g['moves'].split()[-1],'| castled at ply: Misty',cas[0],'ours',cas[1],'| real position lost from Misty view',sum(t is False for _,_,t in g['belief']),'times of',len(g['belief']))
