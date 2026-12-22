"""Do our zugzwang measures recognise labelled zugzwang puzzles (Lichess, CC0) against matched controls?"""
import csv,gzip,chess,sys; from fog import *
D='puzzles/';out=np.zeros(5,np.int32)
def run(name,N,depth):
    R=[]
    with gzip.open(D+name,'rt') as h:
        rd=csv.DictReader(h)
        for k,r in enumerate(rd):
            if k%20: continue
            if len(R)>=N: break
            b=chess.Board(r['FEN']);best=[99,99,0,1,-999]
            for j,u in enumerate(r['Moves'].split()):
                b.push_uci(u)
                if j%2==1 and not b.is_check() and not b.is_game_over():
                    a=np.zeros(64,np.int32)
                    for q,p in b.piece_map().items(): a[q]=p.piece_type*(1 if p.color else -1)
                    L.measure(i(a),1 if b.turn else -1,-1,depth,i(out));best=[min(best[0],out[0]),min(best[1],out[1]),max(best[2],out[2]),min(best[3],out[3]),max(best[4],out[4])]
            if best[0]<99: R.append(best)
    R=np.array(R);print('%-28s depth %d n %d | median safe moves %.0f, legal %.0f | better off skipping %.2f | no harmless quiet move %.2f | median cost of having to move %.0f'%(name,depth,len(R),np.median(R[:,0]),np.median(R[:,1]),R[:,2].mean(),1-R[:,3].mean(),np.median(R[:,4])),flush=True)
for d in (1,2,3):
    for n in ('zugzwang.csv.gz','matched_controls.csv.gz'): run(n,600 if d<3 else 150,d)
