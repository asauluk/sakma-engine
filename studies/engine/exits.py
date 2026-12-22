import sys,time; from fog import *
load_net(NETS+'/net1.npz',0);L.set_diag(1);L.set_squeeze(13);K_=lambda kind:lambda **a:player(kind,samples=12,depth=1,dev=40,**a)
def show(n,o):
    e=o[:,18:].sum(0);print('%-34s score %.3f [%.3f %.3f]'%(n,*score(o)[:3]),'| boxed turns a game: sealed %.2f, false exit %.2f'%(e[0]/len(o),e[1]/len(o)),'| king steps: %.2f, %.2f'%(e[2]/max(1,e[0]),e[3]/max(1,e[1])),'| won within 10 moves: %.2f, %.2f'%(e[4]/max(1,e[0]),e[5]/max(1,e[1])),flush=True);return e
if __name__=='__main__':
    P=K_('learned');t=time.time()
    show('balanced v itself',match(P(),P(),240,seed=160000000,rand_plies=2))
    for c,w in ((15,0),(40,0),(15,60),(15,150),(40,150)): show(f'close {c} false {w} v balanced',match(P(close=c,false=w),P(),240,seed=161000000,rand_plies=2))
    print(time.time()-t)
