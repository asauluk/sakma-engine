"""Read Lichess rated games that carry Stockfish evals and write one row per side per move (moves 4-20).
usage: python3 -I extract.py OUTDIR FILE.parquet..."""
import re, sys, os, multiprocessing as mp, numpy as np, pyarrow.parquet as pq, pyarrow.compute as pc, chess
OUT=sys.argv[1]
TOK=re.compile(r'([KQRBNa-hO][^\s{}]*)\s*\{([^}]*)\}'); EV=re.compile(r'%eval (#?)(-?[\d.]+)'); CK=re.compile(r'%clk (\d+):(\d+):(\d+)')
COLS='gid side move elo opp base res ev0 ev1 ev6 ev12 legK legQ act own oppst eown eopp down dopp queens minor ominor mat incheck cap clk nchk'.split()
CCOLS='gid victim move elo kind checker line gain res'.split()
HOME={0:(chess.B1,chess.G1,chess.C1,chess.F1),1:(chess.B8,chess.G8,chess.C8,chess.F8)}
VAL={1:1,2:3,3:3,4:5,5:9}
def evs(s):
    m=EV.search(s)
    if not m: return None
    if m[1]: return -1000 if m[2].startswith('-') else 1000
    return int(max(-1000,min(1000,round(float(m[2])*100))))
def game(gid,r):
    toks=TOK.findall(r['movetext'])
    if len(toks)<16: return [],[]
    ev=[]
    for _,c in toks:
        e=evs(c)
        if e is None: break
        ev.append(e)
    n=len(ev)
    if n<16: return [],[]
    res={'1-0':2,'0-1':0,'1/2-1/2':1}.get(r['Result'])
    if res is None: return [],[]
    base=int(r['TimeControl'].split('+')[0]); elo=(r['WhiteElo'],r['BlackElo'])
    b=chess.Board(); cast=[0,0]; rows=[]; chk=[]; nchk=[0,0]
    for p in range(min(n,40)):
        s=p&1; col=s==0; sg=1 if col else -1; mv=p//2+1
        try: m=b.parse_san(toks[p][0].rstrip('?!'))
        except ValueError: break
        iscast=b.is_castling(m); act=0
        if iscast: act=1 if chess.square_file(m.to_square)==6 else 2
        if mv>=4:
            legK=legQ=0
            for c in b.generate_castling_moves():
                if chess.square_file(c.to_square)==6: legK=1
                else: legQ=1
            st=[cast[k] or (0 if b.has_castling_rights(k==0) else 3) for k in (0,1)]
            pw=b.pieces_mask(1,True),b.pieces_mask(1,False)
            E,D=chess.BB_FILE_E,chess.BB_FILE_D; o=1-s
            mn=[sum(1 for q in HOME[k] if (x:=b.piece_at(q)) and x.color==(k==0) and x.piece_type in(2,3)) for k in(0,1)]
            mat=sum(v*(len(b.pieces(t,col))-len(b.pieces(t,not col))) for t,v in VAL.items())
            ck=CK.search(toks[p][1]); clk=int(ck[1])*3600+int(ck[2])*60+int(ck[3]) if ck else -1
            e0=ev[p-1]*sg
            rows.append((gid,s,mv,elo[s],elo[o],min(base,32000),res if col else 2-res,e0,ev[p]*sg,
              ev[p+5]*sg if p+5<n else (ev[-1]*sg), ev[p+11]*sg if p+11<n else ev[-1]*sg,
              legK,legQ,act,st[s],st[o],bool(pw[s]&E),bool(pw[o]&E),bool(pw[s]&D),bool(pw[o]&D),
              len(b.pieces(5,True))+len(b.pieces(5,False)),4-mn[s],4-mn[o],mat,b.is_check(),b.is_capture(m),min(clk,32000),nchk[s]))
        b.push(m)
        if iscast: cast[s]=act
        v=1-s
        if b.is_check():
            nchk[v]+=1; k=b.king(not col)
            if k==(chess.E8 if col else chess.E1) and cast[v]==0:
                for q in b.checkers():
                    df=chess.square_file(q)-4; dr=chess.square_rank(q)-chess.square_rank(k); t=b.piece_type_at(q)
                    line=0 if t==2 else 3 if df==0 else 4 if dr==0 else 1 if df<0 else 2
                    # gain: how much the checking side's eval rose over the victim's last move
                    g=(ev[p-1]-ev[p-2])*sg if p>=2 else 0
                    chk.append((gid,v,mv,elo[v],t,q if v else chess.square_mirror(q),line,g,(2-res if v else res)))
    return rows,chk
def job(a):
    fi,f,rg=a
    t=pq.ParquetFile(f).read_row_group(rg,columns=['Result','WhiteElo','BlackElo','TimeControl','movetext'])
    t=t.filter(pc.match_substring(t['movetext'],'%eval')); R=[];C=[];n=0
    for i,r in enumerate(t.to_pylist()):
        tc=r['TimeControl']
        if '+' not in tc or int(tc.split('+')[0])<180 or not r['WhiteElo'] or not r['BlackElo']: continue
        x,y=game(fi*10_000_000+rg*20_000+i if False else (fi*1000+rg)*100_000+i,r); R+=x; C+=y; n+=1
    np.savez(f'{OUT}/{fi}_{rg}.npz',r=np.array(R,np.int64).reshape(-1,len(COLS)),c=np.array(C,np.int64).reshape(-1,len(CCOLS)),n=n)
    return n
if __name__=='__main__':
    jobs=[(int(os.path.basename(f).split('.')[0]),f,g) for f in sys.argv[2:] for g in range(pq.ParquetFile(f).num_row_groups)]
    print(len(jobs),'row groups',flush=True); tot=0
    with mp.Pool(4) as P:
        for i,n in enumerate(P.imap_unordered(job,jobs)):
            tot+=n
            if i%20==0: print(i,tot,flush=True)
    print('games',tot)
