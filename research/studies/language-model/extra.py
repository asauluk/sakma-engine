"""After the results, exploratory: could the checking move work at all as far as the player can tell; exact P3; how the time order in D was used."""
import os,sys,io,contextlib;sys.argv=['x',sys.argv[1]]
src=open(os.path.dirname(os.path.abspath(__file__))+'/results.py').read()
with contextlib.redirect_stdout(io.StringIO()):exec(src)
for c,L in S.items():
    ok=[];
    for me,r,h,z,y in L:
        b=[0 if SQ[q] in r['hidden'] else r['board'][q] for q in range(64)];m=re.sub('[^a-h1-8]','',str(y['check']).lower());_,v=moves(after(b,(IX[m[:2]],IX[m[2:4]])),me);ok.append(z['square'] in IX and IX[z['square']] in v)
    said=V[c][0];right=V[c][1];true=[next((float(a['odds']) for a in t[4]['alternatives'] if a['square']==t[1]['king']),0) if not t[3]['right'] else t[3]['said'] for t in L]
    print(c,'check could show the MAIN guess if nothing hidden blocks: %.2f'%np.mean(ok),'| said when right %.2f, when wrong %.2f'%(said[right==1].mean(),said[right==0].mean()),'| odds given to the true square: %.0f%%'%np.mean(true),'| truth among its three squares %.2f'%np.mean([x>0 for x in true]),'| reason mentions fresh games/recent/castled',sum(bool(re.search('recent|last|lately|latest',t[4]['reason'].lower())) for t in L))
q=lambda i,j:(g('B',0)-g('C',0))[j].mean()-(g('A',0)-g('A+',0))[i].mean()
print('P3 exact',np.quantile([q(B.integers(0,30,30),B.integers(0,30,30)) for _ in range(40000)],[.025,.975]))
