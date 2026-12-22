from fog import *; import sys
load_net(NETS+'/net1.npz',0);B=lambda **a:player('learned',samples=12,depth=1,**a);T=2 # half the cores: a timed match is running
if sys.argv[1]=='count':
    o=np.concatenate([match(B(),B(),500,seed=140000000,threads=T,rand_plies=2)]);c=o[:,14]
    print('castles at all %.2f, by move 7 %.2f, by move 10 %.2f, by move 15 %.2f'%((c>=0).mean(),((c>=0)&(c<14)).mean(),((c>=0)&(c<20)).mean(),((c>=0)&(c<30)).mean()),'king still in the centre at move 7: %.2f'%((o[:,16]<0)|(o[:,16]>=14)).mean())
    for n,k,e in (('castled by move 7',(c>=0)&(c<14),0),('castled moves 8-15',(c>=14)&(c<30),30),('not castled by move 15',(c<0)|(c>=30),30)):
        q=o[k&(o[:,1]>=30)];print('  %-24s score %.3f (%d games of 15+ moves)'%(n,((q[:,0]+1)/2).mean(),len(q)))
else:
    for d in (15,40,80): o=match(B(dev=d),B(),300,seed=141000000+d,threads=T,rand_plies=2);print('opening reward',d,'score %.3f [%.3f %.3f]'%score(o)[:3],'castles by move 7 %.2f'%((o[:,14]>=0)&(o[:,14]<14)).mean(),'by move 12 %.2f'%((o[:,14]>=0)&(o[:,14]<24)).mean(),flush=True)
