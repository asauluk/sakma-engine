# E22c
import json,numpy as np
R=lambda *fs:{g['seed']:g for f in fs for g in map(json.loads,open(f))}
r=np.random.default_rng(0);ci=lambda x:'%.3f [%.3f %.3f]'%(np.mean(x),*np.quantile(r.choice(x,(10000,len(x))).mean(1),[.025,.975]))
A={'without':R('k_without.jsonl','n2_d3.jsonl'),'with':R('k_with.jsonl')}
for n,g in A.items():
    v=[z for z in g.values() if z['ours'] is not None];x=np.array([z['ours'] for z in v]);print(n,len(v),'crashed',len(g)-len(v),ci(x),'W %d D %d'%((x==1).sum(),(x==.5).sum()),'king lost by ply 35: %.2f'%np.mean([z['ours']==0 and z['plies']<=35 for z in v]),'plies %d ms %d'%(np.mean([z['plies'] for z in v]),np.mean([z['our_ms'] for z in v])))
for n,t in(('all',lambda s:True),('old seeds',lambda s:s<31150000),('new seeds',lambda s:s>31150000)):
    d=np.array([A['with'][s]['ours']-A['without'][s]['ours'] for s in A['with'] if s in A['without'] and t(s) and A['with'][s]['ours'] is not None and A['without'][s]['ours'] is not None]);print('with minus without,',n,len(d),ci(d))
