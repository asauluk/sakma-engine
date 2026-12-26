# E18c
import json,numpy as np
R=lambda f:{g['seed']:g for g in map(json.loads,open(f))}
r=np.random.default_rng(0);ci=lambda x:'%.3f [%.3f %.3f]'%(np.mean(x),*np.quantile(r.choice(x,(10000,len(x))).mean(1),[.025,.975]))
A={'net1 depth 1':R('h_d1.jsonl'),'net1 depth 3':R('h_d3.jsonl'),'net2 depth 3':R('n2_d3.jsonl')}
for n,g in A.items():
    v=[z for z in g.values() if z['ours'] is not None];x=np.array([z['ours'] for z in v]);print(n,len(v),'crashed',len(g)-len(v),ci(x),'W %d D %d'%((x==1).sum(),(x==.5).sum()),'king lost by ply 35: %.2f'%np.mean([z['ours']==0 and z['plies']<=35 for z in v]))
for a,b in(('net2 depth 3','net1 depth 1'),('net2 depth 3','net1 depth 3')):
    d=np.array([A[a][s]['ours']-A[b][s]['ours'] for s in A[a] if s in A[b] and A[a][s]['ours'] is not None and A[b][s]['ours'] is not None]);print(a,'minus',b,len(d),ci(d))
