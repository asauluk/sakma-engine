import json,numpy as np
G=[json.loads(l) for l in open('misty.jsonl')];r=np.random.default_rng(0);D={a:{g['seed']:g['ours'] for g in G if g['arm']==a and g['ours'] is not None} for a in ('neutral','neutral+')}
k=sorted(set(D['neutral'])&set(D['neutral+']));x=np.array([[D[a][s] for a in D] for s in k]);ci=lambda v:'%.3f [%.3f %.3f]'%(v.mean(),*np.quantile(v[r.integers(0,len(v),(4000,len(v)))].mean(1),[.025,.975]))
print('finished',{a:len(D[a]) for a in D},'crashes',sum(g['ours'] is None for g in G),'paired seeds',len(k));print('old',ci(x[:,0]),'repaired',ci(x[:,1]),'difference',ci(x[:,1]-x[:,0]))
