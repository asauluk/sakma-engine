"""E22: train the danger network. dtrain.py out.npz init.npz epochs lr train files...  Learns every attacked square, with extra weight on our king's square."""
import sys,time,numpy as np,torch,torch.nn.functional as Fn; from train import Net,CH,LAY
def load(fs):
    d=[np.load(x) for x in fs];return np.concatenate([q['X'] for q in d]),np.concatenate([np.unpackbits(q['Y'],axis=1) for q in d]),np.concatenate([q['M'] for q in d])
if __name__=='__main__':
    out,init,ep,lr=sys.argv[1],sys.argv[2],int(sys.argv[3]),float(sys.argv[4]);torch.manual_seed(0);X,Y,M=load(sys.argv[5:]);n=len(X);B=256
    net=Net();net.load_flat(np.load(init)['w']);opt=torch.optim.AdamW(net.parameters(),lr=lr,weight_decay=1e-4);S=ep*(n//B);sch=torch.optim.lr_scheduler.OneCycleLR(opt,lr,total_steps=S+1,pct_start=.15);rng=np.random.default_rng(0);t0=time.time()
    for e in range(ep):
        p=rng.permutation(n);a=b=0
        for k in range(n//B):
            j=np.sort(p[k*B:k*B+B]);x=torch.from_numpy(X[j]).float().div_(255).view(-1,31,8,8);y=torch.from_numpy(Y[j].astype(np.int64));kq=torch.from_numpy(M[j,0].astype(np.int64))
            o=net(x).flatten(2);l=Fn.cross_entropy(o,y,reduction='none');lk=l[torch.arange(B),kq].mean();loss=l.mean()+3*lk;opt.zero_grad(set_to_none=True);loss.backward();opt.step();sch.step();a+=l.mean().item();b+=lk.item()
            if time.time()-t0>40 and e==0 and k==200:print('ms a step',(time.time()-t0)*5,flush=True)
        print(f'epoch {e} map {a/(k+1):.4f} king {b/(k+1):.4f} {time.time()-t0:.0f}s',flush=True)
    np.savez(out,w=net.flat(),ch=CH,layers=LAY)
