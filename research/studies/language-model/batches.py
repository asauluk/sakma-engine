"""Writes the question files (neutral names) and the key. 15 positions per colour and condition."""
import json,os,random;from ask import *
W=os.path.dirname(os.path.abspath(__file__))+'/data/';ld=lambda f:json.load(open(W+f+'.json'));D={'u':ld('d0'),'c':ld('d1')};H0,H1,RD=ld('h0'),ld('h1'),ld('r');rng=random.Random(7)
def sets():
    for me in(1,-1):
        p=lambda X,n:[r for r in X if r['me']==me][:n];old=p(H0,10);mix=p(H0,10)[3:]+p(H1,3)
        for c,d,h,w in(('A','u',old,0),('A+','u',old,1),('B','c',old,0),('C','c',old,1),('D','c',mix,0)):yield c,me,p(D[d],15),h,w
if __name__=='__main__':
    os.makedirs('/tmp/q',exist_ok=True);names=rng.sample(range(100,999),11);key={}
    for (c,me,R,h,w),n in zip(sets(),names):
        assert len(R)==15 and len(h)==10
        t=RULES+'\n\n'+hist(h)+(('\n'+WARN) if w else '')+'\n\nBelow are 15 positions from 15 separate new games against this opponent. Judge each one on its own.\n\n'
        t+='\n\n'.join(f'=== Position {k+1} ===\n'+board(r) for k,r in enumerate(R))
        t+='\n\n=== What to answer for each position ===\n'+ASK.replace('one JSON object and nothing else','one JSON object')+'\nCollect the 15 objects, in order, in one JSON list.'
        open(f'/tmp/q/set{n}.txt','w').write(t);key[n]=(c,me)
    qs=[reading(r,rng) for r in RD];n=names[-1];key[n]=('READ',[a for _,a in qs])
    open(f'/tmp/q/set{n}.txt','w').write('\n\n'.join(f'=== Board {k+1} ===\n'+(q if k==0 else q[len(RULES)+2:]) for k,(q,_) in enumerate(qs))+'\n\nCollect the 10 objects, in order, in one JSON list.')
    json.dump(key,open('/tmp/q/key.json','w'))
    for f in'd0','d1':
        for me in(1,-1):print(f,me,[r['king'] for r in D['u' if f=='d0' else 'c'] if r['me']==me][:15])
    print('fresh history',[(r['me'],r['king']) for me in(1,-1) for r in [x for x in H1 if x['me']==me][:3]])
