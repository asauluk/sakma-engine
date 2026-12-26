# Misty part of E16: three moves ahead v one, same seeds
import json,numpy as np
R=lambda f:{g['seed']:g for g in map(json.loads,open(f))}
r=np.random.default_rng(0);ci=lambda x:'%.3f [%.3f %.3f]'%(np.mean(x),*np.quantile(r.choice(x,(10000,len(x))).mean(1),[.025,.975]))
A={d:R(f'h_d{d}.jsonl') for d in(1,3)}
for d,g in A.items():
    v=[z for z in g.values() if z['ours'] is not None];x=np.array([z['ours'] for z in v]);print('depth',d,len(v),'crashed',len(g)-len(v),ci(x),'W %d D %d'%((x==1).sum(),(x==.5).sum()),'king lost by ply 35: %.2f'%np.mean([z['ours']==0 and z['plies']<=35 for z in v]),'ms %d'%np.mean([z['our_ms'] for z in v]))
k=[s for s in A[1] if s in A[3] and A[1][s]['ours'] is not None and A[3][s]['ours'] is not None];print('depth 3 minus depth 1',len(k),ci(np.array([A[3][s]['ours']-A[1][s]['ours'] for s in k])))
