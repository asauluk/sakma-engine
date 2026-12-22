set -e; 
python train.py /tmp/net0.npz - 5 2e-3 /tmp/data_u1.npz /tmp/data_u2.npz
python - <<'P'
from fog import *; import torch; from train import Net
load_net(NETS+'/net0.npz',0); d=np.load('/tmp/data_u2.npz'); x=(d['X'][:5]/255).astype(np.float32); n=Net(); n.load_flat(np.load(NETS+'/net0.npz')['w'])
t=torch.softmax(n(torch.from_numpy(x).view(-1,31,8,8)),1).detach().numpy().reshape(5,7,64); o=np.zeros((7,64),np.float32); L.net_forward(0,f(x[0].copy()),f(o)); print('C++ vs torch max diff',abs(o-t[0]).max())
print('net0 v uniform',score(match(player('learned',depth=1),player('uniform',depth=1),300,seed=77)))
P
python gen.py l1 3000000 3000 learned 0 learned 0 /tmp/net0.npz
python train.py /tmp/net1.npz /tmp/net0.npz 5 1.5e-3 /tmp/data_u2.npz /tmp/data_l1.npz
echo DONE
