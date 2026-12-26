#!/bin/bash
# E22c, 5 games: misty6.sh with|without seed
export FOG_NET=../../../engine/nets/net2.npz FOG_SO=/tmp/fogG.so OMP_NUM_THREADS=1 FOG_DEV=40 FOG_DEPTH=3; W=0; [ $1 = with ] && W=2
FOG_PLAN=0,0,0,0,0,0,0,0,0,0,0,8,$W,-200 python vs_misty.py k_$1.jsonl 5 0.05 $2 200 > k_$1_$2.log 2>&1
