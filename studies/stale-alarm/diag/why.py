"""After the result, exploratory, development seeds: how often does the favourite king square come into view?"""
import os,sys;os.environ['FOG_SO']='/tmp/fog_diag.so';sys.path.insert(0,'.');sys.path.append('..')
from watch import *
for k,op in (('known opponent',E(0,dev=0.)),('castling opponent',E(0))):
    R,o=watch(observer(0),op,200,418_000_000);h=R[:,11]>0;c=h&(R[:,9]>.45)&(R[:,9]<.95);v=R[:,4]>0
    print(k,'| confident king turns',c.sum(),'right %.2f'%R[c,10].mean(),'| favourite square came into view %.3f'%v[c].mean(),'| right when it did %.2f (n=%d)'%(R[c&v,10].mean(),(c&v).sum()),'| when it did not %.2f'%R[c&~v,10].mean(),'| king seen %.3f of hidden turns'%R[h,5].mean(),'| checks per game %.2f, wrong ones per game %.2f'%((c&v).sum()/200,(c&v&(R[:,10]==0)).sum()/200))
