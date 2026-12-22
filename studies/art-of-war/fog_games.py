"""Fog of war games between two equal players, moves only. Prints only counts, size and checksum.
Usage: FOG_SO=... python fog_games.py FOGDIR OUT.npz GAMES SEED   (4 random opening plies; style drawn per game, same for both sides)"""
import sys,os,hashlib,multiprocessing as mp;sys.path.insert(0,sys.argv[1])
import numpy as np;import fog as E
OUT,N,SEED=sys.argv[2],int(sys.argv[3]),int(sys.argv[4])
STYLE=[(1.,4.,4.,6.),(1.,8.,2.,3.),(1.2,3.,3.,15.),(1.,4.,12.,6.)]
def init():E.load_net(sys.argv[1]+'/net1.npz',0)
def game(k):
    r=np.random.default_rng(SEED+k);w=np.array([*STYLE[k%4],.004,.03,0,0,0,40,0,0,0,0],np.float32);mv=np.zeros(256,np.int32);E.L.g_new();m=[]
    while not E.L.g_over():
        n=E.L.g_moves(E.i(mv));i=int(r.integers(n)) if len(m)<4 else E.L.g_think(4,0,16,1,E.f(w),int(r.integers(1,2**31-1)));m.append(int(mv[i]));E.L.g_play(i)
    return k%4,E.L.g_res(),m
if __name__=='__main__':
    assert not os.path.exists(OUT),'already made'
    with mp.Pool(3,init) as P:R=P.map(game,range(N),chunksize=20)
    np.savez_compressed(OUT,style=np.array([r[0] for r in R],np.int8),res=np.array([r[1] for r in R],np.int8),start=np.cumsum([0]+[len(r[2]) for r in R]),moves=np.concatenate([r[2] for r in R]).astype(np.int32))
    print(N,'games,',os.path.getsize(OUT),'bytes, sha256',hashlib.sha256(open(OUT,'rb').read()).hexdigest())
