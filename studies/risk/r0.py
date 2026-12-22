import sys;from fogr import *
name,games,seed=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);R,P,T=study(player(),games,seed,ref=128);np.savez_compressed(name,R=R,P=P,T=T);print(name,len(R),'turns')
