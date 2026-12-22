python3 fam.py 6000 320000000 0 1 2 3 4 > r4.log 2>&1
python3 run.py 2000 360000000 scout0.01+:neutral+ scout0.03+:neutral+ scoutsight0.01+:neutral+ scoutsight0.03+:neutral+ scoutrisk0.01+:neutral+ scoutrisk0.03+:neutral+ > r5.log 2>&1
python3 - <<'P'
from fogr import *
R,P,T=study(player(net=1),600,302000000,ref=128);np.savez_compressed('study_new.npz',R=R,P=P,T=T)
P
