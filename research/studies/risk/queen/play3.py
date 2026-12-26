"""play3.py GAMES SEED arm...: three moves ahead, saved in parts of 100 games"""
import sys,os,time;os.environ['FOG_SO']=os.environ.get('FOG_SO','/tmp/fog3.so');from fog import *
load_net(D+'/../../../../engine/nets/net2.npz',0);os.makedirs('res',exist_ok=True)
def P(rc=0.,rb=0.): return np.concatenate([player('learned',samples=16,dev=40,depth=3,keep=8,danger=2.,dnet=-200),[rc,rb]]).astype(np.float32)
ARMS={'neutral':(0,0),'bold.5':(-.5,0),'caut.5':(.5,0),'caut1':(1,0),'behindbold':(0,-.5),'behindcaut':(0,.5)}
if __name__=='__main__':
    n,s=int(sys.argv[1]),int(sys.argv[2]);assert 300_000_000<=s<390_000_000
    for a in sys.argv[3:]:
        t=time.time();O=[]
        for k in range(n//100):
            p=f'res/{a}_{s}_{k}.npy'
            if not os.path.exists(p): np.save(p,match(P(*ARMS[a]),P(),100,seed=s+50*k,rand_plies=2))
            O.append(np.load(p))
        o=np.concatenate(O);print('%-10s %.3f [%.3f %.3f]'%(a,*score(o)[:3]),'draws %.2f plies %.0f games %d %.0fs'%((o[:,0]==0).mean(),o[:,1].mean(),len(o),time.time()-t),flush=True)
