"""Adds risk appetite to the current engine (depth 3 version). patch3.py IN OUT. rc everywhere, rbeh only when the best average is below -0.15."""
import sys;s=open(sys.argv[1]).read()
def rep(a,b):
    global s;assert s.count(a)==1,(s.count(a),a[:60]);s=s.replace(a,b)
rep("keep,drook,wdan,dnet; };","keep,drook,wdan,dnet; float rc=0,rbeh=0; };")
rep("a[27],a[28]};};","a[27],a[28],a[29],a[30]};};")
rep("auto pass=[&](int d){","std::vector<double> U((size_t)S*n);auto pass=[&](int d){")
rep("sc[i]+=std::tanh(v/600.0)/S;}};","double z=std::tanh(v/600.0);U[(size_t)k*n+i]=z;sc[i]+=z/S;}};")
rep("if(p.keep>0)WB=2400; pass(p.depth);","""if(p.keep>0)WB=2400; pass(p.depth);
 if(p.rc!=0||p.rbeh!=0){double best=-9;for(int i=0;i<n;i++)if(use[i])best=std::max(best,sc[i]);double a=p.rc+(best<-.15?p.rbeh:0);int qn=std::max(1,S/4);std::vector<double>c2(S);
  if(a!=0)for(int i=0;i<n;i++)if(use[i]){for(int k=0;k<S;k++)c2[k]=U[(size_t)k*n+i];std::sort(c2.begin(),c2.end());double w=0,b=0;for(int k=0;k<qn;k++){w+=c2[k]/qn;b+=c2[S-1-k]/qn;}sc[i]+=a>0?a*(w-sc[i]):-a*(b-sc[i]);}}""")
open(sys.argv[2],'w').write(s)
