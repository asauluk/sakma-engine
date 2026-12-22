import pyarrow.parquet as pq,pyarrow.compute as pc,pyarrow as pa,pandas as pd,glob,chess,numpy as np,os
fs=sorted(glob.glob('/tmp/puz/*.parquet'));print(pq.ParquetFile(fs[0]).schema_arrow)
rng=np.random.default_rng(1);Z=[];C=[];n=0
for f in fs:
    d=pq.read_table(f,columns=['PuzzleId','FEN','Moves','Rating','RatingDeviation','NbPlays','Themes','GameId']);n+=len(d)
    t=d['Themes'].combine_chunks();par=pc.list_parent_indices(t).to_numpy();hit=pc.equal(pc.list_flatten(t),'zugzwang').to_numpy(zero_copy_only=False)
    mk=np.zeros(len(d),bool);mk[par[hit]]=True
    Z.append(d.filter(pa.array(mk)).to_pandas());o_=np.flatnonzero(~mk);C.append(d.take(pa.array(np.sort(rng.choice(o_,400000,replace=False)))).to_pandas())
z=pd.concat(Z);c=pd.concat(C);print('total',n,'zug',len(z));print(z.Rating.describe())
pcs=lambda f:sum(map(str.isalpha,f.split()[0]))
for t in(z,c):t['pieces']=t.FEN.map(pcs);t['plies']=t.Moves.map(lambda m:len(m) if not isinstance(m,str) else len(m.split()));t['b']=t.Rating//100
print(z.pieces.describe())
g={k:list(v.index) for k,v in c.reset_index(drop=True).groupby(['b','pieces','plies'])};c=c.reset_index(drop=True)
zi=[];ci=[]
for i,k in enumerate(zip(z.b,z.pieces,z.plies)):
    l=g.get(k)
    if l: ci.append(l.pop(rng.integers(len(l))));zi.append(i)
zz=z.iloc[zi].copy();cc=c.loc[ci].copy();print('matched',len(zz))
def mob(r):
    b=chess.Board(r.FEN);ms=r.Moves if not isinstance(r.Moves,str) else r.Moves.split();best=99;ch=0
    for j,m in enumerate(ms):
        b.push_uci(m)
        if j%2==1 and j<len(ms)-1:
            if not b.is_check(): best=min(best,b.legal_moves.count())
    return best
s=min(6000,len(zz));ix=rng.choice(len(zz),s,replace=False)
a=np.array([mob(r) for r in zz.iloc[ix].itertuples()]);b=np.array([mob(r) for r in cc.iloc[ix].itertuples()])
ok=(a<99)&(b<99);A,B=a[ok],b[ok];print('pairs with a quiet defender turn',ok.sum(),'median moves',np.median(A),np.median(B),'zug fewer',(A<B).mean(),'tie',(A==B).mean())
o='puzzles/';os.makedirs(o,exist_ok=True)
for t,nm in((z,'zugzwang'),(cc,'matched_controls')):
    t=t.drop(columns='b').copy();
    for q in('Moves','Themes'):t[q]=t[q].map(lambda v:v if isinstance(v,str) else ' '.join(v))
    t.to_csv(f'{o}/{nm}.csv.gz',index=False)
