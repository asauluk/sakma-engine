"""train.py out.npz init(or -) epochs lr data1.npz [data2 ...]  Runs on CPU, NVIDIA or Apple (mps)."""
import sys,time,numpy as np,torch,torch.nn as nn,torch.nn.functional as Fn
CH,LAY=48,6
class Net(nn.Module):
    def __init__(s):
        super().__init__(); s.c=nn.ModuleList([nn.Conv2d(31 if l==0 else CH,CH,3,padding=1) for l in range(LAY)]); s.o=nn.Conv2d(CH,7,1)
    def forward(s,x):
        for l,c in enumerate(s.c): y=Fn.relu(c(x)); x=y if l==0 else x+y
        return s.o(x)
    def flat(s): return np.concatenate([p.detach().cpu().numpy().ravel() for m in [*s.c,s.o] for p in (m.weight,m.bias)]).astype(np.float32)
    def load_flat(s,w):
        k=0
        for m in [*s.c,s.o]:
            for p in (m.weight,m.bias): n=p.numel(); p.data.copy_(torch.tensor(w[k:k+n]).view_as(p)); k+=n
def hidden_loss(out,x,y): # only squares the player cannot see
    h=(x[:,12]<.5); l=Fn.cross_entropy(out,y,reduction='none'); return (l*h).sum()/h.sum()
if __name__=='__main__':
    out,init,ep,lr=sys.argv[1],sys.argv[2],int(sys.argv[3]),float(sys.argv[4]); torch.manual_seed(0)
    dev='cuda' if torch.cuda.is_available() else 'mps' if torch.backends.mps.is_available() else 'cpu'
    d=[np.load(p) for p in sys.argv[5:]]; X=np.concatenate([q['X'] for q in d]);Y=np.concatenate([q['Y'] for q in d]); n=len(X)
    # rows arrive roughly in game order, so the last 1/20 of every file block is held out instead of random rows
    val=(np.arange(n)//500)%20==19; tr=np.where(~val)[0]; va=np.where(val)[0]
    net=Net().to(dev)
    if init!='-': net.load_flat(np.load(init)['w'])
    opt=torch.optim.AdamW(net.parameters(),lr=lr,weight_decay=1e-4); B=256; steps=ep*(len(tr)//B); sch=torch.optim.lr_scheduler.OneCycleLR(opt,lr,total_steps=steps+1,pct_start=.15)
    get=lambda i:(torch.from_numpy(X[i]).float().div_(255).view(-1,31,8,8).to(dev),torch.from_numpy(Y[i].astype(np.int64)).view(-1,8,8).to(dev))
    def ev():
        net.eval(); t=0
        with torch.no_grad():
            for k in range(0,len(va),1000): x,y=get(va[k:k+1000]); t+=hidden_loss(net(x),x,y).item()*len(x)
        net.train(); return t/len(va)
    t0=time.time(); rng=np.random.default_rng(0)
    for e in range(ep):
        p=rng.permutation(tr); s=0
        for k in range(len(tr)//B):
            x,y=get(np.sort(p[k*B:k*B+B])); l=hidden_loss(net(x),x,y); opt.zero_grad(set_to_none=True); l.backward(); opt.step(); sch.step(); s+=l.item()
        print(f'epoch {e} train {s/(k+1):.4f} held-out {ev():.4f} {time.time()-t0:.0f}s',flush=True)
    np.savez(out,w=net.flat(),ch=CH,layers=LAY)
