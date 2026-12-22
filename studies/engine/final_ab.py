import json,numpy as np
R=lambda f:{g['seed']:g for g in map(json.loads,open(f)) if g['ours'] is not None}
a={n:R(f'f_{n}.jsonl') for n in('gen','stud','dev','both')};r=np.random.default_rng(0);ci=lambda x:'%.3f [%.3f %.3f]'%(np.mean(x),*np.quantile(r.choice(x,(5000,len(x))).mean(1),[.025,.975]))
k=sorted(set.intersection(*[set(v) for v in a.values()]));print('seeds played by all four',len(k),'| games finished',{n:len(v) for n,v in a.items()})
S={n:np.array([a[n][s]['ours'] for s in k]) for n in a}
for n in a: print(' ',n,ci(S[n]),'king lost by ply 35: %.2f'%np.mean([a[n][s]['ours']==0 and a[n][s]['plies']<=35 for s in k]),'W',(S[n]==1).sum(),'D',(S[n]==.5).sum())
st=(S['stud']+S['both']-S['gen']-S['dev'])/2;dv=(S['dev']+S['both']-S['gen']-S['stud'])/2
g,m=R('mgen.jsonl'),R('mstud.jsonl');old=np.array([m[s]['ours']-g[s]['ours'] for s in sorted(set(g)&set(m))])
print('opening rule effect',ci(dv));print('studying Misty, new seeds',ci(st),'| first match',ci(old))
b=[(r.choice(st,len(st)).mean()*len(st)+r.choice(old,len(old)).mean()*len(old))/(len(st)+len(old)) for _ in range(5000)];print('studying Misty, pooled %.3f [%.3f %.3f]'%((st.sum()+old.sum())/(len(st)+len(old)),*np.quantile(b,[.025,.975])))
for n in a: print('  all finished games',n,ci(np.array([v['ours'] for v in a[n].values()])))
