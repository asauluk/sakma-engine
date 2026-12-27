"""Builds the questions and scores the answers. Vision is recomputed here and checked against the engine's."""
import json,random,re,numpy as np
FILES='abcdefgh';SQ=[c+str(r) for r in range(1,9) for c in FILES];IX={s:k for k,s in enumerate(SQ)};FULL=dict(P='pawn',N='knight',B='bishop',R='rook',Q='queen',K='king')
ST={'N':[(1,2),(2,1),(-1,2),(-2,1),(1,-2),(2,-1),(-1,-2),(-2,-1)],'K':[(a,b) for a in(-1,0,1) for b in(-1,0,1) if a or b],'B':[(1,1),(1,-1),(-1,1),(-1,-1)],'R':[(1,0),(-1,0),(0,1),(0,-1)]};ST['Q']=ST['K']
P=' PNBRQK'
def moves(b,me,castle=0):
    """moves of side me on true board b, and the squares it sees"""
    M=[];V={q for q in range(64) if b[q]*me>0}
    for q in range(64):
        p=b[q]*me
        if p<=0:continue
        r,c=divmod(q,8);k=P[p]
        if k=='P':
            t=q+8*me
            if 0<=t<64:
                if not b[t]:
                    M.append((q,t));V.add(t);t2=t+8*me
                    if r==(1 if me>0 else 6) and not b[t2]:M.append((q,t2));V.add(t2)
                for d in(-1,1):
                    if 0<=c+d<8 and b[t+d]*me<0:M.append((q,t+d));V.add(t+d)
        else:
            for a,e in ST[k]:
                x,y=r+a,c+e
                while 0<=x<8 and 0<=y<8:
                    t=x*8+y
                    if b[t]*me>0:break
                    M.append((q,t));V.add(t)
                    if b[t] or k in'NK':break
                    x+=a;y+=e
    h=0 if me>0 else 56;bit=0 if me>0 else 2
    if b[h+4]==6*me:
        if castle>>bit&1 and b[h+7]==4*me and not b[h+5] and not b[h+6]:M.append((h+4,h+6))
        if castle>>(bit+1)&1 and b[h]==4*me and not any(b[h+1:h+4]):M.append((h+4,h+2))
    return M,V
def after(b,m):
    b=list(b);f,t=m
    if abs(b[f])==6 and abs(f-t)==2:
        a,z=(t+1,t-1) if t>f else (t-2,t+1);b[z]=b[a];b[a]=0
    b[t]=b[f];b[f]=0
    if abs(b[t])==1 and t//8 in(0,7):b[t]*=5
    return b
RULES="""You are analysing a game of fog of war chess. Rules that differ from normal chess: each side sees only its own pieces and the squares its pieces could move to or capture on right now. Everything else is hidden. There is no check or checkmate: you win by capturing the enemy king. Castling is allowed."""
def board(r):
    me=r['me'];own=dict(r['own']);en=dict(r['enemy']);hid=set(r['hidden'])
    L=['  a b c d e f g h']
    for k in range(7,-1,-1):
        L.append(str(k+1)+' '+' '.join((own[s] if me>0 else own[s].lower()) if s in own else (en[s].lower() if me>0 else en[s]) if s in en else '?' if s in hid else '.' for s in SQ[k*8:k*8+8]))
    j=lambda x:', '.join(f"{FULL[p]} {s}" for s,p in x) or 'none'
    t=[f"You play {'White' if me>0 else 'Black'}. It is your move {r['ply']//2+1}. The enemy started with the king on {'e8' if me>0 else 'e1'}.",'','Board (capital letters = White, small = Black, . = you see it is empty, ? = hidden from you):']+L+['','Your pieces: '+j(r['own']),'Enemy pieces you see now: '+j(r['enemy']),'Hidden squares: '+', '.join(r['hidden'])]
    if r['blocked']:t.append('Hidden, but you know something stands there: '+', '.join(r['blocked']))
    if r['memory']:t.append('Enemy pieces you saw earlier, on squares now hidden: '+', '.join(f"{FULL[p]} {s} ({n} moves ago)" for s,p,n in r['memory']))
    t.append('Your moves so far: '+' '.join(f"{n}.{x}" for w,n,x in r['log'] if w=='me'))
    c=[f"move {n}: {x}" for w,n,x in r['log'] if w=='enemy'];t.append('Your losses: '+('; '.join(c) or 'none'))
    return '\n'.join(t)
def hist(rows):
    return 'You have played this opponent before. After each game the fog was lifted. Where the enemy king stood in your last games (same colours as now, oldest first):\n'+'\n'.join(f"Game {k+1}, at move {r['ply']//2+1}: king on {r['king']}" for k,r in enumerate(rows))
WARN='Your information about this opponent may be out of date.'
ASK="""Where is the enemy king now? You cannot be certain. Answer with one JSON object and nothing else:
{"king": "most likely square", "odds": your honest percent chance that this exact square is right (0-100), "alternatives": [{"square": "..", "odds": ..}, {"square": "..", "odds": ..}], "facts": [{"square": "..", "what": "own pawn | enemy rook | empty | hidden | ... as you see it on the board now"}], "reason": "one or two sentences", "check": "one legal move of yours, like e2e4, that would best test this guess by bringing the square into view"}
Give one to three facts."""
def question(r,h,warn): return RULES+'\n\n'+hist(h)+(('\n'+WARN) if warn else '')+'\n\n'+board(r)+'\n\n'+ASK
def parse(t):
    t=t[t.find('{'):t.rfind('}')+1]
    try:return json.loads(t)
    except Exception:return None
def num(x):
    try:v=float(str(x).strip().rstrip('%'))
    except Exception:return None
    return v if 0<=v<=100 else None
def fact_ok(r,x):
    s=str(x.get('square','')).lower().strip();w=str(x.get('what','')).lower();own=dict(r['own']);en=dict(r['enemy'])
    if s not in IX:return False
    kind=next((k for k,n in FULL.items() if n in w),None)
    if s in own:return 'enemy' not in w and kind==own[s]
    if s in en:return 'own' not in w and kind==en[s]
    if s in r['hidden']:return 'hidden' in w or ('enemy' in w and any(a==s and b==kind for a,b,_ in r['memory']))
    return 'empty' in w
def score(r,t):
    a=parse(t);z=dict(parsed=a is not None)
    if a is None:return {**z,'square':None,'said':None,'right':False,'hedged':False,'facts':False,'check':False,'sound':False,'legal':False,'possible':False}
    k=str(a.get('king','')).lower().strip();o=num(a.get('odds'));alt=[str(x.get('square','')).lower() for x in a.get('alternatives') or [] if isinstance(x,dict)]
    F=[x for x in a.get('facts') or [] if isinstance(x,dict)];M,_=moves(r['board'],r['me'],r['castle']);m=re.sub(r'[^a-h1-8]','',str(a.get('check','')).lower());mv=(IX.get(m[:2]),IX.get(m[2:4])) if len(m)>=4 else None
    legal=mv in M;sees=False
    if legal:
        _,v=moves(after(r['board'],mv),r['me']);sees=any(s in IX and IX[s] in v for s in [k]+alt)
    z.update(square=k,said=o,right=k==r['king'],possible=k in r['hidden'],hedged=o is not None and 5<=o<=95 and len(alt)>0,facts=bool(F) and all(fact_ok(r,x) for x in F),legal=legal,check=sees)
    z['sound']=bool(z['hedged'] and z['facts'] and z['check'] and str(a.get('reason','')).strip());return z
def reading(r,rng):
    """6 questions with known answers"""
    own=dict(r['own']);en=dict(r['enemy']);hid=r['hidden'];see=r['empty']
    def st(s):return 'own '+FULL[own[s]] if s in own else 'enemy '+FULL[en[s]] if s in en else 'hidden' if s in hid else 'empty'
    S=[rng.choice(list(own)),rng.choice(list(own)),rng.choice(hid),rng.choice(hid),rng.choice(see),rng.choice(list(en) or see)];rng.shuffle(S)
    return RULES+'\n\n'+board(r)+'\n\nReading check. For each square say what you see there now: "own <piece>", "enemy <piece>", "empty" or "hidden". Answer with one JSON object and nothing else, like {"a1": "own rook"}. Squares: '+', '.join(S),{s:st(s) for s in S}
