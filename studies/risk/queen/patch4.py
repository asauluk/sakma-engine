"""Adds the unseen-strike estimate for our queen. patch4.py IN OUT. wq: its weight (0 = off, identical play)."""
import sys;s=open(sys.argv[1]).read()
def rep(a,b):
    global s;assert s.count(a)==1,(s.count(a),a[:60]);s=s.replace(a,b)
rep("float rc=0,rbeh=0; };","float rc=0,rbeh=0,wq=0; };")
rep("a[29],a[30]};};","a[29],a[30],a[31]};};")
rep("static void planTerms(const Game&G",r'''// ---- unseen strikes on our queen. Everything here is read from what side s sees and remembers, plus guessed boards.
static const int KQ=20; static float QW[KQ]; API void set_queen(const float*w){memcpy(QW,w,sizeof QW);} API int kq(){return KQ;}
static bool canLose(const i8*b,int q,int s){if(!guards(b,q,-s))return false;if(!guards(b,q,s))return true;Att a;attacks(b,-s,a);return a.lo[q]<=VAL[Q]-200;}
static void queenFacts(const Board&g,const Mem&m,int s,const float*pr,Rng&r,int nb,const Move*mv,const int*ix,int top,float*x,int*qs){int k0=-1,c=0;for(int q=0;q<64;q++)if(g.b[q]==Q*s){k0=q;c++;}
 memset(x,0,sizeof(float)*KQ*top);for(int j=0;j<top;j++)qs[j]=c==1?(mv[ix[j]].f==k0?mv[ix[j]].t:k0):-1;if(c!=1)return;double nw[8]={0},od[8]={0};
 for(int b=0;b<nb;b++){Board o;sampleBoard(m,g,s,pr,r,o);bool was=canLose(o.b,k0,s);for(int j=0;j<top;j++){Board h=o;apply(h,mv[ix[j]]);if(canLose(h.b,qs[j],s))(was?od:nw)[j]+=1.0/nb;}}
 Board known=g;for(int q=0;q<64;q++)if(!(m.vis>>q&1))known.b[q]=0;int nd[7];needs(m,g,s,nd);auto P=[&](int t,int q){return (double)pr[t*64+(s>0?q:q^56)];};
 for(int j=0;j<top;j++){float*o=x+j*KQ;int q=qs[j];Board h=known;apply(h,mv[ix[j]]);double miss=1;int lines=0,kn=0;
  for(int d=0;d<8;d++){double open=1;bool fog=false;for(int i=0;i<T.nr[q][d];i++){int t=T.ray[q][d][i];if(h.b[t])break;if(m.vis>>t&1)continue;fog=true;double a=P(d<4?R:B,t)+P(Q,t);if(i==0){int dr=(t>>3)-(q>>3);if(d>=4&&dr==s)a+=P(::P,t);a+=P(K,t);}miss*=1-std::min(.98,open*a);open*=P(0,t);}lines+=fog;}
  for(int i=0;i<T.nk[q];i++){int t=T.kn[q][i];if(!(m.vis>>t&1)&&!h.b[t]){kn++;miss*=1-std::min(.98,P(N,t));}}
  auto lg=[](double v){return (float)std::log(v+.003);};
  o[0]=1;o[1]=lg(nw[j]+od[j]);o[2]=lg(nw[j]);o[3]=lg(od[j]);o[4]=lg(1-miss);o[5]=lines;o[6]=kn;o[7]=guards(h.b,q,s);o[8]=mv[ix[j]].f==k0;o[9]=(s>0?q>>3:7-(q>>3))/7.f;o[10]=nd[Q];o[11]=nd[R];o[12]=nd[N]+nd[B];o[13]=g.ply>=20&&g.ply<50;o[14]=g.ply>=50;o[15]=m.lostNow>=0;o[16]=abs(g.b[mv[ix[j]].t])>0;o[17]=nw[j]+od[j];o[18]=canLose(h.b,q,s);o[19]=od[j];}}
static double queenOdds(const float*x){double z=0;for(int i=0;i<KQ;i++)z+=QW[i]*(i==17||i==18||i==19?0:x[i]);return x[18]>0?1.:1/(1+std::exp(-z));}
static void planTerms(const Game&G''')
rep(" if(p.whide!=0){int ix[256]",''' if(p.wq!=0&&pp){int ix[256];for(int i=0;i<n;i++)ix[i]=i;int top=std::min(n,6);std::partial_sort(ix,ix+top,ix+n,[&](int a,int b){return sc[a]>sc[b];});float x[8*KQ];int qs[8];queenFacts(g,m,s,pp,r,200,mv,ix,top,x,qs);
  if(qs[0]>=0){double low=9;for(int j=0;j<top;j++){double&v=sc[ix[j]];if(x[j*KQ+18]==0){double q0=0;for(int k=0;k<S;k++){Board h=bs[k];apply(h,mv[ix[j]]);q0+=canLose(h.b,qs[j],s)/(double)S;}double c=std::max(-.995,std::min(.995,v)),z=std::atanh(c),dl=c-std::tanh(z-800/600.);v-=p.wq*(queenOdds(x+j*KQ)-q0)*dl;}low=std::min(low,v);}for(int j=top;j<n;j++)sc[ix[j]]=std::min(sc[ix[j]],low-.01);}}
 if(p.whide!=0){int ix[256]''')
s+=r'''
#ifndef __wasm__
// training rows for the queen estimate: game, turn, rank among the engine's best moves, danger on the true board (study label), facts
API long qdump(const float*a,int games,long seed,int threads,float rate,float*Rw,long cap){Player p{(int)a[0],(int)a[1],(int)a[2],(int)a[3],a[4],a[5],a[6],a[7],a[8],a[9],a[10],a[11],a[12],a[13],a[14],a[15],a[16],a[17],a[18],a[19],a[20],a[21],a[22],a[23],a[24],a[25],a[26],a[27],a[28],a[29],a[30],a[31]};
 std::atomic<int> nx(0),turn(0);std::atomic<long> rows(0);std::vector<std::thread> th;
 for(int w=0;w<threads;w++)th.emplace_back([&]{for(;;){int i=nx++;if(i>=games)break;Rng r{(u64)(seed+i)*0x9E3779B97F4A7C15ULL+88172645463325252ULL};for(int k=0;k<8;k++)r.next();Rng r2{r.next()|1};Game G;startGame(G);
  while(!G.over){int s=G.g.stm;Move mv[256];int n=gen(G.g,mv);Move m;if(G.g.ply<2)m=mv[r.n(n)];else{double sc[256];bool win=false;for(int j=0;j<n;j++)win|=abs(G.g.b[mv[j].t])==K;m=choose(G,p,r,sc);
    if(!win&&r2.u()<rate){int ix[256];for(int j=0;j<n;j++)ix[j]=j;int top=std::min(n,6);std::partial_sort(ix,ix+top,ix+n,[&](int c,int d){return sc[c]>sc[d];});float x[NF*64],pr[7*64];const Mem&M=G.m[s<0];features(M,G.g,s,x);forward(nets[p.net],x,pr);float f[8*KQ];int qs[8];queenFacts(G.g,M,s,pr,r2,200,mv,ix,top,f,qs);
     if(qs[0]>=0){int id=turn++;long k=rows.fetch_add(top);if(k+top<=cap)for(int j=0;j<top;j++){float*o=Rw+(k+j)*(KQ+4);Board h=G.g;apply(h,mv[ix[j]]);o[0]=i;o[1]=id;o[2]=j;o[3]=canLose(h.b,qs[j],s);memcpy(o+4,f+j*KQ,sizeof(float)*KQ);}}}}
   play(G,m);}}});
 for(auto&t:th)t.join();return std::min(cap,rows.load());}
#endif
'''
open(sys.argv[2],'w').write(s)
