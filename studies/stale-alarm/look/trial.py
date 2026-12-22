"""development trial: frequencies only, no engine scores and no alarm results are looked at"""
from look import *
for net in (1,0):
  for d,mp in ((.02,.3),(.05,.3),(.1,.3),(.1,.15),(.2,.3)):
    R,o=look(net,E(net),d,60,418_520_000,minp=mp);c=R[:,2]>.45;s=R[:,5]>0
    print('net',net+1,'limit',d,'min chance',mp,'looks/game %.2f'%(s.sum()/60),'saw it %.2f'%R[s,4].mean(),'value given up/game %.3f'%(R[s,6].sum()/60),'checks/game %.2f'%((c&(R[:,4]>0)).sum()/60),flush=True)
