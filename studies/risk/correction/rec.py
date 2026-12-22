from fogr import *
np.save('val.npy',dump(player(net=1),300,304_000_000,.4));print('val');np.save('train.npy',dump(player(net=1),1500,303_000_000,.3));print('train')
