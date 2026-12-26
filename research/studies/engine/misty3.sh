#!/bin/bash
# one block of 10 games of E14: misty3.sh version offset
export FOG_SO=/tmp/fogi.so OMP_NUM_THREADS=1; case $1 in none) D=0;P=0,0,0,0,0,0,0,0;; dev) D=40;P=0,0,0,0,0,0,0,0;; aims) D=40;P=60,60,20,40,0,1,40,0;; esac
FOG_DEV=$D FOG_PLAN=$P python vs_misty.py g_$1.jsonl 10 0.05 $((31000000+$2)) 200 > g_$1_$2.log 2>&1
