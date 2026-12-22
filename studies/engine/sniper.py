# E17: what a rook and a pawn are worth when unguarded rooks can be sniped, both sides seeing everything
import sys,time,os; from fog import *
P=lambda **a:player('cheat',depth=2,**a); L.set_sniper.argtypes=[C.c_int]
def run(n,a,b,N,seed,snipe,hp=0,hpb=0):
    fn=f'/tmp/s_{n}_{snipe}.npy';t=time.time();st=''
    if not os.path.exists(fn):
        L.set_sniper(snipe);L.set_handicap(hp,C.c_float(0),C.c_float(0));L.set_handicap_b(hpb);np.save(fn,match(a,b,N,seed=seed,rand_plies=4))
    print('%-22s %-7s %.3f [%.3f %.3f] %ds'%(n,'sniper' if snipe else 'normal',*score(np.load(fn))[:3],time.time()-t),flush=True)
def swap(n,N,seed,hp,hpb):
    for z in(0,1): run(n,P(),P(),N,seed,z,hp,hpb)
    pr=lambda z:((np.load(f'/tmp/s_{n}_{z}.npy')[:,0]+1)/2).reshape(-1,2).mean(1); d=pr(1)-pr(0);r=np.random.default_rng(0);b=d[r.integers(0,len(d),(5000,len(d)))].mean(1);print('   sniper minus normal %+.3f [%+.3f %+.3f]'%(d.mean(),*np.quantile(b,[.025,.975])),flush=True)
swap('no rook v no knight',1000,191000000,4,2);swap('no rook v no bishop',1000,191001000,4,3);swap('pawn down',2000,191002000,1,0)
for v in(400,325,250):
    for z in(0,1): run(f'rook valued {v} v 500',P(drook=v-500),P(),1000,191004000,z)
L.set_diag(2);o=(C.c_double*5)()
for z in(0,1):
    L.set_sniper(z);L.set_handicap(0,C.c_float(0),C.c_float(0));L.set_handicap_b(0);match(P(),P(),1000,seed=191006000,rand_plies=4);L.guard_stats(o);t,rk,g,s,n=o;print('sniper' if z else 'normal','rooks guarded %.3f | sole guards per turn %.3f | rooks on board %.2f | rooks sniped per game %.2f'%(g/rk,s/t,rk/t,n/1000),flush=True)
