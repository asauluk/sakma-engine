# E14: no rule, opening rule, opening rule plus switching aims, against Misty on the same seeds
import json,numpy as np
R=lambda f:{g['seed']:g for g in map(json.loads,open(f)) if g['ours'] is not None}
r=np.random.default_rng(0);ci=lambda x:'%.3f [%.3f %.3f]'%(np.mean(x),*np.quantile(r.choice(x,(10000,len(x))).mean(1),[.025,.975]))
G={n:R(f'g_{n}.jsonl') for n in('none','dev','aims')};D=lambda a,b:np.array([a[s]['ours']-b[s]['ours'] for s in sorted(set(a)&set(b))])
for n,g in G.items():
    v=list(g.values());x=np.array([z['ours'] for z in v]);print('%-5s'%n,len(v),ci(x),'W %d D %d'%((x==1).sum(),(x==.5).sum()),'king lost by ply 35: %.2f'%np.mean([z['ours']==0 and z['plies']<=35 for z in v]),'plies %d'%np.mean([z['plies'] for z in v]))
new=D(G['dev'],G['none']);f={n:R(f'f_{n}.jsonl') for n in('gen','stud','dev','both')};k=sorted(set.intersection(*[set(v) for v in f.values()]))
old=np.array([(f['dev'][s]['ours']+f['both'][s]['ours']-f['gen'][s]['ours']-f['stud'][s]['ours'])/2 for s in k])
print('(a) opening rule v none: new',len(new),ci(new),'| old',len(old),ci(old),'| pooled',ci(np.concatenate([new,old])))
x=D(G['aims'],G['dev']);print('(b) switching v opening rule',len(x),ci(x))
