while pgrep -f r0.py >/dev/null; do sleep 1; done
mkdir -p res
python3 run.py 2000 310000000 caut.25 caut.5 caut1 bold.25 bold.5 steep300 flat1200 > r2.log 2>&1
python3 gen2.py > gen2.log 2>&1
cp ../../../engine/train.py . ; python3 train.py net_new.npz net1.npz 3 0.002 /tmp/data_new.npz > train.log 2>&1
python3 fam.py 6000 320000000 0 1 2 3 4 > r4.log 2>&1
