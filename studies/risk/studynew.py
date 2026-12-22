"""R11: 600 games of the repaired engine with the fog lifted"""
from fogr import *
R,P,T=study(player(net=1),600,302000000,ref=128);np.savez_compressed('study_new.npz',R=R,P=P,T=T);print(len(R),'turns')
