"""positions.py OUT SEED GAMES CASTLES : one fog position per game (observer = outdated engine, net1), saved with all the observer saw.
CASTLES 0 = the opponent the observer knows (no early castling), 1 = the opponent that castles by move 7."""
import os,sys,json;os.environ['FOG_SO']='/tmp/fog_llm.so';E=os.path.dirname(os.path.abspath(__file__))+'/../../../engine/';sys.path.insert(0,E)
from fog import *
import random
P0=E+'nets/';load_net(P0+'net1.npz',0);load_net(P0+'net2.npz',1)
sq=lambda q:'abcdefgh'[q&7]+str((q>>3)+1);NAME=' PNBRQK'
def belief(net,s,vis):
    pr=np.zeros(448,np.float32);L.g_belief(net,s,f(pr));k=np.array([0. if vis[q] else pr[384+(q if s>0 else q^56)] for q in range(64)]);return k/k.sum()
def game(seed,castles):
    rnd=random.Random(seed);me=1 if seed%2==0 else -1;target=rnd.randrange(16,33);buf=np.zeros(256,np.int32);b=np.zeros(64,np.int32);v=np.zeros(64,np.int32);mu=np.zeros(64,np.int32)
    L.g_new();log=[];last={};ply=0
    while not L.g_over():
        s=L.g_stm();L.g_board(i(b));n=L.g_moves(i(buf))
        if s==me:
            L.g_view(me,i(v),i(mu))
            for q in range(64):
                if v[q]:
                    last.pop(q,None)
                    if b[q]*me<0:last[q]=[NAME[abs(b[q])],ply]
            kh=[q for q in range(64) if b[q]==-6*me][0]
            if ply>=target and not v[kh]:
                own=[[sq(q),NAME[b[q]*me]] for q in range(64) if b[q]*me>0]
                return dict(seed=seed,castles=castles,me=me,ply=ply,own=own,enemy=[[sq(q),NAME[-b[q]*me]] for q in range(64) if v[q] and b[q]*me<0],
                    empty=[sq(q) for q in range(64) if v[q] and not b[q]],hidden=[sq(q) for q in range(64) if not v[q]],blocked=[sq(q) for q in range(64) if mu[q] and not v[q]],
                    memory=[[sq(q),p,(ply-t)//2] for q,(p,t) in last.items() if not v[q]],log=log,board=b.tolist(),castle=L.g_castle(),king=sq(kh),net1=belief(0,me,v).round(5).tolist(),net2=belief(1,me,v).round(5).tolist())
        w=np.zeros(30,np.float32);w[:4]=NORMAL;w[4]=.004;w[5]=.03
        pl=player('learned',net=0,samples=16,depth=1,dev=40. if (s!=me and castles) else 0.);w[:10]=pl[4:14] # g_think orders the later settings differently; all of them stay off
        j=L.g_think(4,1 if (s!=me and castles) else 0,16,1,f(w),(seed*1009+ply)&0x7fffffff);c=int(buf[j]);fr,to=c&63,c>>6&63;pc=NAME[abs(b[fr])]
        L.g_play(j)
        if s==me:log.append(['me',ply//2+1,pc+sq(fr)+'-'+sq(to)+(' (took %s)'%NAME[abs(L.g_lastcap())] if L.g_lastcap() else '')])
        elif L.g_lastcap():log.append(['enemy',ply//2+1,'your %s on %s was taken'%(NAME[abs(L.g_lastcap())],sq(to))])
        ply+=1
out,seed,games,castles=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]);R=[];k=0
while len(R)<games and k<games*4:
    g=game(seed+k,castles);k+=1
    if g:R.append(g)
json.dump(R,open(out,'w'));print(len(R),'positions from',k,'games')
