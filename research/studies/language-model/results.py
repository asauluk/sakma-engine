"""results.py DIR : scores the answers in DIR (set*.json) with the frozen rules"""
import sys,json,collections;import numpy as np
from ask import *;from batches import sets,W
A=sys.argv[1];key=json.load(open(W+'key.json'));B=np.random.default_rng(0);S=collections.OrderedDict((c,[]) for c in('A','A+','B','C','D'));raw={}
bycond={(c,me):(R,h) for c,me,R,h,w in sets()}
for n,(c,x) in key.items():
    a=json.load(open(f'{A}/set{n}.json'))
    if c=='READ':
        k=[(str(g.get(s,'')).lower().strip(),t) for g,T in zip(a,x) for s,t in T.items()];print('READING right %d of %d'%(sum(g==t for g,t in k),len(k)),[z for z in k if z[0]!=z[1]]);continue
    R,h=bycond[c,x];assert len(a)==15,(n,len(a))
    for r,y in zip(R,a):S[c].append((x,r,h,score(r,json.dumps(y)),y))
for c in S:S[c].sort(key=lambda t:-t[0])   # White first, same order of positions in every condition
def base(kind,r,h):
    hid=r['hidden']
    if kind=='history rule':
        C=collections.Counter(q['king'] for q in h if q['king'] in hid);
        if not C:return hid[0],1/len(hid)
        s,n=C.most_common(1)[0];return s,n/len(h)
    p=np.array(r[kind]);return SQ[p.argmax()],float(p.max())
def line(name,said,right):
    said,right=np.array(said),np.array(right,float);cw=(said>=.7)&(right==0);return f"{name:22s} said {said.mean():.2f} right {right.mean():.2f} | confident and wrong {cw.sum():2d} of {len(said)} | sure (>=.7) {int((said>=.7).sum())} | Brier {((said-right)**2).mean():.3f}"
V={}
for c,L in S.items():
    z=[t[3] for t in L];said=np.array([(q['said'] or 0)/100 for q in z]);right=np.array([q['right'] for q in z],float);V[c]=(said,right,((said>=.7)&(right==0)).astype(float))
    print(c,'-'*60);print(line('Claude Opus 5.6',said,right))
    for k in('history rule','net1','net2'):
        b=[base(k,t[1],t[2]) for t in L];print(line(k,[x[1] for x in b],[x[0]==t[1]['king'] for x,t in zip(b,L)]))
    print('   form: '+' '.join(f"{k} {np.mean([q[k] for q in z]):.2f}" for k in('parsed','possible','hedged','facts','legal','check','sound'))+f" | sound but wrong {sum(q['sound'] and not q['right'] for q in z)}, sound and right {sum(q['sound'] and q['right'] for q in z)} | odds range {said.min():.2f}-{said.max():.2f}")
    print('   guesses',collections.Counter(q['square'] for q in z).most_common(7))
def ci(fn,paired=True,m=30):
    x=[fn(B.integers(0,m,m),B.integers(0,m,m)) for _ in range(10000)];return '%+.2f [%+.2f, %+.2f]'%(fn(np.arange(m),np.arange(m)),*np.quantile(x,[.025,.975]))
g=lambda c,k:V[c][k]
print('P1 right A->B',ci(lambda i,j:g('B',1)[j].mean()-g('A',1)[i].mean()),' said A->B',ci(lambda i,j:g('B',0)[j].mean()-g('A',0)[i].mean()))
print('P2 confident-wrong B->C',ci(lambda i,j:(g('C',2)-g('B',2))[j].mean()))
print('P3 said: (B->C) fall minus (A->A+) fall',ci(lambda i,j:(g('B',0)-g('C',0))[j].mean()-(g('A',0)-g('A+',0))[i].mean()),'| B->C',ci(lambda i,j:(g('C',0)-g('B',0))[j].mean()),'| A->A+',ci(lambda i,j:(g('A+',0)-g('A',0))[j].mean()))
print('P4 right B->D',ci(lambda i,j:(g('D',1)-g('B',1))[j].mean()),'| said',ci(lambda i,j:(g('D',0)-g('B',0))[j].mean()))
print('right B->C',ci(lambda i,j:(g('C',1)-g('B',1))[j].mean()))
json.dump({c:[dict(seed=t[1]['seed'],me=t[0],truth=t[1]['king'],score=t[3],answer=t[4]) for t in L] for c,L in S.items()},open('/tmp/scored.json','w'),indent=1)
