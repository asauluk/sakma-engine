"""Check fog.cpp against OpenSpiel dark_chess: legal moves, both players' views, captures of the king."""
import pyspiel,numpy as np,random,ctypes as C,collections
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from fog import *
g=pyspiel.load_game("dark_chess"); L.g_new.restype=None; buf=np.zeros(256,np.int32);bd=np.zeros(64,np.int32);v=np.zeros(64,np.int32);m=np.zeros(64,np.int32)
sym=".PNBRQK"; bad=collections.Counter();ex={}; plies=0; ends=collections.Counter()
def expand(o):
    r=o.split(' ')[0].split('/');out=[]
    for row in r[::-1]:
        for ch in row: out+=['.']*int(ch) if ch.isdigit() else [ch]
    return out
def ours():
    n=L.g_moves(i(buf)); return n
random.seed(5)
for G in range(400):
    s=g.new_initial_state();L.g_new()
    while not s.is_terminal():
        if L.g_over(): bad['we end early']+=1;break
        plies+=1; L.g_board(i(bd)); n=L.g_moves(i(buf))
        # compare by resulting board (placement) of every legal move
        for side,pl in ((1,1),(-1,0)):
            L.g_view(side,i(v),i(m)); o=expand(s.observation_string(pl))
            mine=[('?' if not v[q] else '.' if bd[q]==0 else (sym[bd[q]] if bd[q]>0 else sym[-bd[q]].lower())) for q in range(64)]
            if mine!=o:
                bad['view']+=1; ex.setdefault('view',(str(s),s.observation_string(pl),side,[(q,a,b) for q,(a,b) in enumerate(zip(mine,o)) if a!=b]))
        acts=s.legal_actions(); 
        a=random.choice(acts); 
        if len(acts)!=n: bad['count']+=1; ex.setdefault('count',(str(s),len(acts),n))
        t=s.clone(); t.apply_action(a); want=expand(str(t))
        ok=False
        for k in range(n):
            f0,t0,pr=buf[k]&63,buf[k]>>6&63,buf[k]>>12
            b=bd.copy();p=b[f0];b[f0]=0
            if abs(p)==1 and bd[t0]==0 and (f0^t0)&7: b[t0-8*np.sign(p)]=0
            b[t0]=pr*np.sign(p) if pr else p
            if abs(p)==6 and abs(t0-f0)==2: h=f0&56; (b.__setitem__(h+7,0),b.__setitem__(h+5,4*np.sign(p))) if t0&7==6 else (b.__setitem__(h,0),b.__setitem__(h+3,4*np.sign(p)))
            if [('.' if x==0 else sym[x] if x>0 else sym[-x].lower()) for x in b]==want: ok=True;break
        if not ok: bad['move missing']+=1; ex.setdefault('mm',(str(s),s.action_to_string(a)));break
        L.g_play(k); s.apply_action(a)
    if s.is_terminal(): 
        ends[(s.returns()[1],L.g_over(),L.g_res())]+=1
print(plies,dict(bad),dict(ends));print(ex)
