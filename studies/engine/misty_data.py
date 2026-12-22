"""Training rows from saved Misty games: what our side saw, and where Misty's pieces really were."""
import json,sys; from fog import *
buf=np.zeros(256,np.int32);bd=np.zeros(64,np.int32);x=np.zeros(NF*64,np.float32);X=[];Y=[]
for p in sys.argv[2:]:
    for l in open(p):
        g=json.loads(l);L.g_new();s=1 if g['ours_white'] else -1
        for u in g['moves'].split():
            if L.g_stm()==s: L.g_features(s,f(x));L.g_board(i(bd));X.append((x*255+.5).astype(np.uint8));b=bd if s>0 else -bd.reshape(8,8)[::-1].ravel();Y.append(np.where(b<0,-b,0).astype(np.uint8))
            n=L.g_moves(i(buf));w=(ord(u[0])-97+8*(int(u[1])-1))|(ord(u[2])-97+8*(int(u[3])-1))<<6|(' nbrq'.index(u[4])+1 if len(u)>4 else 0)<<12;L.g_play(int(np.where(buf[:n]==w)[0][0]))
X=np.stack(X).reshape(-1,NF,64);Y=np.stack(Y);k=int(sys.argv[1]);r=np.random.default_rng(0)
d=np.load('/tmp/data_l1.npz');j=r.choice(len(d['X']),12000,False) # keep general knowledge: 12,000 self-play rows, Misty rows repeated k times
np.savez('/tmp/data_misty.npz',X=np.concatenate([np.repeat(X,k,0),d['X'][j]]),Y=np.concatenate([np.repeat(Y,k,0),d['Y'][j]]));print(len(X),'Misty rows')
