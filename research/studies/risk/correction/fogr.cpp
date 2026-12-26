// Fog of war chess: rules, fog, memory, belief network, search, matches.
// Own code, no GPL parts. Checked against OpenSpiel's dark_chess in test_rules.py.
#include <cstdint>
#include <cstring>
#include <cmath>
#include <vector>
#include <algorithm>
#ifndef __wasm__
#include <thread>
#include <atomic>
#endif
typedef int8_t i8; typedef uint64_t u64;
enum {P=1,N,B,R,Q,K};
static const int VAL[7]={0,100,300,320,500,900,20000};
static const int WIN=20000;
#define API extern "C" __attribute__((used,visibility("default")))
struct Rng{u64 s; u64 next(){s^=s<<13;s^=s>>7;s^=s<<17;return s*0x2545F4914F6CDD1DULL;} double u(){return (next()>>11)*(1.0/9007199254740992.0);} int n(int k){return (int)(u()*k);} };
struct Move{i8 f,t,pr,fl;}; // fl: 1 en passant, 2 castle, 4 double push
struct Board{ i8 b[64]; i8 stm; i8 castle; i8 ep; int16_t half; int16_t ply; };
static const int KD[8][2]={{1,0},{-1,0},{0,1},{0,-1},{1,1},{1,-1},{-1,1},{-1,-1}};
static const int ND[8][2]={{1,2},{2,1},{-1,2},{-2,1},{1,-2},{2,-1},{-1,-2},{-2,-1}};
struct Tables{ int nk[64],kk[64]; i8 kn[64][8],km[64][8]; int nr[64][8]; i8 ray[64][8][7];
 Tables(){ for(int s=0;s<64;s++){int r=s>>3,c=s&7;nk[s]=kk[s]=0;
  for(int d=0;d<8;d++){int a=r+ND[d][0],e=c+ND[d][1]; if(a>=0&&a<8&&e>=0&&e<8)kn[s][nk[s]++]=a*8+e;
   a=r+KD[d][0],e=c+KD[d][1]; if(a>=0&&a<8&&e>=0&&e<8)km[s][kk[s]++]=a*8+e;
   nr[s][d]=0; while(a>=0&&a<8&&e>=0&&e<8){ray[s][d][nr[s][d]++]=a*8+e;a+=KD[d][0];e+=KD[d][1];}}}}
};
static Tables T;
static inline int own(int p,int s){return p*s>0;}
static void initBoard(Board&g){ static const i8 back[8]={R,N,B,Q,K,B,N,R}; memset(&g,0,sizeof g);
 for(int c=0;c<8;c++){g.b[c]=back[c];g.b[8+c]=P;g.b[48+c]=-P;g.b[56+c]=-back[c];} g.stm=1;g.castle=15;g.ep=-1;}
static inline void addP(Move*&m,int f,int t,int fl){int r=t>>3; if(r==0||r==7){for(int p=Q;p>=N;p--)*m++={(i8)f,(i8)t,(i8)p,(i8)fl};}else *m++={(i8)f,(i8)t,0,(i8)fl};}
static int gen(const Board&g,Move*out,bool capsOnly=false){ Move*m=out;int s=g.stm;
 for(int f=0;f<64;f++){int p=g.b[f]*s; if(p<=0)continue;
  if(p==P){int r=f>>3,c=f&7,t=f+8*s; if(t<0||t>63)continue;
   if(!g.b[t]&&(!capsOnly||(t>>3)==0||(t>>3)==7)){addP(m,f,t,0); if(!capsOnly&&r==(s>0?1:6)&&!g.b[t+8*s])*m++={(i8)f,(i8)(t+8*s),0,4};}
   for(int d=-1;d<=1;d+=2){ if(c+d<0||c+d>7)continue; int u=t+d; if(own(g.b[u],-s))addP(m,f,u,0); else if(u==g.ep&&!g.b[u]&&(u>>3)==(s>0?5:2))*m++={(i8)f,(i8)u,0,1};}
  } else if(p==N||p==K){int n=p==N?T.nk[f]:T.kk[f];const i8*l=p==N?T.kn[f]:T.km[f];
   for(int i=0;i<n;i++){int t=l[i]; if(capsOnly?own(g.b[t],-s):!own(g.b[t],s))*m++={(i8)f,(i8)t,0,0};}
   if(p==K&&!capsOnly){int h=s>0?0:56,bit=s>0?0:2; if(f==h+4){
     if((g.castle>>bit&1)&&g.b[h+7]==R*s&&!g.b[h+5]&&!g.b[h+6])*m++={(i8)f,(i8)(h+6),0,2};
     if((g.castle>>(bit+1)&1)&&g.b[h]==R*s&&!g.b[h+1]&&!g.b[h+2]&&!g.b[h+3])*m++={(i8)f,(i8)(h+2),0,2};}}
  } else {int a=p==B?4:0,e=p==R?4:8; for(int d=a;d<e;d++)for(int i=0;i<T.nr[f][d];i++){int t=T.ray[f][d][i],q=g.b[t];
    if(!q){if(!capsOnly)*m++={(i8)f,(i8)t,0,0};}else{if(own(q,-s))*m++={(i8)f,(i8)t,0,0};break;}}}
 } return m-out;}
static int apply(Board&g,Move m){ int s=g.stm,p=g.b[m.f],cap=g.b[m.t]; g.b[m.f]=0; g.b[m.t]=m.pr?m.pr*s:p;
 if(m.fl==1){cap=g.b[m.t-8*s];g.b[m.t-8*s]=0;}
 if(m.fl==2){int h=m.f&56; if((m.t&7)==6){g.b[h+7]=0;g.b[h+5]=R*s;}else{g.b[h]=0;g.b[h+3]=R*s;}}
 auto cl=[&](int q){ if(q==4)g.castle&=~3; if(q==60)g.castle&=~12; if(q==7)g.castle&=~1; if(q==0)g.castle&=~2; if(q==63)g.castle&=~4; if(q==56)g.castle&=~8;};
 cl(m.f);cl(m.t); g.ep=m.fl==4?m.f+8*s:-1; g.half=(cap||abs(p)==P)?0:g.half+1; g.stm=-s; g.ply++; return cap;}
// what side s sees: own pieces plus every square its pieces can move to
static u64 vision(const Board&g,int s,u64*blocked=nullptr){ Board h=g;h.stm=s; if(g.stm!=s)h.ep=-1; Move mv[256];int n=gen(h,mv);u64 v=0,bl=0;
 for(int i=0;i<n;i++){v|=1ULL<<mv[i].t; if(mv[i].fl==1)v|=1ULL<<(mv[i].t-8*s);}
 for(int q=0;q<64;q++)if(own(g.b[q],s))v|=1ULL<<q;
 if(blocked){for(int q=0;q<64;q++)if(g.b[q]==P*s){int t=q+8*s;if(t>=0&&t<64&&g.b[t]&&!(v>>t&1))bl|=1ULL<<t; } *blocked=bl;}
 return v;}
// what one side remembers
struct Mem{ float seen[6][64]; float loss[64]; int rem[7]; u64 vis,must; int lostNow; };
static void initMem(Mem&m){memset(&m,0,sizeof m);int r[7]={0,8,2,2,2,1,1};memcpy(m.rem,r,sizeof r);m.lostNow=-1;}
// extra: squares revealed on top of normal sight (used only by the asymmetry experiments)
static void updMem(Mem&m,const Board&g,int s,u64 extra=0){ u64 bl; m.vis=vision(g,s,&bl)|extra; bl&=~m.vis; m.must=bl; if(m.lostNow>=0&&!(m.vis>>m.lostNow&1))m.must|=1ULL<<m.lostNow;
 for(int q=0;q<64;q++){ m.loss[q]*=0.9f; bool v=m.vis>>q&1; for(int t=0;t<6;t++){ if(v)m.seen[t][q]=(g.b[q]*s==-(t+1))?1.f:0.f; else m.seen[t][q]*=0.93f; }}
 if(m.lostNow>=0)m.loss[m.lostNow]=1;}
struct Game{ double sight[2]={0,0}; Rng er{88172645463325252ULL}; u64 extra(int i){u64 x=0;if(sight[i]>0)for(int q=0;q<64;q++)if(er.u()<sight[i])x|=1ULL<<q;return x;}
 Board g; Mem m[2]; std::vector<u64> hist; int res; bool over; int lastCap; };
static u64 hashB(const Board&g){u64 h=1469598103934665603ULL;for(int i=0;i<64;i++){h^=(uint8_t)g.b[i];h*=1099511628211ULL;}h^=(uint8_t)g.stm|(g.castle<<8)|((uint8_t)g.ep<<16);h*=1099511628211ULL;return h;}
static void startGame(Game&G){initBoard(G.g);G.hist.clear();G.res=0;G.over=false;G.lastCap=0;for(int i=0;i<2;i++){initMem(G.m[i]);updMem(G.m[i],G.g,i?-1:1);}G.hist.push_back(hashB(G.g));}
static void play(Game&G,Move mv){ int s=G.g.stm; int cap=apply(G.g,mv); G.lastCap=cap; Mem&me=G.m[s<0],&op=G.m[s>0];
 if(cap){int c=abs(cap); if(me.rem[c]>0)me.rem[c]--; else if(me.rem[P]>0)me.rem[P]--; }
 me.lostNow=-1; op.lostNow=cap?(mv.fl==1?-1:mv.t):-1;
 if(cap&&mv.fl==1)op.loss[mv.t-8*s]=1;
 updMem(me,G.g,s,G.extra(s<0));updMem(op,G.g,-s,G.extra(s>0));
 if(abs(cap)==K){G.over=true;G.res=s;return;}
 u64 h=hashB(G.g);int c=0;for(u64 x:G.hist)c+=x==h;G.hist.push_back(h);
 Move t[256]; if(c>=2||G.g.half>=100||G.g.ply>=300||gen(G.g,t)==0){G.over=true;G.res=0;}}
// the side to move loses its turn (tempo asymmetry)
static void pass(Game&G){G.g.stm=-G.g.stm;G.g.ep=-1;for(int i=0;i<2;i++)G.m[i].lostNow=-1;updMem(G.m[0],G.g,1,G.extra(0));updMem(G.m[1],G.g,-1,G.extra(1));Move t[256];if(gen(G.g,t)==0){G.over=true;G.res=0;}}
// ---------- features (from the mover's side of the board) ----------
static const int NF=31;
static void needs(const Mem&m,const Board&g,int s,int*nd){ for(int t=1;t<7;t++)nd[t]=m.rem[t]; for(int q=0;q<64;q++)if((m.vis>>q&1)&&own(g.b[q],-s))nd[abs(g.b[q])]--;
 for(int t=2;t<6;t++)if(nd[t]<0){nd[P]+=nd[t];nd[t]=0;} if(nd[P]<0)nd[P]=0; if(nd[K]<0)nd[K]=0;}
static void features(const Mem&m,const Board&g,int s,float*x){ memset(x,0,sizeof(float)*NF*64); int nd[7];needs(m,g,s,nd); static const float mx[7]={0,8,2,2,2,1,1};
 for(int q=0;q<64;q++){int z=s>0?q:q^56,p=g.b[q]*s; if(p>0)x[(p-1)*64+z]=1; bool v=m.vis>>q&1; if(v&&p<0)x[(5-p)*64+z]=1; x[12*64+z]=v; x[13*64+z]=m.must>>q&1;
  for(int t=0;t<6;t++){x[(14+t)*64+z]=m.seen[t][q];x[(21+t)*64+z]=std::min(1.f,nd[t+1]/mx[t+1]);} x[20*64+z]=m.loss[q]; x[27*64+z]=std::min(1.f,g.ply/150.f); x[28*64+z]=(z>>3)/7.f; x[29*64+z]=(z&7)/7.f; x[30*64+z]=s>0;}}
// ---------- belief network: 3x3 conv stack, 7 classes per square ----------
struct Net{ int ch=0,layers=0; std::vector<float> w; };
static Net nets[8];
static void conv(const float*in,int ci,float*out,int co,const float*w,const float*b,int k){ // w: co,ci,k,k
 for(int o=0;o<co;o++){float*O=out+o*64; for(int i=0;i<64;i++)O[i]=b[o];
  for(int c=0;c<ci;c++){const float*I=in+c*64,*W=w+(o*ci+c)*k*k;
   if(k==1){float a=*W;for(int i=0;i<64;i++)O[i]+=a*I[i];}
   else for(int dy=-1;dy<=1;dy++)for(int dx=-1;dx<=1;dx++){float a=W[(dy+1)*3+dx+1];int r0=std::max(0,-dy),r1=std::min(8,8-dy),c0=std::max(0,-dx),c1=std::min(8,8-dx);
     for(int r=r0;r<r1;r++){float*Or=O+r*8;const float*Ir=I+(r+dy)*8+dx;for(int q=c0;q<c1;q++)Or[q]+=a*Ir[q];}}}}}
static void forward(const Net&n,const float*x,float*pr){ static thread_local std::vector<float> a,b; a.assign(n.ch*64,0);b.assign(n.ch*64,0); const float*w=n.w.data(); int ci=NF; const float*in=x;
 for(int l=0;l<n.layers;l++){ conv(in,ci,b.data(),n.ch,w,w+n.ch*ci*9,3); w+=n.ch*ci*9+n.ch; for(auto&v:b)v=v>0?v:0; if(l>0)for(int i=0;i<n.ch*64;i++)b[i]+=a[i]; std::swap(a,b);in=a.data();ci=n.ch;}
 float o[7*64]; conv(in,ci,o,7,w,w+7*ci,1);
 for(int q=0;q<64;q++){float mx=-1e9,sm=0;for(int t=0;t<7;t++)mx=std::max(mx,o[t*64+q]);for(int t=0;t<7;t++){pr[t*64+q]=std::exp(o[t*64+q]-mx);sm+=pr[t*64+q];}for(int t=0;t<7;t++)pr[t*64+q]/=sm;}}
// ---------- players ----------
enum {RANDOM,GREEDY,SIGHT,UNIFORM,LEARNED,CHEAT};
struct Player{ int kind,net,samples,depth; float wm,wown,wopp,wking,temp,openTemp,habit,wsq,wexp,wdev,wcl,wfa,cb,cl,ln,wfind; int corr=-1; float rc=0,scale=600,sw=0,sgate=0,sth=0; int fam=-1; float rl[13]={0}; };
// rc: constant risk appetite (+ cautious, - bold). rl: appetite added per condition level. fam>=0: draw that family's levels at random each game.
// sw: reward per bit of uncertainty on newly seen squares, sgate 0 always, 1 when full sight is worth more than sth, 2 when the favourite's downside exceeds sth
static const int FAM0[6]={0,3,6,9,11,13}; // standing 3, stage 3, hidden 3, own king 2, enemy queen 2
 // cb castling bonus, cl cost of losing both rights, ln cost per open line to our king (from the castling study)
// wfind: reward for looking at squares where the hidden enemy king may stand
 // wcl: reward per closed exit of the enemy king; wfa: bonus for leaving exactly one false exit
 // wdev: opening rule, develop and castle in the first 12 moves
 // wsq: reward for each safe move taken from the enemy; wexp: reward for an exposed enemy king
  // habit>0 prefers advancing on files e-h, <0 on files a-d
struct Ctx{const Player*p;int root;};
static int scan(const i8*b,int s,u64 ring,int&hits){int mob=0;hits=0;
 for(int f=0;f<64;f++){int p=b[f]*s;if(p<=0)continue;
  if(p==P){int t=f+8*s,c=f&7;if(t<0||t>63)continue; if(c>0)hits+=ring>>(t-1)&1; if(c<7)hits+=ring>>(t+1)&1; mob+=!b[t];}
  else if(p==N||p==K){int n=p==N?T.nk[f]:T.kk[f];const i8*l=p==N?T.kn[f]:T.km[f];if(p==K)continue;for(int i=0;i<n;i++){int t=l[i];if(b[t]*s<=0)mob++;hits+=ring>>t&1;}}
  else{int a=p==B?4:0,e=p==R?4:8;for(int d=a;d<e;d++)for(int i=0;i<T.nr[f][d];i++){int t=T.ray[f][d][i];hits+=ring>>t&1;if(b[t]){mob+=b[t]*s<0;break;}mob++;}}}
 return mob;}
// attack map of one side: attacker count and cheapest attacker per square
struct Att{ i8 n[64]; int16_t lo[64]; };
static void attacks(const i8*b,int s,Att&a){ for(int q=0;q<64;q++){a.n[q]=0;a.lo[q]=30000;} auto hit=[&](int t,int v){a.n[t]++;if(v<a.lo[t])a.lo[t]=v;};
 for(int f=0;f<64;f++){int p=b[f]*s;if(p<=0)continue;int v=VAL[p]; if(p==P){int t=f+8*s,c=f&7;if(t<0||t>63)continue;if(c>0)hit(t-1,v);if(c<7)hit(t+1,v);}
  else if(p==N||p==K){int n=p==N?T.nk[f]:T.kk[f];const i8*l=p==N?T.kn[f]:T.km[f];for(int i=0;i<n;i++)hit(l[i],v);}
  else{int d0=p==B?4:0,e=p==R?4:8;for(int d=d0;d<e;d++)for(int i=0;i<T.nr[f][d];i++){int t=T.ray[f][d][i];hit(t,v);if(b[t])break;}}}}
static u64 ringOf(const i8*b,int s){for(int q=0;q<64;q++)if(b[q]==K*s){u64 r=1ULL<<q;for(int i=0;i<T.kk[q];i++)r|=1ULL<<T.km[q][i];return r;}return 0;}
// skips the slower mobility and king terms when material already puts the score far outside the window
// moves of the side to move that do not simply lose material (static estimate): zugzwang means this is near zero
static int safeMoves(const Board&g,const Att&me,const Att&op){Move mv[256];int n=gen(g,mv),c=0,s=g.stm;for(int i=0;i<n;i++){int p=abs(g.b[mv[i].f]),t=mv[i].t,cap=abs(g.b[t]);if(cap==K)return 99;
  int guard=me.n[t]-((p==P&&!cap&&mv[i].fl!=1)?0:1); bool ok=!op.n[t]||(p!=K&&(VAL[cap]>=VAL[p]||(guard>0&&op.lo[t]>=VAL[p]))); c+=ok;}(void)s;return c;}
static int ringHits(const i8*b,int kingSide,const Att&by){u64 r=ringOf(b,kingSide);int c=0;for(int q=0;q<64;q++)c+=(r>>q&1)&&by.n[q];return c;}
// how open side s's king stands: steps off its back rank, few own pieces next to it, ring squares under attack
static float exposure(const i8*b,int s,const Att&by){int k=-1;for(int q=0;q<64;q++)if(b[q]==K*s)k=q;if(k<0)return 0;int sh=0;for(int i=0;i<T.kk[k];i++)sh+=b[T.km[k][i]]*s>0;int rk=s>0?k>>3:7-(k>>3);return std::min(rk,4)+std::max(0,3-sh)+ringHits(b,s,by);}
static float squeezeTerm(const Board&h,const Player&p){int o=h.stm;Att me,op;attacks(h.b,o,me);attacks(h.b,-o,op);int sf=safeMoves(h,me,op);return p.wsq*(30-std::min(sf,40))+p.wexp*exposure(h.b,o,op);}
// exits of side o's king on board h: open (not attacked by us), and attacked only by pieces o cannot see ("false")
static void exits(const Board&h,int o,int&open,int&fals,int&total){open=fals=total=0;int k=-1;for(int q=0;q<64;q++)if(h.b[q]==K*o)k=q;if(k<0)return;u64 v=vision(h,o);Board w=h,hid=h;w.b[k]=0;
 for(int q=0;q<64;q++)if(h.b[q]*o<0&&!(v>>q&1))w.b[q]=0; Att all,seen;Board a=h;a.b[k]=0;attacks(a.b,-o,all);attacks(w.b,-o,seen);
 for(int i=0;i<T.kk[k];i++){int t=T.km[k][i];if(h.b[t]*o>0)continue;total++;if(!all.n[t])open++;else if(!seen.n[t])fals++;}}
static float exitTerm(const Board&h,const Player&p){int a,b,n;exits(h,h.stm,a,b,n);if(!n)return 0;return -p.wcl*a+((a==0&&b==1)?p.wfa:0);}
static int evalB(const Board&g,const Ctx&c,int al,int be){int r=c.root;float mat=0,pos=0;
 for(int q=0;q<64;q++){int p=g.b[q];if(!p)continue;int s=p>0?1:-1,t=p*s;if(t<K)mat+=s*r*VAL[t];int rk=s>0?q>>3:7-(q>>3),f=q&7;
  if(t==P)pos+=s*r*(rk>=4?(rk-3)*(rk-3)*8:(f>2&&f<5?rk*4:0)); else if(t==K)pos-=s*r*rk*12;}
  const Player&p=*c.p; {float v0=(p.wm*mat+pos)*(g.stm==r?1:-1),mg=30*std::max(p.wown,p.wopp)+15*p.wking+100; if(v0-mg>=be||v0+mg<=al)return (int)v0;}
 int h1,h2,m1=scan(g.b,r,ringOf(g.b,-r),h1),m2=scan(g.b,-r,ringOf(g.b,r),h2);
 float v=p.wm*mat+pos+p.wown*m1-p.wopp*m2+p.wking*(h1-h2); return (int)(g.stm==r?v:-v);}
static int search(const Board&g,int al,int be,int depth,int qd,const Ctx&c){ Move mv[256];int n; bool q=depth<=0; int best=-WIN*2;
 n=gen(g,mv,q); int sc[256]; for(int i=0;i<n;i++){int cp=abs(g.b[mv[i].t]);if(cp==K)return WIN-g.ply%2; sc[i]=cp?cp*16-abs(g.b[mv[i].f]):(mv[i].pr?mv[i].pr*8:-50);}
 if(q){best=evalB(g,c,al,be);if(best>=be||qd<=0)return best;if(best>al)al=best;} else if(!n)return 0;
 for(int i=0;i<n;i++){int j=i;for(int k=i+1;k<n;k++)if(sc[k]>sc[j])j=k;std::swap(sc[i],sc[j]);std::swap(mv[i],mv[j]);
  Board h=g;apply(h,mv[i]);int v=-search(h,-be,-al,depth-1,q?qd-1:qd,c);if(v>best)best=v;if(v>al)al=v;if(al>=be)break;}
 return best;}
static void sampleBoard(const Mem&m,const Board&g,int s,const float*pr,Rng&r,Board&o){ o=g;int nd[7];needs(m,g,s,nd); u64 hid=~m.vis; for(int q=0;q<64;q++)if(hid>>q&1)o.b[q]=0; if(g.stm!=s)o.ep=-1;
 o.castle&=s>0?3:12;
 auto pick=[&](int t,int q)->float{int rk=q>>3;if(t==P&&(rk==0||rk==7))return 0;return pr?pr[t*64+(s>0?q:q^56)]+1e-5f:1.f;};
 for(int q=0;q<64;q++)if((m.must>>q&1)&&(hid>>q&1)){float w[7],tot=0;for(int t=1;t<7;t++){w[t]=nd[t]>0?pick(t,q)*(pr?1:nd[t]):0;tot+=w[t];}if(tot<=0)continue;float u=r.u()*tot;int t=1;while(t<6&&(u-=w[t])>0)t++;while(t>0&&nd[t]<=0)t--;if(!t)continue;o.b[q]=-t*s;nd[t]--;hid&=~(1ULL<<q);}
 static const int ord[6]={K,Q,R,B,N,P};
 for(int i=0;i<6;i++){int t=ord[i];while(nd[t]-->0){float w[64],tot=0;for(int q=0;q<64;q++){w[q]=(hid>>q&1)?pick(t,q):0;tot+=w[q];}if(tot<=0)break;float u=r.u()*tot;int q=0,last=-1;for(;q<64;q++)if(w[q]>0){last=q;if((u-=w[q])<=0)break;}q=last;o.b[q]=-t*s;hid&=~(1ULL<<q);}}}
static float openingTerm(const Board&g,Move m,float w){int s=g.stm,p=abs(g.b[m.f]),h=s>0?0:56;bool can=g.castle>>(s>0?0:2)&3;if(g.ply>=24)return 0;
 if(m.fl==2)return 3*w; if(p==K&&can)return -2*w; if(p==R&&can)return -w; if((p==N||p==B)&&(m.f&56)==h&&(m.t&56)!=h)return w; return 0;}
// uses only what side s can see (hidden squares count as empty) and its network's guess pr
static void planTerms(const Game&G,const Player&p,const float*pr,const Move*mv,int n,float*adj){const Board&g=G.g;int s=g.stm,mine=s>0?3:12;const Mem&m=G.m[s<0];Board known=g;for(int q=0;q<64;q++)if(!(m.vis>>q&1))known.b[q]=0;
 for(int i=0;i<n;i++){if(mv[i].fl==2)adj[i]+=p.cb;Board h=known;apply(h,mv[i]);if(mv[i].fl!=2&&(g.castle&mine)&&!(h.castle&mine))adj[i]-=p.cl;
  if(p.ln!=0&&m.rem[Q]>0){int k=-1;for(int q=0;q<64;q++)if(h.b[q]==K*s)k=q;static const int up[3]={0,4,5},dn[3]={1,6,7};for(int j=0;j<3;j++){int d=s>0?up[j]:dn[j],L=0;bool blk=false;for(int z=0;z<T.nr[k][d];z++){if(h.b[T.ray[k][d][z]]){blk=true;break;}L++;}if(!blk&&L>=2)adj[i]-=p.ln;}}
  if(p.wfind!=0&&pr){u64 v=vision(h,s)&~m.vis;float a=0;for(int q=0;q<64;q++)if(v>>q&1)a+=pr[6*64+(s>0?q:q^56)];adj[i]+=p.wfind*a;}}}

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
// facts known before each move, used to predict true value minus promised average. Only visible pieces are read.
static const int KC=24; static float CW[4][KC]; static const char*CN="";
static void moveFacts(const Game&G,const Think&t,int i,const float*sb,const int*lv,float*x){const Board&g=G.g;int s=g.stm;Move m=t.mv[i];int c=m.fl==1?(int)P:abs(g.b[m.t]),p=abs(g.b[m.f]);memset(x,0,sizeof(float)*KC);
 x[0]=c==P;x[1]=c==N||c==B;x[2]=c==R;x[3]=c==Q;float cp=c>0;x[4]=cp*(p==K?1.f:VAL[p]/900.f);x[5]=cp*(p==K);
 x[6]=t.A[i];x[7]=t.Wo[i]-t.A[i];x[8]=t.Bo[i]-t.A[i];x[9]=p==N;x[10]=p==B;x[11]=p==R;x[12]=p==Q;x[13]=p==K;
 x[14]=s*((m.t>>3)-(m.f>>3))/7.f;x[15]=(s>0?m.t>>3:7-(m.t>>3))/7.f;x[16]=sb[i]/5.f;x[17]=cp*(lv[1]==1);x[18]=cp*(lv[1]==2);x[19]=cp*(lv[2]==2);x[20]=std::max(abs((m.t>>3)-(m.f>>3)),abs((m.t&7)-(m.f&7)))/7.f;x[21]=x[7]*(lv[0]==0);x[22]=x[7]*(lv[0]==2);x[23]=x[7]*(lv[1]==1);}
API void set_corr(int k,const float*w){memcpy(CW[k],w,sizeof(float)*KC);}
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
 if(p.corr>=0&&t.pp){float b[256],x[KC];scoutBits(G,t.pp,mv,n,b);for(int i=0;i<n;i++){moveFacts(G,t,i,b,lv,x);for(int j=0;j<KC;j++)sc[i]+=CW[p.corr][j]*x[j];}}
 if(p.habit!=0)for(int i=0;i<n;i++){int f=mv[i].f,to=mv[i].t;if(abs(g.b[f])!=K&&((to>>3)-(f>>3))*s>0)sc[i]+=p.habit*((to&7)-3.5)/3.5;}
 double tmp=g.ply<10?p.openTemp:p.temp; int bi=0;double bv=-1e9;for(int i=0;i<n;i++){double u=r.u();double v=sc[i]-tmp*std::log(-std::log(u<1e-12?1e-12:u)+1e-300);if(v>bv){bv=v;bi=i;}} if(outScores)memcpy(outScores,sc,sizeof(double)*n);
 t.bi=bi;return mv[bi];}
// ---------- C API ----------
API int nf(){return NF;}
API void set_net(int id,int ch,int layers,const float*w,int n){nets[id].ch=ch;nets[id].layers=layers;nets[id].w.assign(w,w+n);}
API void net_forward(int id,const float*x,float*pr){forward(nets[id],x,pr);}
static Game G1; static Move L1[256];
API void g_new(){startGame(G1);} API int g_moves(int*o){int n=gen(G1.g,L1);for(int i=0;i<n;i++)o[i]=L1[i].f|L1[i].t<<6|L1[i].pr<<12;return n;}
API void g_play(int i){gen(G1.g,L1);play(G1,L1[i]);} API int g_over(){return G1.over;} API int g_res(){return G1.res;} API int g_stm(){return G1.g.stm;} API int g_lastcap(){return G1.lastCap;}
API void g_board(int*o){for(int i=0;i<64;i++)o[i]=G1.g.b[i];}
API void g_view(int s,int*vis,int*must){for(int i=0;i<64;i++){vis[i]=G1.m[s<0].vis>>i&1;must[i]=G1.m[s<0].must>>i&1;}}
API void g_belief(int net,int s,float*pr){float x[NF*64];features(G1.m[s<0],G1.g,s,x);forward(nets[net],x,pr);}
API void g_features(int s,float*x){features(G1.m[s<0],G1.g,s,x);}
static Player mkP(const float*a);
API int g_think2(const float*w,int seed){Player p=mkP(w);Rng r{(u64)seed*0x9E3779B97F4A7C15ULL+88172645463325252ULL};for(int i=0;i<5;i++)r.next();Move m=choose(G1,p,r);int n=gen(G1.g,L1);for(int i=0;i<n;i++)if(!memcmp(&L1[i],&m,sizeof m))return i;return 0;}
API int g_think(int kind,int net,int samples,int depth,const float*w,int seed){Player p{kind,net,samples,depth,w[0],w[1],w[2],w[3],w[4],w[5],w[6],w[7],w[8],w[9],0,0,w[10],w[11],w[12],w[13]};Rng r{(u64)seed*0x9E3779B97F4A7C15ULL+88172645463325252ULL};for(int i=0;i<5;i++)r.next();Move m=choose(G1,p,r);int n=gen(G1.g,L1);for(int i=0;i<n;i++)if(!memcmp(&L1[i],&m,sizeof m))return i;return 0;}
#ifndef __wasm__
// Asymmetries in the spirit of Smet, Calbert, Scholz et al. (2003) and Scholz et al. (2005), DSTO: side A starts without a piece
// (HP 1 pawn .. 5 queen), sees each hidden square with chance HS, or moves twice in a row with chance HT.
static Player mkP(const float*a){Player p{(int)a[0],(int)a[1],(int)a[2],(int)a[3],a[4],a[5],a[6],a[7],a[8],a[9],a[10],a[11],a[12],a[13],a[14],a[15],a[16],a[17],a[18],a[19]};p.rc=a[20];p.scale=a[21];p.sw=a[22];p.sgate=a[23];p.sth=a[24];p.fam=(int)a[25];for(int i=0;i<13;i++)p.rl[i]=a[26+i];p.corr=(int)a[39]-1;return p;}
static int HP=0; static float HT=0,HS=0; API void set_handicap(int p,float tempo,float sight){HP=p;HT=tempo;HS=sight;}
// skip-a-turn test on the true board: does the side to move do better by passing, and has it a quiet move that costs nothing?
static void passTest(const Board&g,bool&zug,bool&quiet){static const Player N0{CHEAT,0,1,1,1,4,4,6,0,0,0};Ctx c{&N0,g.stm};Board z=g;z.stm=-g.stm;z.ep=-1;int pv=-search(z,-2*WIN,2*WIN,1,4,c),best=-3*WIN;quiet=false;Move mv[256];int n=gen(g,mv);
 for(int i=0;i<n;i++){Board h=g;apply(h,mv[i]);int v=-search(h,-2*WIN,2*WIN,1,4,c);best=std::max(best,v);if(!g.b[mv[i].t]&&mv[i].fl!=1&&!mv[i].pr&&v>=pv-50)quiet=true;}zug=pv-best>=50;}
static int DIAG=0; API void set_diag(int d){DIAG=d;}
static int SQ=6; API void set_squeeze(int t){SQ=t;}
// play a match; A is white in even games. Per game (30 numbers): result for A, plies, A's lowest material balance, longest run of plies
// A was 3+ pawns down, final balance, enemy turns with <=SQ safe moves while it still has 6+ men (squeezed), squeeze then king opened by the enemy's own move
// within 5 turns, the same then ending in A taking the king within 10 turns, mean enemy safe moves x10, enemy moves that opened their king,
// safe moves x10 of A and of the enemy averaged over plies 16-23 (-1 if the game ended first), balance at ply 23, A's colour,
// ply of castling for A and the enemy, ply at which each king first left files d-f for a-c or g-h (-1 never).
// With set_diag(1): boxed-in turns without/with a false exit, king steps on them, how many led to a win within 20 plies, squeezed turns where
// passing was better, squeezed turns with no harmless quiet move, all turns where passing was better, all turns tested.
// rec: optional training rows (features*255, truth classes), sampled at rate recp from side(s) recWho (1 A, 2 B, 3 both)
API long match(const float*pa,const float*pb,int games,long seed,int threads,int*out,uint8_t*X,uint8_t*Y,long cap,float recp,int recWho,int randPlies){
 auto mk=[](const float*a){return mkP(a);};Player A=mk(pa),Bp=mk(pb);
 std::atomic<int> nx(0);std::atomic<long> rows(0);std::vector<std::thread> th;
 for(int t=0;t<threads;t++)th.emplace_back([&]{for(;;){int i=nx++;if(i>=games)break;Rng r{(u64)(seed+i/2)*0x9E3779B97F4A7C15ULL+88172645463325252ULL};for(int k=0;k<8;k++)r.next();
  Player Ag=A;int code=0,lvn[13]={0};if(A.fam>=0){int m3=1;for(int l=FAM0[A.fam];l<FAM0[A.fam+1];l++){int d=r.n(3);Ag.rl[l]=(d-1)*.5f;code+=m3*d;m3*=3;}}
  Game G;startGame(G);int as=i%2?-1:1;G.er.s=r.next()|1;G.sight[as<0]=HS;
  if(HP){static const int col[6]={0,0,1,2,0,3};int c=HP==P?r.n(8):col[HP],q=(as>0?(HP==P?8:0):(HP==P?48:56))+c;G.g.b[q]=0;G.m[as>0].rem[HP]--;}
  if(HP||HS>0){updMem(G.m[0],G.g,1,G.extra(0));updMem(G.m[1],G.g,-1,G.extra(1));}
  double sA=0,sB=0;int nS=0,m20=0; std::vector<int> ev[2];int stp[2]={0,0},onto=0,zq=0,nq=0,za=0,ta=0; int cst[2]={-1,-1},lv[2]={-1,-1}; int low=0,run=0,best=0,mat=0,nsq=0,turns=0,ssum=0,lastSq=-99,lastEx=-99,full=0,seq=0,nex=0;
  while(!G.over){int s=G.g.stm;bool a=s==as;
   if(X&&(recWho&(a?1:2))&&r.u()<recp){long k=rows++;if(k<cap){float x[NF*64];features(G.m[s<0],G.g,s,x);uint8_t*xx=X+k*NF*64;for(int j=0;j<NF*64;j++)xx[j]=(uint8_t)(x[j]*255+.5f);for(int q=0;q<64;q++){int z=s>0?q:q^56;int v=-G.g.b[q]*s;Y[k*64+z]=v>0?v:0;}}}
   Move m; if(G.g.ply<randPlies){Move l[256];int n=gen(G.g,l);m=l[r.n(n)];for(int z=0;z<n;z++)if(abs(G.g.b[l[z].t])==K)m=l[z];}else {int lv[5]={-1,0,0,0,0};m=choose(G,a?Ag:Bp,r,nullptr,nullptr,a?lv:nullptr);if(a&&lv[0]>=0)for(int f=0;f<5;f++)lvn[FAM0[f]+lv[f]]++;} 
   {int k=a?0:1;if(m.fl==2)cst[k]=G.g.ply;if(abs(G.g.b[m.f])==K&&lv[k]<0&&((m.t&7)<=2||(m.t&7)>=6))lv[k]=G.g.ply;}
   if(DIAG&&!a&&G.g.ply>=10){int e0,e1,en;exits(G.g,s,e0,e1,en);if(en&&!e0){int k=e1>0;ev[k].push_back(G.g.ply);if(abs(G.g.b[m.f])==K&&m.fl!=2){stp[k]++;onto+=k;}}
    Att x,y;attacks(G.g.b,s,x);attacks(G.g.b,-s,y);int un=0;for(int q=0;q<64;q++)un+=G.g.b[q]*s>0;bool z,qt;passTest(G.g,z,qt);ta++;za+=z;if(safeMoves(G.g,x,y)<=SQ&&un>=6){zq+=z;nq+=!qt;}}
   if(a)play(G,m); else {Att me,op;attacks(G.g.b,s,me);attacks(G.g.b,-s,op);int sf=std::min(60,safeMoves(G.g,me,op));turns++;ssum+=sf;int un=0;for(int q=0;q<64;q++)un+=G.g.b[q]*s>0;if(sf<=SQ&&un>=6){nsq++;lastSq=G.g.ply;}int e0=ringHits(G.g.b,s,op);play(G,m);
    if(!G.over){attacks(G.g.b,-s,op);int e1=ringHits(G.g.b,s,op);if(e1>e0&&e1>=3){nex++;if(G.g.ply-lastSq<=11){seq=1;lastEx=G.g.ply;}}}}
   if(G.over&&G.res==as&&G.g.ply-lastEx<=20)full=1;
   mat=0;for(int q=0;q<64;q++){int p=abs(G.g.b[q]);if(p&&p<K)mat+=(G.g.b[q]*as>0?1:-1)*VAL[p];}low=std::min(low,mat);if(!G.over&&G.g.ply>=16&&G.g.ply<24){Board h=G.g;Att x,y;attacks(h.b,as,x);attacks(h.b,-as,y);h.stm=as;h.ep=-1;sA+=std::min(60,safeMoves(h,x,y));h.stm=-as;sB+=std::min(60,safeMoves(h,y,x));nS++;m20=mat;}
   if(!G.over&&s==as&&HT>0&&r.u()<HT)pass(G);
   run=mat<=-300?run+1:0;best=std::max(best,run);}
  int*o=out+i*45;for(int l=0;l<13;l++)o[30+l]=lvn[l];o[43]=code;o[44]=0;o[0]=G.res*as;o[1]=G.g.ply;o[2]=low;o[3]=best;o[4]=mat;o[5]=nsq;o[6]=seq;o[7]=full;o[8]=turns?ssum*10/turns:0;o[9]=nex;o[10]=nS?(int)(sA*10/nS):-1;o[11]=nS?(int)(sB*10/nS):-1;o[12]=m20;o[13]=as;o[14]=cst[0];o[15]=cst[1];o[16]=lv[0];o[17]=lv[1];for(int k=0;k<2;k++){int w=0;if(G.res==as)for(int e:ev[k])w+=G.g.ply-e<=20;o[18+k]=ev[k].size();o[20+k]=stp[k];o[22+k]=w;}o[24]=zq;o[25]=nq;o[26]=za;o[27]=ta;o[28]=onto;o[29]=0;}});
 for(auto&t:th)t.join();return std::min(cap,rows.load());}
#endif
#ifndef __wasm__
// check of the measures on any position: out = safe moves, legal moves, better off skipping, has a harmless quiet move, value of skipping minus best move
API void measure(const int*b,int stm,int ep,int depth,int*out){Board g;memset(&g,0,sizeof g);for(int i=0;i<64;i++)g.b[i]=b[i];g.stm=stm;g.ep=ep;Att x,y;attacks(g.b,stm,x);attacks(g.b,-stm,y);out[0]=safeMoves(g,x,y);Move mv[256];int n=gen(g,mv);out[1]=n;
 static const Player N0{CHEAT,0,1,1,1,4,4,6,0,0,0};Ctx c{&N0,stm};Board z=g;z.stm=-stm;z.ep=-1;int pv=-search(z,-2*WIN,2*WIN,depth,4,c),best=-3*WIN,q=0;for(int i=0;i<n;i++){Board h=g;apply(h,mv[i]);int v=-search(h,-2*WIN,2*WIN,depth,4,c);best=std::max(best,v);if(!g.b[mv[i].t]&&mv[i].fl!=1&&!mv[i].pr&&v>=pv-50)q=1;}
 out[2]=pv-best>=50;out[3]=q;out[4]=pv-best;}
#endif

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

#ifndef __wasm__
// every legal move of sampled turns: game, turn, promised average, true value, facts
API long dump(const float*pa,int games,long seed,int threads,float rate,float*R,long cap){Player p=mkP(pa);std::atomic<int> nx(0);std::atomic<long> rows(0);std::atomic<int> turn(0);std::vector<std::thread> th;
 for(int q=0;q<threads;q++)th.emplace_back([&]{std::vector<double>V;for(;;){int i=nx++;if(i>=games)break;Rng r{(u64)(seed+i)*0x9E3779B97F4A7C15ULL+88172645463325252ULL};for(int k=0;k<8;k++)r.next();Rng r2{r.next()|1};Game G;startGame(G);
  while(!G.over){Think t;int lv[5];Move m=choose(G,p,r,nullptr,&t,lv);if(t.bi>=0&&t.pp&&r2.u()<rate){int n=t.n,id=turn++;long k=rows.fetch_add(n);if(k+n<=cap){float adj[256]={0},sb[256];values(G,p,r2,t.pp,t.mv,n,1,CHEAT,adj,V);scoutBits(G,t.pp,t.mv,n,sb);
    for(int j=0;j<n;j++){float*o=R+(k+j)*(KC+4);o[0]=i;o[1]=id;o[2]=t.A[j];o[3]=V[j];moveFacts(G,t,j,sb,lv,o+4);}}}play(G,m);}}});
 for(auto&t:th)t.join();return std::min(cap,rows.load());}
#endif
