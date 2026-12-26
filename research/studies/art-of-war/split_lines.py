import re,sys,csv
t=open(sys.argv[1],encoding='utf-8').read().replace('\r','')
j=re.search(r'\*\*\* ?END OF',t).start(); heads=[m for m in re.finditer(r'(?m)^([IVX]+)\. +[A-Z][A-Z ]+$',t[:j])]
R=['I','II','III','IV','V','VI','VII','VIII','IX','X','XI','XII','XIII']
print([ (m.group().strip(),t.count('\n',0,m.start())) for m in heads])
ps=[]
for r in R: ps.append([m for m in heads if m.group(1)==r][-1])
rows=[]
for k,p in enumerate(ps):
    body=t[p.end():ps[k+1].start() if k<12 else j]
    parts=re.split(r'(?m)^\s*(\d+(?:(?:, ?|-)\d+)*)\. ?',body); nums=[]
    if parts[0].strip():print('PRE',k+1,parts[0].strip()[:200])
    for n,s in zip(parts[1::2],parts[2::2]):
        s=re.sub(r'\s+',' ',re.sub(r'-{5,}','',s)).strip();rows.append((k+1,n,s));nums+=[int(x) for x in re.findall(r'\d+',n)]
    print(k+1,len(nums),'last',nums[-1],'missing',[x for x in range(1,nums[-1]+1) if x not in nums],'dups',[x for x in set(nums) if nums.count(x)>1])
csv.writer(open(sys.argv[2],'w')).writerows(rows)
