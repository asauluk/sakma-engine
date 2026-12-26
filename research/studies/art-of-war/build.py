"""Join map.txt with Giles's lines, check that every line is covered exactly once, write crosswalk.csv.
Usage: python -I build.py giles_lines.csv"""
import csv,re,sys,collections
here=re.sub(r'[^/]*$','',__file__) or './'
line={}
for c,n,t in csv.reader(open(sys.argv[1])):
    for x in n.split(','): line[int(c),int(x)]=t
M={r['id'] for r in csv.DictReader(open(here+'measures.csv'))}|{'ALL'}
rows=[];seen=collections.Counter()
for l in open(here+'map.txt'):
    if l[0]=='#':continue
    p=[x.strip() for x in l.rstrip('\n').split('|')]; assert len(p)==7,l
    ch,spec=p[0].split('.'); k=[]
    for s in spec.split(','):
        a,_,b=s.partition('-');k+=range(int(a),int(b or a)+1)
    for n in k:
        assert (int(ch),n) in line,(ch,n);seen[int(ch),n]+=1
    ms=[m for m in p[5].split(', ') if m]; assert set(ms)<=M,(l,ms); assert bool(ms)==(p[1]!='N'),l
    txt=' '.join(dict.fromkeys(line[int(ch),n] for n in k))
    rows.append([p[0],len(k),dict(F='fits',G='fits only in fog',N="doesn't fit")[p[1]],{'S':'supports','C':'conflicts','-':''}[p[2]],*p[3:],txt])
assert not [x for x in line if seen[x]!=1],[x for x in line if seen[x]!=1]
with open(here+'crosswalk.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow(['lines','count','label','zugzwang','idea','chess rule or concept','measures','note','Giles 1910 text']);w.writerows(rows)
print('lines',len(line),'groups',len(rows))
for j in(2,3):
    c=collections.Counter();g=collections.Counter()
    for r in rows:c[r[j]]+=r[1];g[r[j]]+=1
    print(dict(c),dict(g))
for ch in range(1,14):
    c=collections.Counter()
    for r in rows:
        if r[0].split('.')[0]==str(ch):c[r[2]]+=r[1]
    print(ch,dict(c))
u=collections.Counter(m for r in rows for m in r[6].split(', ') if m);print(u.most_common(),'unused',M-set(u))
