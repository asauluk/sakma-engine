"""alarm.py cal | test. cal sets and freezes the thresholds, test scores everything once."""
import sys,json;import numpy as np
BINS=np.array([16,32,56]);K=.25;rng=np.random.default_rng(0)
def load(k):
    z=np.load('games/'+k.replace(' ','_')+'.npz');return z['R'].astype(float),z['o']
def turnbins(R): return np.searchsorted(BINS,R[:,1],side='right')
def usual(R): # mean per stage: excess surprise on new squares, doubt, excess surprise on all hidden squares
    b=turnbins(R);return [[c[b==j].mean() for j in range(4)] for c in (R[:,3]-R[:,4],R[:,5],R[:,7]-R[:,8])]
def pergame(R,o,u):
    b=turnbins(R);g=R[:,0].astype(int);n=len(o);u=np.array(u);nt=np.maximum(np.bincount(g,minlength=n),1)
    sig=np.bincount(g,R[:,3]-R[:,4]-u[0][b],n);dbt=np.bincount(g,R[:,5]-u[1][b],n)/nt;orc=np.bincount(g,R[:,7]-R[:,8]-u[2][b],n)
    return dict(alarm=sig,doubt=dbt,result=-o[:,0].astype(float),truth=orc)
def runs(z,L,B=2000):
    ix=np.array([rng.permutation(len(z))[:L] for _ in range(B)]);C=np.zeros(B);M=np.zeros((B,L))
    for t in range(L): C=np.maximum(0,C+z[ix[:,t]]-K);M[:,t]=C
    return M
def first(M,h):
    hit=M>h;return np.where(hit.any(1),hit.argmax(1)+1,10**6)
if sys.argv[1]=='cal':
    F={}
    for ob in ('new','old'):
        R,o=load('cal_'+ob);u=usual(R);s=pergame(R,o,u);F[ob]=dict(usual=u,loss=R[:,7].sum()/R[:,6].sum(),m={},sd={},h={})
        for k,v in s.items():
            F[ob]['m'][k]=v.mean();F[ob]['sd'][k]=v.std();F[ob]['h'][k]=float(np.quantile(runs((v-v.mean())/v.std(),100).max(1),.95))
        print(ob,F[ob])
    json.dump(F,open('frozen.json','w'));sys.exit()
F=json.load(open('frozen.json'))
from collections import OrderedDict
cases=['known_new','known_old','PAST old v castling','no move 7 rule','right wing','left wing','squeeze','three ahead','sacrifice first','random guesser','32 boards (harmless)']
def gap(R):
    n=int(R[:,0].max())+1;g=R[:,0].astype(int);return np.bincount(g,R[:,7]-R[:,8],n),np.bincount(g,R[:,6],n)
out={}
for k in cases:
    ob='old' if 'old' in k else 'new';f=F[ob];R,o=load(k);s=pergame(R,o,f['usual']);a,b=gap(R);a0,b0=gap(load('known_'+ob)[0])
    bs=[]
    for _ in range(2000):
        i=rng.integers(0,len(a),len(a));j=rng.integers(0,len(a0),len(a0));bs.append(a[i].sum()/b[i].sum()-a0[j].sum()/b0[j].sum())
    d=a.sum()/b.sum()-a0.sum()/b0.sum();lo,hi=np.quantile(bs,[.025,.975]);loss=load('known_'+ob)[0];base=loss[:,7].sum()/loss[:,6].sum()
    hid=R[:,11]>0;c=hid&(R[:,9]>.45)&(R[:,9]<.95)
    r=dict(score=float(((o[:,0]+1)/2).mean()),rise=d,lo=lo,hi=hi,rel=d/base,stale=bool(lo>0 and d>=.05*base),king=float(R[c,10].mean()),kingsaid=float(R[c,9].mean()),nk=int(c.sum()),z=float((s['alarm'].mean()-f['m']['alarm'])/f['sd']['alarm']),turns=float(len(R)/len(o)))
    for w in ('alarm','result','doubt','truth'):
        t=first(runs((s[w]-f['m'][w])/f['sd'][w],100),f['h'][w]);r[w]=dict(by50=float((t<=50).mean()),by100=float((t<=100).mean()),median=float(min(np.median(t),101)))
    out[k]=r
    print(f"{k:22s} score {r['score']:.3f} | true staleness {d:+.4f} [{lo:+.4f} {hi:+.4f}] = {100*r['rel']:+.1f}% {'STALE' if r['stale'] else ''} | king right {r['king']:.2f}, said {r['kingsaid']:.2f} (n={r['nk']}) | signal z {r['z']:+.2f}")
    print('     '+' | '.join(f"{w}: by 50 {r[w]['by50']:.2f}, by 100 {r[w]['by100']:.2f}, median {r[w]['median']:.0f}" for w in ('alarm','result','doubt','truth')))
P=out['PAST old v castling'];st=[k for k in cases[2:] if out[k]['stale']];w=[out[k]['alarm']['median']<out[k]['result']['median'] for k in st]
print('P1',P['alarm']['by50'],P['alarm']['by50']>=.8);fa=[out[k]['alarm']['by100'] for k in cases[:2]];print('P2',fa,max(fa)<=.1);print('P3',dict(zip(st,w)),bool(st) and np.mean(w)>=2/3);print('P4 doubt by 50',P['doubt']['by50'],P['doubt']['by50']<.5)
x=[out[k]['rel'] for k in cases[2:]];y=[out[k]['z'] for k in cases[2:]];rk=lambda v:np.argsort(np.argsort(v));print('rank link of signal with true staleness',np.corrcoef(rk(x),rk(y))[0,1])
json.dump(out,open('results.json','w'),indent=1)
