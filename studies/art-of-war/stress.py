"""Agreement between the two labellings, and which counters keep a line that fits in both. python stress.py"""
import re,collections
A={};M={}
for l in open('map_first_pass.txt'):
    if l[0]=='#':continue
    p=l.rstrip('\n').split('|');c,s=p[0].split('.')
    for x in s.split(','):
        a,_,b=x.partition('-')
        for n in range(int(a),int(b or a)+1):A[int(c),n]=p[1];M[int(c),n]=[m for m in p[5].split(', ') if m]
B=dict.fromkeys(A,'N')
for l in open('second_pass.txt'):
    if l[0]=='#':continue
    t=l.split();c=int(t[0]);k=None
    for x in t[1:]:
        if x in'FG':k=x
        else:assert (c,int(x)) in B;B[c,int(x)]=k
n=len(A)
def kap(f):
    a=[f(A[k]) for k in A];b=[f(B[k]) for k in A];o=sum(x==y for x,y in zip(a,b))/n;ca,cb=collections.Counter(a),collections.Counter(b);e=sum(ca[k]*cb[k] for k in ca)/n/n;return o,(o-e)/(1-e)
print('three labels: agree %.1f%%, kappa %.2f'%(100*kap(str)[0],kap(str)[1]),'| fits at all or not: agree %.1f%%, kappa %.2f'%(100*kap(lambda x:x!='N')[0],kap(lambda x:x!='N')[1]))
print('changed:',' '.join('%d.%d:%s>%s'%(*k,A[k],B[k]) for k in A if A[k]!=B[k]))
C=collections.defaultdict(list)
for k in A:
    if A[k]!='N' and B[k]!='N':[C[m].append('%d.%d'%k) for m in M[k]]
for m in sorted({m for v in M.values() for m in v}):print('%-11s %2d  %s'%(m,len(C[m]),' '.join(C[m][:14])))
