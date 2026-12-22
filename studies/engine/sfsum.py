import sys,json,collections,numpy as np
G=collections.defaultdict(list)
for f in sys.argv[1:]:
    for l in open(f): r=json.loads(l);G[(r['mode'],' '.join(map(str,r['opt'])))].append(r)
rg=np.random.default_rng(0)
for k,v in sorted(G.items()):
    ok=[r for r in v if r['ours'] is not None];p=collections.defaultdict(list)
    for r in ok:p[r['seed']//2].append(r['ours'])
    q=np.array([np.mean(x) for x in p.values()]);b=q[rg.integers(0,len(q),(10000,len(q)))].mean(1);a=np.array([r['ours'] for r in ok])
    print(k,'n',len(ok),'crash',len(v)-len(ok),'score %.3f [%.3f %.3f] W%d D%d L%d'%(a.mean(),*np.quantile(b,[.025,.975]),(a==1).sum(),(a==.5).sum(),(a==0).sum()),'plies %d'%np.mean([r['plies'] for r in ok]),{x:int(sum(r.get(x,0) for r in ok)) for x in('illegal_first','missing','our_moves','skipped','noboard','mated') if x in ok[0]},'ms',round(np.mean([r['ms'] for r in ok])),round(np.mean([r.get('sf_ms',100) for r in ok])),dict(collections.Counter(r['end'] for r in v)))
