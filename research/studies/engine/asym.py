import sys; from fog import *
FULL=lambda d:player('cheat',depth=d); load_net(NETS+'/net1.npz',0); B=player('learned',samples=10,depth=1); out=[];cfg=[]
def go(name,a,b,n,seed,h=(0,0,0),rp=4):
    handicap(*h);o=match(a,b,n,seed=seed,rand_plies=rp);print('%-30s %.3f [%.3f %.3f]'%(name,*score(o)[:3]),flush=True);return o
if sys.argv[1]=='check':
    for a,b,n in ((2,1,1000),(3,2,500),(4,3,120)): go(f'depth {a} v depth {b}',FULL(a),FULL(b),n,110000000)
    for d,n in ((1,2000),(2,1200),(3,400)): go(f'pawn down, both depth {d}',FULL(d),FULL(d),n,111000000,(1,0,0))
    for d,n in ((1,2000),(2,1200),(3,400)): go(f'5% double moves, both depth {d}',FULL(d),FULL(d),n,112000000,(0,.05,0))
else:
    for p,nm in ((1,'pawn'),(2,'knight'),(4,'rook'),(5,'queen')):
        for kind,G in (('tempo',(0,.05,.1,.2,.3,.5)),('sight',(.05,.1,.2,.35,.6))):
            for g in G:
                h=(p,g,0) if kind=='tempo' else (p,0,g); o=go(f'{nm} down, {kind} {g}',B,B,240,120000000+len(cfg)*1000,h,2); out.append(o);cfg+=[h]*len(o)
    np.savez('/tmp/asym.npz',o=np.concatenate(out),h=np.array(cfg))
