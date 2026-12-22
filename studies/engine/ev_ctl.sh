#!/bin/bash
# ev_ctl.sh piece seed oracle boards games out
EV_PIECE=$1 EV_ORACLE=$3 EV_BOARDS=$4 python ev.py /tmp/$6_$1_$2.npz self:own $2 $5
