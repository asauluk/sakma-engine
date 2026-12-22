"""Swap the colours of real games: every counter must flip its sign. Usage: python symmetry.py GAMES.parquet N"""
import sys,re,os,pyarrow.parquet as pq;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import chess,counters as C;from counters import *
TOK=re.compile(r'([KQRBNa-hO][^\s{}]*)\s*\{');R=pq.ParquetFile(sys.argv[1]).read_row_group(0,columns=['movetext']).slice(0,int(sys.argv[2])).to_pylist();n=bad=0;w={}
for C.FOG in(False,True):
    for r in R:
        a=Story();b=Story(chess.Board().mirror())
        for p,s in enumerate(TOK.findall(r['movetext'])[:40]):
            m=a.b.parse_san(s.rstrip('?!'));a.push(m);b.push(chess.Move(m.from_square^56,m.to_square^56,m.promotion))
            if p in(23,39):
                x,y=a.read(),b.read()
                for k in x:
                    n+=1
                    if abs(x[k]+y[k])>1e-6:bad+=1;w[k]=w.get(k,0)+1
print('colour swap: %d values, %d fail'%(n,bad),w)
