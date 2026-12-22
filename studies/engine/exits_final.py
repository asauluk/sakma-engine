from exits import *
P=K_('learned');n=800;o=match(P(close=40,false=150),P(close=40),n,seed=170000000,rand_plies=2);e=show('FOG: false way out v close all',o)
print('squeezed enemy turns %.0f: better off skipping %.3f, no harmless quiet move %.3f | all enemy turns: better off skipping %.3f (%d turns)'%(o[:,5].sum(),e[6]/o[:,5].sum(),e[7]/o[:,5].sum(),e[8]/e[9],e[9]))
w=o[o[:,0]>0];print('plies to win %.0f'%w[:,1].mean(),'| ours lost, plies %.0f'%o[o[:,0]<0][:,1].mean())
C=K_('cheat');show('FULL SIGHT: false way out v close all',match(C(close=40,false=150,temp=.01),C(close=40,temp=.01),1200,seed=171000000,rand_plies=4))
