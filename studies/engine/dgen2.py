"""E22 rows: dgen.py out.npz seed games rows rate"""
import sys,time; from fog import *
load_net(NETS+'/net2.npz',0);t=time.time();out,seed,N,cap,rate=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),float(sys.argv[5]);L.set_danger_rows(1);CR=np.zeros((cap,12),np.int32);L.set_class_rows(i(CR))
p=player("learned",samples=12,depth=1,dev=40);o,X,Y=match(p,p,N,seed=seed,rec=rate,cap=cap,rand_plies=2);M=Y[:,:7]>>1;Y&=1;d=Y[np.arange(len(Y)),M[:,0]];np.savez(out,X=X,Y=np.packbits(Y,axis=1),M=M,C=CR[:len(X)]);print(len(X),"rows, king in danger %.3f, after the best move %.3f, squares attacked %.2f"%(d.mean(),d[M[:,5]==0].mean(),Y.mean()),"%.0fs"%(time.time()-t),flush=True)
