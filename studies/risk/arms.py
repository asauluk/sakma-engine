"""Named players. All else equal to 'neutral'."""
ARMS={'neutral':{},'bold.5':dict(r=-.5),'bold.25':dict(r=-.25),'caut.25':dict(r=.25),'caut.5':dict(r=.5),'caut1':dict(r=1.),
 'steep300':dict(scale=300.),'flat1200':dict(scale=1200.)}
ARMS.update({f'{n}{w}':dict(sw=w,gate=g,th=t) for w in (.01,.03) for n,g,t in (('scout',0,0.),('scoutsight',1,.0264),('scoutrisk',2,.0998))})
# net 1 = repaired guess (net_new.npz)
ARMS.update({k+'+':dict(v,net=1) for k,v in list(ARMS.items())})
ARMS['behindcaut+']=dict(lev={'behind':.5},net=1)
