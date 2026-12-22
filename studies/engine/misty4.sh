#!/bin/bash
# one block of 5 games of E16's Misty part: misty4.sh depth offset
export FOG_SO=/tmp/fogs.so OMP_NUM_THREADS=1 FOG_DEV=40 FOG_DEPTH=$1; K=0; [ $1 -gt 1 ] && K=8
FOG_PLAN=0,0,0,0,0,0,0,0,0,0,0,$K python vs_misty.py h_d$1.jsonl 5 0.05 $((31100000+$2)) 200 > h_d$1_$2.log 2>&1
