"""Plays on the games the referee stopped early. resume.py part parts"""
import sys,json; from sf import *
k,K=int(sys.argv[1]),int(sys.argv[2]); G=[json.loads(l) for l in open('/tmp/e24_old.jsonl')]; B=[g for g in G if g['mode']=='normal' and g['end']=='THREEFOLD_REPETITION']
for g in B[k::K]:
    r=normal(g['seed'],int(g['opt'][0]),g['opt'][1],g['moves']); r.update(seed=g['seed'],mode='normal',opt=g['opt'],resumed=1); open('/tmp/res.jsonl','a').write(json.dumps(r)+'\n')
