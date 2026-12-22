"""Builds the risk-study engine from fog-chess/fog.cpp (E12 version). usage: patch_risk.py IN OUT"""
import sys; s=open(sys.argv[1]).read()
def rep(a,b,n=1):
    global s; assert s.count(a)==n,(s.count(a),a[:70]); s=s.replace(a,b)
rep("cb,cl,ln,wfind; };","cb,cl,ln,wfind; float rc=0,scale=600,sw=0,sgate=0,sth=0; int fam=-1; float rl[13]={0}; };\n"
"// rc: constant risk appetite (+ cautious, - bold). rl: appetite added per condition level. fam>=0: draw that family's levels at random each game.\n"
"// sw: reward per bit of uncertainty on newly seen squares, sgate 0 always, 1 when full sight is worth more than sth, 2 when the favourite's downside exceeds sth\n"
"static const int FAM0[6]={0,3,6,9,11,13}; // standing 3, stage 3, hidden 3, own king 2, enemy queen 2\n")
a=s.index("static Move choose(const Game&G"); b=s.index("// ---------- C API"); new=r'''
static float hbits(const float*pr,int z){float h=0;for(int t=0;t<7;t++){float p=pr[t*64+z];if(p>1e-6f)h-=p*std::log2(p);}return h;}
static float entropyAll(const Mem&m,const float*pr,int s){float h=0;for(int q=0;q<64;q++)if(!(m.vis>>q&1))h+=hbits(pr,s>0?q:q^56);return h;}
// uncertainty on squares each move would newly look at, judged only from what is known
static void scoutBits(const Game&G,const float*pr,const Move*mv,int n,float*out){const Board&g=G.g;int s=g.stm;const Mem&m=G.m[s<0];Board known=g;for(int q=0;q<64;q++)if(!(m.vis>>q&1))known.b[q]=0;
 for(int i=0;i<n;i++){Board h=known;apply(h,mv[i]);u64 v=vision(h,s)&~m.vis;out[i]=0;for(int q=0;q<64;q++)if(v>>q&1)out[i]+=hbits(pr,s>0?q:q^56);}}
static int unseen(const Game&G,int s){int nd[7];needs(G.m[s<0],G.g,s,nd);int c=0;for(int t=1;t<7;t++)c+=nd[t];return c;}
// condition levels from the player's own knowledge; best = its best average value
static void levels(const Game&G,double best,int*lv){const Board&g=G.g;int s=g.stm;const Mem&m=G.m[s<0];lv[0]=best<-.15?0:best>.15?2:1;lv[1]=g.ply<20?0:g.ply<50?1:2;int u=unseen(G,s);lv[2]=u<=3?0:u<=9?1:2;
 Board k=g;for(int q=0;q<64;q++)if(!(m.vis>>q&1))k.b[q]=0;Att a;attacks(k.b,-s,a);lv[3]=exposure(k.b,s,a)>=3;lv[4]=m.rem[Q]>0;}
struct Think{ Move mv[256]; int n; float pr[7*64]; const float*pp; std::vector<double> U; double A[256],Wo[256],Bo[256]; int bi; double evpi; };
// value of every move on S guessed boards (or the one true board), u=tanh(v/scale)
static void values(const Game&G,const Player&p,Rng&r,const float*pp,const Move*mv,int n,int S,int kind,const float*adj,std::vector<double>&U){const Board&g=G.g;int s=g.stm;const Mem&m=G.m[s<0];U.assign((size_t)S*n,0);Ctx c{&p,s};
 for(int k=0;k<S;k++){Board o; if(kind==CHEAT)o=g; else if(kind==SIGHT){o=g;for(int q=0;q<64;q++)if(!(m.vis>>q&1))o.b[q]=0;} else sampleBoard(m,g,s,pp,r,o);
  for(int i=0;i<n;i++){Board h=o;apply(h,mv[i]);int v=-search(h,-2*WIN,2*WIN,p.depth-1,4,c);if(abs(v)<WIN/2)v+=(int)adj[i];if((p.wcl!=0||p.wfa!=0)&&abs(v)<WIN/2)v+=(int)exitTerm(h,p);if(p.wdev!=0&&abs(v)<WIN/2)v+=(int)openingTerm(g,mv[i],p.wdev);if((p.wsq!=0||p.wexp!=0)&&abs(v)<WIN/2)v+=(int)squeezeTerm(h,p);U[(size_t)k*n+i]=std::tanh(v/(double)p.scale);}}}
// average, floor (worst quarter) and ceiling (best quarter) per move, value of full sight
static double summar(const std::vector<double>&U,int S,int n,double*A,double*Wo,double*Bo){int q=std::max(1,S/4);std::vector<double>c(S);double best=-9,pi=0;
 for(int i=0;i<n;i++){double t=0;for(int k=0;k<S;k++){c[k]=U[(size_t)k*n+i];t+=c[k];}A[i]=t/S;best=std::max(best,A[i]);std::sort(c.begin(),c.end());double w=0,b=0;for(int k=0;k<q;k++){w+=c[k];b+=c[S-1-k];}Wo[i]=w/q;Bo[i]=b/q;}
 for(int k=0;k<S;k++){double b=-9;for(int i=0;i<n;i++)b=std::max(b,U[(size_t)k*n+i]);pi+=b;}return pi/S-best;}
static Move choose(const Game&G,const Player&p,Rng&r,double*outScores=nullptr,Think*out=nullptr,int*lvOut=nullptr){ const Board&g=G.g;int s=g.stm;const Mem&m=G.m[s<0];static thread_local Think T0;Think&t=out?*out:T0;Move*mv=t.mv;int n=t.n=gen(g,mv);t.bi=-1;
 if(p.kind==RANDOM)return mv[r.n(n)];
 for(int i=0;i<n;i++)if(abs(g.b[mv[i].t])==K)return mv[i];
 if(p.kind==GREEDY){int bi=r.n(n),bv=0;for(int i=0;i<n;i++){int v=VAL[abs(g.b[mv[i].t])]+(mv[i].pr==Q?800:0);if(v>bv){bv=v;bi=i;}}return mv[bi];}
 t.pp=nullptr; if(p.kind==LEARNED){float x[NF*64];features(m,g,s,x);forward(nets[p.net],x,t.pr);t.pp=t.pr;}
 float adj[256]={0}; if(p.cb!=0||p.cl!=0||p.ln!=0||p.wfind!=0)planTerms(G,p,t.pp,mv,n,adj);
 int S=(p.kind==CHEAT||p.kind==SIGHT)?1:p.samples; values(G,p,r,t.pp,mv,n,S,p.kind,adj,t.U); t.evpi=summar(t.U,S,n,t.A,t.Wo,t.Bo);
 double sc[256]; int top=0;for(int i=1;i<n;i++)if(t.A[i]>t.A[top])top=i; int lv[5];levels(G,t.A[top],lv); if(lvOut)memcpy(lvOut,lv,sizeof lv);
 double a=p.rc;for(int f=0;f<5;f++)a+=p.rl[FAM0[f]+lv[f]]; a=std::max(-1.,std::min(1.,a));
 for(int i=0;i<n;i++)sc[i]=t.A[i]+(a>0?a*(t.Wo[i]-t.A[i]):-a*(t.Bo[i]-t.A[i]));
 if(p.sw!=0&&t.pp){bool on=p.sgate==0||(p.sgate==1&&t.evpi>p.sth)||(p.sgate==2&&t.A[top]-t.Wo[top]>p.sth);if(on){float b[256];scoutBits(G,t.pp,mv,n,b);for(int i=0;i<n;i++)if(t.A[i]>-.98)sc[i]+=p.sw*b[i];}}
 if(p.habit!=0)for(int i=0;i<n;i++){int f=mv[i].f,to=mv[i].t;if(abs(g.b[f])!=K&&((to>>3)-(f>>3))*s>0)sc[i]+=p.habit*((to&7)-3.5)/3.5;}
 double tmp=g.ply<10?p.openTemp:p.temp; int bi=0;double bv=-1e9;for(int i=0;i<n;i++){double u=r.u();double v=sc[i]-tmp*std::log(-std::log(u<1e-12?1e-12:u)+1e-300);if(v>bv){bv=v;bi=i;}} if(outScores)memcpy(outScores,sc,sizeof(double)*n);
 t.bi=bi;return mv[bi];}
'''
s=s[:a]+new+s[b:]
rep("Player{(int)a[0],(int)a[1],(int)a[2],(int)a[3],a[4],a[5],a[6],a[7],a[8],a[9],a[10],a[11],a[12],a[13],a[14],a[15],a[16],a[17],a[18],a[19]};};","mkP(a);};")
rep("static int HP=0;","static Player mkP(const float*a){Player p{(int)a[0],(int)a[1],(int)a[2],(int)a[3],a[4],a[5],a[6],a[7],a[8],a[9],a[10],a[11],a[12],a[13],a[14],a[15],a[16],a[17],a[18],a[19]};p.rc=a[20];p.scale=a[21];p.sw=a[22];p.sgate=a[23];p.sth=a[24];p.fam=(int)a[25];for(int i=0;i<13;i++)p.rl[i]=a[26+i];return p;}\nstatic int HP=0;")
rep("Game G;startGame(G);int as=i%2?-1:1;","Player Ag=A;int code=0,lvn[13]={0};if(A.fam>=0){int m3=1;for(int l=FAM0[A.fam];l<FAM0[A.fam+1];l++){int d=r.n(3);Ag.rl[l]=(d-1)*.5f;code+=m3*d;m3*=3;}}\n  Game G;startGame(G);int as=i%2?-1:1;")
rep("m=choose(G,a?A:Bp,r);","{int lv[5]={-1,0,0,0,0};m=choose(G,a?Ag:Bp,r,nullptr,nullptr,a?lv:nullptr);if(a&&lv[0]>=0)for(int f=0;f<5;f++)lvn[FAM0[f]+lv[f]]++;}")
rep("int*o=out+i*30;","int*o=out+i*45;for(int l=0;l<13;l++)o[30+l]=lvn[l];o[43]=code;o[44]=0;")
# playing one move from Python (Misty matches): full parameter vector
rep("API int g_think(","API int g_think2(const float*w,int seed){Player p=mkP(w);Rng r{(u64)seed*0x9E3779B97F4A7C15ULL+88172645463325252ULL};for(int i=0;i<5;i++)r.next();Move m=choose(G1,p,r);int n=gen(G1.g,L1);for(int i=0;i<n;i++)if(!memcmp(&L1[i],&m,sizeof m))return i;return 0;}\nAPI int g_think(")
s=s.replace("API int g_think2","static Player mkP(const float*a);\nAPI int g_think2",1)
s+=r'''
#ifndef __wasm__
// Study recorder: both sides play p; every turn is analysed with the fog lifted afterwards. Rows are 48 floats, see study.py for names.
// The true board and the reference boards are computed after the move is chosen and never feed back into play.
API long study(const float*pa,int games,long seed,int threads,int refS,float*R,uint16_t*PR,i8*TR,long cap){Player p=mkP(pa);std::atomic<int> nx(0);std::atomic<long> rows(0);std::vector<std::thread> th;
 for(int t=0;t<threads;t++)th.emplace_back([&]{std::vector<double> U,V;for(;;){int i=nx++;if(i>=games)break;Rng r{(u64)(seed+i)*0x9E3779B97F4A7C15ULL+88172645463325252ULL};for(int k=0;k<8;k++)r.next();Rng r2{r.next()|1};
  Game G;startGame(G);std::vector<long> mine;float*prev[2]={0,0};float pbel[2][7*64];u64 pvis[2]={0,0};
  while(!G.over){int s=G.g.stm;Think t;Move m=choose(G,p,r,nullptr,&t);float*o=nullptr;
   {float*z=prev[s>0];if(z&&z[38]<0){/* this move answers the other side's last recorded move */int e=-s;z[38]=abs(G.g.b[m.f]);z[39]=m.f;z[40]=m.t;z[41]=abs(G.g.b[m.t]);z[42]=pvis[s>0]>>m.f&1;z[43]=pbel[s>0][(int)z[38]*64+(e>0?m.f:m.f^56)];}}
   if(t.bi>=0&&t.pp){long k=rows++;if(k<cap){int n=t.n,b=t.bi;o=R+k*48;mine.push_back(k);const Mem&M=G.m[s<0];float adj[256]={0};static thread_local double A[256],W[256],B[256];
     values(G,p,r2,t.pp,t.mv,n,refS,LEARNED,adj,U);summar(U,refS,n,A,W,B);values(G,p,r2,t.pp,t.mv,n,1,CHEAT,adj,V);int rb=0,tb=0,top=0;for(int j=1;j<n;j++){if(A[j]>A[rb])rb=j;if(V[j]>V[tb])tb=j;if(t.A[j]>t.A[top])top=j;}
     double sd=0;for(int q=0;q<refS;q++){double d=U[(size_t)q*n+b]-A[b];sd+=d*d;} float sb[256];scoutBits(G,t.pp,t.mv,n,sb);int lv[5];levels(G,t.A[top],lv);
     o[0]=i;o[1]=G.g.ply;o[2]=s;o[4]=n;o[5]=t.A[top];o[6]=t.A[b];o[7]=t.Wo[b];o[8]=t.Bo[b];o[9]=t.evpi;o[10]=A[rb];o[11]=A[b];o[12]=W[b];o[13]=V[b];o[14]=V[tb];o[15]=V[rb];o[16]=entropyAll(M,t.pp,s);o[18]=unseen(G,s);o[19]=__builtin_popcountll(M.vis);
     double bits=0;int nh=0,kh=0;float pk=1;for(int q=0;q<64;q++)if(!(M.vis>>q&1)&&G.g.b[q]*s<0){int y=abs(G.g.b[q]);float pp=t.pr[y*64+(s>0?q:q^56)];bits-=std::log2(std::max(pp,1e-6f));nh++;if(y==K){kh=1;pk=pp;}}
     o[21]=nh?bits/nh:-1;o[22]=kh;o[23]=pk;for(int f=0;f<5;f++)o[24+f]=lv[f];int mat=0,dev=0;for(int q=0;q<64;q++){int y=G.g.b[q]*s;if(y&&abs(y)<K)mat+=(y>0?1:-1)*VAL[abs(y)];if((y==N||y==(int)::B)&&(q>>3)!=(s>0?0:7))dev++;}o[29]=mat;o[30]=dev;
     o[31]=abs(G.g.b[m.t]);o[32]=abs(G.g.b[m.f]);o[33]=m.f;o[34]=m.t;o[35]=std::sqrt(sd/refS);o[36]=sb[b];o[37]=*std::max_element(sb,sb+n);o[38]=-1;o[39]=o[40]=o[41]=o[42]=o[43]=-1;o[44]=rb==b;o[45]=t.A[top]-t.Wo[top];o[46]=B[b];
     for(int j=0;j<448;j++)PR[k*448+j]=(uint16_t)(t.pr[j]*65535+.5f);for(int q=0;q<64;q++){int z=s>0?q:q^56,v=-G.g.b[q]*s;TR[k*64+z]=(M.vis>>q&1)?-1:(v>0?v:0);}
     memcpy(pbel[s<0],t.pr,sizeof t.pr);pvis[s<0]=M.vis;}}
   prev[s<0]=o;play(G,m);
   if(o){if(!G.over){float x[NF*64],pr[7*64];const Mem&M=G.m[s<0];features(M,G.g,s,x);forward(nets[p.net],x,pr);o[17]=entropyAll(M,pr,s);o[20]=__builtin_popcountll(M.vis);o[47]=1;}else{o[17]=o[20]=-1;o[47]=0;}}}
  for(long k:mine)R[k*48+3]=G.res*(int)R[k*48+2];}});
 for(auto&t:th)t.join();return std::min(cap,rows.load());}
#endif
'''
open(sys.argv[2],'w').write(s)
