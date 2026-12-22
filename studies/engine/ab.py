import json,sys,numpy as np
a,b=[{g['seed']:g for g in map(json.loads,open(f)) if g['ours'] is not None} for f in sys.argv[1:3]];r=np.random.default_rng(0)
def ci(x): return '%.3f [%.3f %.3f]'%(x.mean(),*np.quantile(r.choice(x,(4000,len(x))).mean(1),[.025,.975]))
k=sorted(set(a)&set(b));x=np.array([a[s]['ours'] for s in k]);y=np.array([b[s]['ours'] for s in k]);print('same seeds:',len(k),'games each |',sys.argv[1],ci(x),'|',sys.argv[2],ci(y),'| difference',ci(y-x))
for n,d in ((sys.argv[1],a),(sys.argv[2],b)): G=[d[s] for s in k];print(' ',n,'W',sum(g['ours']==1 for g in G),'D',sum(g['ours']==.5 for g in G),'king lost by ply 35: %.2f'%np.mean([g['ours']==0 and g['plies']<=35 for g in G]),'ms/move ours %.0f misty %.0f'%tuple(np.mean([[g['our_ms'],g['misty_ms']] for g in G],0)))
