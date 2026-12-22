"""E24, our engine v Stockfish. sf.py MODE out.jsonl start games [options]
normal DEPTH ELO|full|random ; fog BOARDS SFDEPTH ; open SFDEPTH (Stockfish sees all) ; fograndom"""
import sys,time,json,subprocess,random,chess
from fog import *
W=np.array([1,4,4,6,.004,.03,0,0,0,40]+[0]*11+[8,2,-200,0],np.float32); load_net(NETS+'/net2.npz',0); buf=np.zeros(256,np.int32); sc=np.zeros(256,np.int32)
class SF:
    def __init__(s,elo=None,mpv=1):
        s.p=subprocess.Popen(['/usr/games/stockfish'],stdin=-1,stdout=-1,text=True,bufsize=1); s.w('uci');s.till('uciok'); s.w('setoption name Threads value 1'); s.w(f'setoption name MultiPV value {mpv}')
        if elo: s.w('setoption name UCI_LimitStrength value true'); s.w(f'setoption name UCI_Elo value {elo}')
        s.w('ucinewgame');s.w('isready');s.till('readyok')
    def w(s,x): s.p.stdin.write(x+'\n'); s.p.stdin.flush()
    def till(s,k):
        o=[]
        while True:
            l=s.p.stdout.readline()
            if not l: raise RuntimeError('stockfish stopped')
            o.append(l)
            if l.startswith(k): return o
    def best(s,pos,go): s.w('position '+pos);s.w('go '+go); return s.till('bestmove')[-1].split()[1]
    def all(s,fen,d):
        s.w('position fen '+fen);s.w(f'go depth {d}');r={}
        for l in s.till('bestmove'):
            t=l.split()
            if ' pv ' in l and 'bound' not in l: k=t.index('score');v=int(t[k+2]);r[t[t.index('pv')+1]]=np.tanh(v/600) if t[k+1]=='cp' else (1. if v>0 else -1.)
        return r
def pc(v): return chess.Piece(abs(v),v>0) if v else None
def boardof(a,stm,cas,ep):
    b=chess.Board(None)
    for q in range(64):
        if a[q]: b.set_piece_at(q,pc(int(a[q])))
    b.turn=stm>0; b.castling_rights=(chess.BB_H1 if cas&1 else 0)|(chess.BB_A1 if cas&2 else 0)|(chess.BB_H8 if cas&4 else 0)|(chess.BB_A8 if cas&8 else 0); b.ep_square=ep if ep>=0 else None; return b
def ucis(n): return [chess.Move(int(x)&63,int(x)>>6&63,int(x)>>12 or None).uci() for x in buf[:n]]
def ours_normal(b,d,st):
    a=np.array([0 if (p:=b.piece_at(q)) is None else p.piece_type*(1 if p.color else -1) for q in range(64)],np.int32); c=b.castling_rights
    cas=bool(c&chess.BB_H1)|bool(c&chess.BB_A1)<<1|bool(c&chess.BB_H8)<<2|bool(c&chess.BB_A8)<<3
    fix=[];go=[]
    for m in list(b.legal_moves):
        u=m.uci();b.push(m)
        if b.is_checkmate(): fix.append((10**6,u))
        elif b.is_stalemate() or b.is_repetition(3) or b.halfmove_clock>=100 or b.is_insufficient_material(): fix.append((0,u))
        else: go.append(m)
        b.pop()
    if go and not any(v>0 for v,_ in fix):
        lm=np.array([m.from_square|m.to_square<<6|(m.promotion or 0)<<12 for m in go],np.int32)
        L.n_best(i(a),1 if b.turn else -1,cas,-1 if b.ep_square is None else b.ep_square,b.ply(),d,f(W),len(go),i(lm),i(sc)); st['missing']+=int((sc[:len(go)]<=-90000).sum()); fix+=[(int(v),m.uci()) for v,m in zip(sc,go)]
    return max((v+random.random()*3,u) for v,u in fix)[1]
def over(b): return b.is_checkmate() or b.is_stalemate() or b.is_insufficient_material() or b.is_repetition(3) or b.halfmove_clock>=100 # a draw needs the third repetition on the board, not one that is only possible next move
def normal(seed,d,opp,start=None):
    w=seed%2==0; random.seed(seed//2); b=chess.Board()
    if start:
        for u in start.split(): b.push_uci(u)
    else:
        for _ in range(2): b.push(random.choice(list(b.legal_moves)))
    random.seed(seed); e=None if opp=='random' else SF(None if opp=='full' else int(opp)); st=dict(missing=0); T=[];
    while not over(b) and b.ply()<400:
        if b.turn==w: t=time.time();u=ours_normal(b,d,st);T.append(time.time()-t)
        else: u=random.choice(list(b.legal_moves)).uci() if e is None else e.best('startpos moves '+' '.join(m.uci() for m in b.move_stack),'movetime 100')
        m=chess.Move.from_uci(u); assert m in b.legal_moves,'illegal '+u; b.push(m)
    if e: e.p.kill();e.p.wait()
    o=b.outcome(claim_draw=True); r=.5 if o is None or o.winner is None else float(o.winner==w)
    return dict(ours=r,white=w,end=o.termination.name if o else 'length',plies=b.ply(),ms=round(1e3*np.mean(T)) if T else 0,our_moves=len(T),**st,moves=' '.join(m.uci() for m in b.move_stack))
def fog(seed,mode,S=32,d=6):
    w=seed%2==0; random.seed(seed//2); L.g_new(); mv=[]; st=dict(skipped=0,noboard=0,mated=0); T=[[],[]]; rng=random.Random(seed)
    def P(k): mv.append(ucis(L.g_moves(i(buf)))[k]); L.g_play(k)
    for _ in range(2): P(random.randrange(L.g_moves(i(buf))))
    e=None if mode=='fograndom' else SF(None,500 if mode=='fog' else 1); a=np.zeros(64,np.int32); O=np.zeros(64*S,np.int32); why='king taken'
    while not L.g_over():
        t=time.time(); me=(L.g_stm()>0)==w; n=L.g_moves(i(buf))
        if me: k=L.g_think(4,0,32,3,f(W),rng.randrange(1<<30))
        else:
            L.g_board(i(a)); us=ucis(n); s=L.g_stm(); kc=[j for j in range(n) if abs(a[int(buf[j])>>6&63])==6]
            if kc: k=kc[0]
            elif mode=='fograndom': k=rng.randrange(n)
            elif mode=='open':
                b=boardof(a,s,L.g_castle(),L.g_ep())
                if any(b.legal_moves): k=us.index(e.best('fen '+b.fen(),f'depth {d}'))
                else: st['mated']+=1;k=rng.randrange(n)
            else:
                L.g_sample(0,S,rng.randrange(1<<30),i(O)); tot=np.zeros(n);N=0; own=L.g_castle()&(3 if s>0 else 12)
                for z in range(S):
                    b=boardof(O[z*64:z*64+64],s,own,L.g_ep())
                    if b.king(not b.turn) is None or b.was_into_check() or not any(b.legal_moves): st['skipped']+=1;continue
                    r=e.all(b.fen(),d); tot+=[r.get(u,-1.) for u in us]; N+=1
                if not N: st['noboard']+=1
                k=int(np.argmax(tot+1e-6*np.array([rng.random() for _ in us]))) if N else rng.randrange(n)
        P(k); T[0 if me else 1].append(time.time()-t)
    if e: e.p.kill();e.p.wait()
    r=L.g_res(); return dict(ours=.5 if r==0 else float((r>0)==w),white=w,end='draw' if r==0 else why,plies=len(mv),ms=round(1e3*np.mean(T[0])),sf_ms=round(1e3*np.mean(T[1])),**st,moves=' '.join(mv))
if __name__=='__main__':
    mode,out,start,games=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); x=sys.argv[5:]
    for g in range(start,start+games):
        try: r=normal(g,int(x[0]),x[1]) if mode=='normal' else fog(g,mode,*([int(x[0]),int(x[1])] if mode=='fog' else [1,int(x[0])] if mode=='open' else []))
        except Exception as e: r=dict(ours=None,end='crash '+repr(e)[:200],plies=0)
        r.update(seed=g,mode=mode,opt=x); open(out,'a').write(json.dumps(r)+'\n'); print({k:v for k,v in r.items() if k!='moves'},flush=True)
