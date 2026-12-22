from squeeze_dev import *
L.set_squeeze(13);a=match(B(squeeze=40,expose=30),B(),800,seed=70000000);b=match(B(),B(),800,seed=70000000);rep('squeeze style',a);rep('balanced',b)
r=np.random.default_rng(0)
for c,n in ((5,'squeezed turns'),(6,'squeeze then king opened'),(7,'full sequence')):
    d=(a[:,c]-b[:,c]).reshape(-1,2).mean(1);q=d[r.integers(0,len(d),(4000,len(d)))].mean(1);print(n,'difference %.3f [%.3f %.3f]'%(d.mean(),*np.quantile(q,[.025,.975])))
