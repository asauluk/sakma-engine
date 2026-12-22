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
struct Move{i8 f,t,pr,fl;}; // fl: 1 en passant, 2 castle, 4 double push, 5 secret queen reveals itself, 6 drop of piece pr on t (f = t)
struct Board{ i8 b[64]; i8 stm; i8 castle; i8 ep; int16_t half; int16_t ply; i8 sec[2]; i8 hand[2][2]; }; // sec: square+1 of White's and Black's secret queen (0 = none, the normal game); hand: rooks and bishops held in trophy chess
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
// Sniper pawn variant (off by default): a pawn may take an unguarded enemy rook anywhere along its open forward diagonals.
static int SNIPE=0;
// Trophy chess (off by default): a captured rook or bishop joins the capturer, who may place it on an empty square instead of moving.
static int TROPHY=0;
// how many of side s's men guard square t; who = square of the last one found
static int guards(const i8*b,int t,int s,int*who=nullptr){int n=0;auto hit=[&](int q){n++;if(who)*who=q;};int c=t&7,u=t-8*s;if(u>=0&&u<64){if(c>0&&b[u-1]==P*s)hit(u-1);if(c<7&&b[u+1]==P*s)hit(u+1);}
 for(int i=0;i<T.nk[t];i++)if(b[T.kn[t][i]]==N*s)hit(T.kn[t][i]);for(int i=0;i<T.kk[t];i++)if(b[T.km[t][i]]==K*s)hit(T.km[t][i]);
 for(int d=0;d<8;d++)for(int i=0;i<T.nr[t][d];i++){int q=T.ray[t][d][i],p=b[q]*s;if(!p)continue;if(p==Q||p==(d<4?R:B))hit(q);break;}return n;}
static int gen(const Board&g,Move*out,bool capsOnly=false){ Move*m=out;int s=g.stm;
 for(int f=0;f<64;f++){int p=g.b[f]*s; if(p<=0)continue;
  if(p==P){int r=f>>3,c=f&7,t=f+8*s; if(t<0||t>63)continue;
   if(!g.b[t]&&(!capsOnly||(t>>3)==0||(t>>3)==7)){addP(m,f,t,0); if(!capsOnly&&r==(s>0?1:6)&&!g.b[t+8*s])*m++={(i8)f,(i8)(t+8*s),0,4};}
   if(SNIPE)for(int d=-1;d<=1;d+=2)for(int k=1;;k++){int cc=c+d*k,rr=r+s*k;if(cc<0||cc>7||rr<0||rr>7)break;int u=rr*8+cc;if(!g.b[u])continue;if(k>1&&g.b[u]==-R*s&&!guards(g.b,u,-s))addP(m,f,u,0);break;}
   if(g.sec[s<0]==f+1)for(int d=0;d<8;d++)for(int i=0;i<T.nr[f][d];i++){int u=T.ray[f][d][i],q=g.b[u],fw=(u-f)*s;if(own(q,s))break;bool pawnlike=q?(i==0&&(fw==7||fw==9)):(fw==8||(fw==16&&r==(s>0?1:6)));if(!pawnlike&&(q||!capsOnly))*m++={(i8)f,(i8)u,0,5};if(q)break;}
   for(int d=-1;d<=1;d+=2){ if(c+d<0||c+d>7)continue; int u=t+d; if(own(g.b[u],-s))addP(m,f,u,0); else if(u==g.ep&&!g.b[u]&&(u>>3)==(s>0?5:2))*m++={(i8)f,(i8)u,0,1};}
  } else if(p==N||p==K){int n=p==N?T.nk[f]:T.kk[f];const i8*l=p==N?T.kn[f]:T.km[f];
   for(int i=0;i<n;i++){int t=l[i]; if(capsOnly?own(g.b[t],-s):!own(g.b[t],s))*m++={(i8)f,(i8)t,0,0};}
   if(p==K&&!capsOnly){int h=s>0?0:56,bit=s>0?0:2; if(f==h+4){
     if((g.castle>>bit&1)&&g.b[h+7]==R*s&&!g.b[h+5]&&!g.b[h+6])*m++={(i8)f,(i8)(h+6),0,2};
     if((g.castle>>(bit+1)&1)&&g.b[h]==R*s&&!g.b[h+1]&&!g.b[h+2]&&!g.b[h+3])*m++={(i8)f,(i8)(h+2),0,2};}}
  } else {int a=p==B?4:0,e=p==R?4:8; for(int d=a;d<e;d++)for(int i=0;i<T.nr[f][d];i++){int t=T.ray[f][d][i],q=g.b[t];
    if(!q){if(!capsOnly)*m++={(i8)f,(i8)t,0,0};}else{if(own(q,-s))*m++={(i8)f,(i8)t,0,0};break;}}}
 }
 if(TROPHY&&!capsOnly)for(int k=0;k<2;k++)if(g.hand[s<0][k])for(int q=0;q<64&&m-out<250;q++)if(!g.b[q])*m++={(i8)q,(i8)q,(i8)(k?B:R),6};
 return m-out;}
static int apply(Board&g,Move m){ if(m.fl==6){g.b[m.t]=m.pr*g.stm;g.hand[g.stm<0][m.pr==B]--;g.ep=-1;g.half=0;g.stm=-g.stm;g.ply++;return 0;} int s=g.stm,p=g.b[m.f],cap=g.b[m.t]; g.b[m.f]=0; g.b[m.t]=m.pr?m.pr*s:p;
 if(m.fl==1){cap=g.b[m.t-8*s];g.b[m.t-8*s]=0;}
 if(m.fl==2){int h=m.f&56; if((m.t&7)==6){g.b[h+7]=0;g.b[h+5]=R*s;}else{g.b[h]=0;g.b[h+3]=R*s;}}
 auto cl=[&](int q){ if(q==4)g.castle&=~3; if(q==60)g.castle&=~12; if(q==7)g.castle&=~1; if(q==0)g.castle&=~2; if(q==63)g.castle&=~4; if(q==56)g.castle&=~8;};
 if(TROPHY&&(abs(cap)==R||abs(cap)==B))g.hand[s<0][abs(cap)==B]++;
 if(g.sec[0]|g.sec[1]){i8&me=g.sec[s<0],&op=g.sec[s>0];if(me==m.f+1){if(m.fl==5){g.b[m.t]=Q*s;me=0;}else me=m.pr?0:m.t+1;}if(cap&&op==(m.fl==1?m.t-8*s:m.t)+1)op=0;}
 cl(m.f);cl(m.t); g.ep=m.fl==4?m.f+8*s:-1; g.half=(cap||abs(p)==P)?0:g.half+1; g.stm=-s; g.ply++; return cap;}
// what side s sees: own pieces plus every square its pieces can move to
static u64 vision(const Board&g,int s,u64*blocked=nullptr){ Board h=g;h.stm=s; if(g.stm!=s)h.ep=-1; Move mv[256];int n=gen(h,mv);u64 v=0,bl=0;
 for(int i=0;i<n;i++){v|=1ULL<<mv[i].t; if(mv[i].fl==1)v|=1ULL<<(mv[i].t-8*s);}
 for(int q=0;q<64;q++)if(own(g.b[q],s))v|=1ULL<<q;
 if(blocked){for(int q=0;q<64;q++)if(g.b[q]==P*s){int t=q+8*s;if(t>=0&&t<64&&g.b[t]&&!(v>>t&1))bl|=1ULL<<t; } *blocked=bl;}
 return v;}
// what one side remembers
struct Mem{ float seen[6][64]; float loss[64]; int rem[7]; u64 vis,must; int lostNow; int land; }; // land: square where we know the enemy's last move ended (-1 unknown)
static void initMem(Mem&m){memset(&m,0,sizeof m);int r[7]={0,8,2,2,2,1,1};memcpy(m.rem,r,sizeof r);m.lostNow=-1;m.land=-1;}
// extra: squares revealed on top of normal sight (used only by the asymmetry experiments)
static void updMem(Mem&m,const Board&g,int s,u64 extra=0){ u64 bl; m.vis=vision(g,s,&bl)|extra; bl&=~m.vis; m.must=bl; if(m.lostNow>=0&&!(m.vis>>m.lostNow&1))m.must|=1ULL<<m.lostNow;
 for(int q=0;q<64;q++){ m.loss[q]*=0.9f; bool v=m.vis>>q&1; for(int t=0;t<6;t++){ if(v)m.seen[t][q]=(g.b[q]*s==-(t+1))?1.f:0.f; else m.seen[t][q]*=0.93f; }}
 if(m.lostNow>=0)m.loss[m.lostNow]=1;}
struct Game{ double sight[2]={0,0}; Rng er{88172645463325252ULL}; u64 extra(int i){u64 x=0;if(sight[i]>0)for(int q=0;q<64;q++)if(er.u()<sight[i])x|=1ULL<<q;return x;}
 Board g; Mem m[2]; std::vector<u64> hist; int res; bool over; int lastCap; };
static u64 hashB(const Board&g){u64 h=1469598103934665603ULL;for(int i=0;i<64;i++){h^=(uint8_t)g.b[i];h*=1099511628211ULL;}for(int k=0;k<4;k++){h^=(uint8_t)g.hand[k>>1][k&1]+k*16;h*=TROPHY?1099511628211ULL:1;if(!TROPHY)h^=k*16;}h^=(uint8_t)g.stm|(g.castle<<8)|((uint8_t)g.ep<<16);h*=1099511628211ULL;return h;}
static void startGame(Game&G){initBoard(G.g);G.hist.clear();G.res=0;G.over=false;G.lastCap=0;for(int i=0;i<2;i++){initMem(G.m[i]);updMem(G.m[i],G.g,i?-1:1);}G.hist.push_back(hashB(G.g));}
static void play(Game&G,Move mv){ int s=G.g.stm; int cap=apply(G.g,mv); G.lastCap=cap; Mem&me=G.m[s<0],&op=G.m[s>0];
 if(cap){int c=abs(cap); if(me.rem[c]>0)me.rem[c]--; else if(me.rem[P]>0)me.rem[P]--; }
 me.lostNow=-1; op.lostNow=cap?(mv.fl==1?-1:mv.t):-1;
 if(cap&&mv.fl==1)op.loss[mv.t-8*s]=1;
 updMem(me,G.g,s,G.extra(s<0));updMem(op,G.g,-s,G.extra(s>0));
 me.land=-1;op.land=(op.lostNow>=0||(op.vis>>mv.t&1))?mv.t:-1;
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
struct Player{ int kind,net,samples,depth; float wm,wown,wopp,wking,temp,openTemp,habit,wsq,wexp,wdev,wcl,wfa,cb,cl,ln,wfind,wloose,sw,whide,hideFair,wleaf,keep,drook,wdan,dnet; float rc=0,rbeh=0,wq=0,wall=0; };
// wdan: weight of the danger to our king on the best six moves; dnet: slot of the danger network, or minus the number of guessed boards
// drook: added to the rook's value in the evaluation
// whide: cost of the enemy's odds on our king's square; hideFair 0 uses the enemy's real memory (a ceiling, not playable), 1 guesses it,
// 2 and 3 are the same two but only ask whether the king is in plain sight // cb castling bonus, cl cost of losing both rights, ln cost per open line to our king (from the castling study)
// wloose: cost of leaving a piece unguarded, per pawn of its value (close our own weak points first)
// sw=1: switch aims instead of pursuing all at once, see aim()
// wleaf: cost per open exit of the enemy king, counted wherever the search stops, so a deeper search can plan a squeeze
// keep: with depth 2+, only this many of the best one-move-ahead moves get the deeper search (0 = all)
// wfind: reward for looking at squares where the hidden enemy king may stand
 // wcl: reward per closed exit of the enemy king; wfa: bonus for leaving exactly one false exit
 // wdev: opening rule, develop and castle in the first 12 moves
 // wsq: reward for each safe move taken from the enemy; wexp: reward for an exposed enemy king
  // habit>0 prefers advancing on files e-h, <0 on files a-d
struct Ctx{const Player*p;int root;};
static int scan(const i8*b,int s,u64 ring,int&hits,u64&hm){int mob=0;hits=0;hm=0;
 for(int f=0;f<64;f++){int p=b[f]*s;if(p<=0)continue;
  if(p==P){int t=f+8*s,c=f&7;if(t<0||t>63)continue; if(c>0){hits+=ring>>(t-1)&1;hm|=1ULL<<(t-1);} if(c<7){hits+=ring>>(t+1)&1;hm|=1ULL<<(t+1);} mob+=!b[t];}
  else if(p==N||p==K){int n=p==N?T.nk[f]:T.kk[f];const i8*l=p==N?T.kn[f]:T.km[f];if(p==K){for(int i=0;i<n;i++)hm|=1ULL<<l[i];continue;}for(int i=0;i<n;i++){int t=l[i];if(b[t]*s<=0)mob++;{hits+=ring>>t&1;hm|=1ULL<<t;}}}
  else{int a=p==B?4:0,e=p==R?4:8;for(int d=a;d<e;d++)for(int i=0;i<T.nr[f][d];i++){int t=T.ray[f][d][i];{hits+=ring>>t&1;hm|=1ULL<<t;}if(b[t]){mob+=b[t]*s<0;break;}mob++;}}}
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
 for(int q=0;q<64;q++){int p=g.b[q];if(!p)continue;int s=p>0?1:-1,t=p*s;if(t<K)mat+=s*r*(VAL[t]+(t==R?c.p->drook:0));int rk=s>0?q>>3:7-(q>>3),f=q&7;
  if(t==P)pos+=s*r*(rk>=4?(rk-3)*(rk-3)*8:(f>2&&f<5?rk*4:0)); else if(t==K)pos-=s*r*rk*12;}
  if(g.sec[0]|g.sec[1])mat+=(VAL[Q]-VAL[P])*r*((g.sec[0]>0)-(g.sec[1]>0));
  if(TROPHY)mat+=r*(VAL[R]*(g.hand[0][0]-g.hand[1][0])+VAL[B]*(g.hand[0][1]-g.hand[1][1]));
  const Player&p=*c.p; {float v0=(p.wm*mat+pos)*(g.stm==r?1:-1),mg=30*std::max(p.wown,p.wopp)+15*p.wking+100+8*p.wleaf; if(v0-mg>=be||v0+mg<=al)return (int)v0;}
 int h1,h2;u64 a1,a2,ring=ringOf(g.b,-r);int m1=scan(g.b,r,ring,h1,a1),m2=scan(g.b,-r,ringOf(g.b,r),h2,a2);
 float v=p.wm*mat+pos+p.wown*m1-p.wopp*m2+p.wking*(h1-h2); if(p.wleaf!=0){u64 e=ring&~a1;int o=0;for(;e;e&=e-1)o+=g.b[__builtin_ctzll(e)]*r>=0;v-=p.wleaf*o;} return (int)(g.stm==r?v:-v);}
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
// Which aim now? Uses only what side s knows: its own king, the captured pieces and its network's guess.
// 0 safe: king still in the centre with castling possible, or we are 2+ pawns behind (be hard to beat before attacking)
// 1 scout: we are safe but no square holds the enemy king with odds of one half or better (advance knowledge)
// 2 strike: king found, material about level (press the king)   3 squeeze: king found and 2+ pawns ahead (take its ways out)
static int aim(const Game&G,int s,const float*pr){const Board&g=G.g;const Mem&m=G.m[s<0];int bal=0;for(int q=0;q<64;q++){int p=g.b[q]*s;if(p>0&&p<K)bal+=VAL[p];}for(int t=1;t<K;t++)bal-=VAL[t]*m.rem[t];
 if((g.ply<24&&(g.castle&(s>0?3:12))&&m.rem[Q]>0)||bal<=-200)return 0;
 float top=0;for(int q=0;q<64;q++){if((m.vis>>q&1)&&g.b[q]==-K*s)top=1;else if(!(m.vis>>q&1)&&pr)top=std::max(top,pr[6*64+(s>0?q:q^56)]);}
 return top<.5f?1:bal>=200?3:2;}
static Player withAim(Player p,int a){if(a!=0)p.cb=p.cl=p.ln=0;if(a!=1)p.wfind=0;if(a!=3)p.wcl=p.wfa=p.wsq=p.wexp=0;if(a==2)p.wking*=2;return p;}
// odds the enemy's network gives our king's square once we have played mv on board b, given the enemy's memory em before the move
static float kingOdds(const Board&b,Mem em,Move mv,int s,int net,bool seenOnly=false){Board h=b;int cap=apply(h,mv);em.lostNow=cap&&mv.fl!=1?mv.t:-1;updMem(em,h,-s);float x[NF*64],pr[7*64];features(em,h,-s,x);int k=-1;for(int q=0;q<64;q++)if(h.b[q]==K*s)k=q;if(k<0)return 0;if(em.vis>>k&1)return 1;if(seenOnly)return 0;forward(nets[net],x,pr);return pr[6*64+(-s>0?k:k^56)];}
static std::atomic<long> KO(0),KN(0);
// The enemy did not take our king last turn, so any attack on it now comes from its last move. Class of a guessed board o:
// 0 king not attacked, 1 attacked by the piece we saw land, 2 by another one although we saw the last move, 3 by one piece, last move unseen, 4 by several
static int attackClass(const Board&o,const Mem&m,int s,int k){int w,c=guards(o.b,k,-s,&w);return !c?0:c>1?4:m.land<0?3:w==m.land?1:2;}
// what side s knows before its move, with the move made on it: input of the danger network. Returns our king's square.
static int dangerInput(const Board&g,const Mem&m,Move mv,int s,float*x,Board&h){h=g;int cap=apply(h,mv);Mem w=m;if(cap&&w.rem[abs(cap)]>0)w.rem[abs(cap)]--;features(w,h,s,x);for(int q=0;q<64;q++)if(h.b[q]==K*s)return q;return -1;}
// share of nb guessed boards on which the enemy can take our king after each of the moves ix[0..top), boards weighed by attackClass (E22)
static void dangerShare(const Board&g,const Mem&m,int s,const float*pr,Rng&r,int nb,const Move*mv,const int*ix,int top,double*out){static const double LW[5]={1,.51,.05,.39,.16};double w=0;int k0=-1,kq[6];
 for(int q=0;q<64;q++)if(g.b[q]==K*s)k0=q;for(int j=0;j<top;j++){out[j]=0;const Move&c=mv[ix[j]];kq[j]=c.f==k0?c.t:k0;}
 for(int b=0;b<nb;b++){Board o;sampleBoard(m,g,s,pr,r,o);double u=LW[attackClass(o,m,s,k0)];w+=u;for(int j=0;j<top;j++){Board h=o;apply(h,mv[ix[j]]);if(guards(h.b,kq[j],-s))out[j]+=u;}}
 for(int j=0;j<top;j++)out[j]/=std::max(w,1e-9);}
static float danger(const Board&g,const Mem&m,Move mv,int s,int net){float x[NF*64],pr[7*64];Board h;int k=dangerInput(g,m,mv,s,x,h);if(k<0)return 0;forward(nets[net],x,pr);return pr[64+(s>0?k:k^56)];}
// ---- unseen strikes on our queen. Everything here is read from what side s sees and remembers, plus guessed boards.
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
// most the enemy (side -s) could win by taking one of our knights, bishops, rooks or queen; no search
static int bestLoss(const i8*b,int s){Att th;attacks(b,-s,th);int best=0;for(int q=0;q<64;q++){int x=b[q]*s;if(x<N||x>Q||!th.n[q])continue;int v=VAL[x];if(v<=best)continue;if(guards(b,q,s))v-=th.lo[q];best=std::max(best,v);}return best;}
static void planTerms(const Game&G,const Player&p,const float*pr,const Move*mv,int n,float*adj){const Board&g=G.g;int s=g.stm,mine=s>0?3:12;const Mem&m=G.m[s<0];Board known=g;for(int q=0;q<64;q++)if(!(m.vis>>q&1))known.b[q]=0;
 for(int i=0;i<n;i++){if(mv[i].fl==2)adj[i]+=p.cb;Board h=known;apply(h,mv[i]);if(mv[i].fl!=2&&(g.castle&mine)&&!(h.castle&mine))adj[i]-=p.cl;
  if(p.ln!=0&&m.rem[Q]>0){int k=-1;for(int q=0;q<64;q++)if(h.b[q]==K*s)k=q;static const int up[3]={0,4,5},dn[3]={1,6,7};for(int j=0;j<3;j++){int d=s>0?up[j]:dn[j],L=0;bool blk=false;for(int z=0;z<T.nr[k][d];z++){if(h.b[T.ray[k][d][z]]){blk=true;break;}L++;}if(!blk&&L>=2)adj[i]-=p.ln;}}
  if(p.wloose!=0){Att me;attacks(h.b,s,me);for(int q=0;q<64;q++){int t=h.b[q]*s;if(t>P&&t<K&&!me.n[q])adj[i]-=p.wloose*VAL[t]/100;}}
  if(p.wfind!=0&&pr){u64 v=vision(h,s)&~m.vis;float a=0;for(int q=0;q<64;q++)if(v>>q&1)a+=pr[6*64+(s>0?q:q^56)];adj[i]+=p.wfind*a;}}}
static Move choose(const Game&G,const Player&p0,Rng&r,double*outScores=nullptr){ Player p=p0; const Board&g=G.g;int s=g.stm;const Mem&m=G.m[s<0];Move mv[256];int n=gen(g,mv);
 if(p.kind==RANDOM)return mv[r.n(n)];
 for(int i=0;i<n;i++)if(abs(g.b[mv[i].t])==K)return mv[i];
 if(p.kind==GREEDY){int bi=r.n(n),bv=0;for(int i=0;i<n;i++){int v=VAL[abs(g.b[mv[i].t])]+(mv[i].pr==Q?800:0);if(v>bv){bv=v;bi=i;}}return mv[bi];}
 float pr[7*64]; const float*pp=nullptr; if(p.kind==LEARNED){float x[NF*64];features(m,g,s,x);forward(nets[p.net],x,pr);pp=pr;}
 if(p.sw!=0)p=withAim(p,aim(G,s,pp));
 float adj[256]={0}; if(p.cb!=0||p.cl!=0||p.ln!=0||p.wfind!=0||p.wloose!=0)planTerms(G,p,pp,mv,n,adj);
 int S=(p.kind==CHEAT||p.kind==SIGHT)?1:p.samples; double sc[256]={0}; Ctx c{&p,s};
 std::vector<Board> bs(S);
 for(int k=0;k<S;k++){Board o; if(p.kind==CHEAT)o=g; else if(p.kind==SIGHT){o=g;for(int q=0;q<64;q++)if(!(m.vis>>q&1))o.b[q]=0;} else sampleBoard(m,g,s,pp,r,o);
  bs[k]=o;}
 // with keep set, look one move ahead first and search deeper only from the most promising moves; a score beyond 2,400 (four pawns of slack past a queen) is as good as won or lost
 bool use[256];std::fill(use,use+n,true);int WB=2*WIN;std::vector<double> U((size_t)S*n);auto pass=[&](int d){for(int k=0;k<S;k++)for(int i=0;i<n;i++)if(use[i]){Board h=bs[k];apply(h,mv[i]);int v=-search(h,-WB,WB,d-1,4,c);if(abs(v)<WIN/2)v+=(int)adj[i];if((p.wcl!=0||p.wfa!=0)&&abs(v)<WIN/2)v+=(int)exitTerm(h,p);if(p.wdev!=0&&abs(v)<WIN/2)v+=(int)openingTerm(g,mv[i],p.wdev);if((p.wsq!=0||p.wexp!=0)&&abs(v)<WIN/2)v+=(int)squeezeTerm(h,p);double z=std::tanh(v/600.0);U[(size_t)k*n+i]=z;sc[i]+=z/S;}};
 if(p.depth>1&&p.keep>0&&n>p.keep){pass(1);int ix[256],top=(int)p.keep;for(int i=0;i<n;i++)ix[i]=i;std::partial_sort(ix,ix+top,ix+n,[&](int a,int b){return sc[a]>sc[b];});for(int j=0;j<n;j++){use[ix[j]]=j<top;sc[ix[j]]=j<top?0:sc[ix[j]]-2;}}
 if(p.keep>0)WB=2400; pass(p.depth);
 if(p.rc!=0||p.rbeh!=0){double best=-9;for(int i=0;i<n;i++)if(use[i])best=std::max(best,sc[i]);double a=p.rc+(best<-.15?p.rbeh:0);int qn=std::max(1,S/4);std::vector<double>c2(S);
  if(a!=0)for(int i=0;i<n;i++)if(use[i]){for(int k=0;k<S;k++)c2[k]=U[(size_t)k*n+i];std::sort(c2.begin(),c2.end());double w=0,b=0;for(int k=0;k<qn;k++){w+=c2[k]/qn;b+=c2[S-1-k]/qn;}sc[i]+=a>0?a*(w-sc[i]):-a*(b-sc[i]);}}
 if(p.wall!=0&&pp){int ix[256];for(int i=0;i<n;i++)ix[i]=i;int top=std::min(n,6);std::partial_sort(ix,ix+top,ix+n,[&](int a,int b){return sc[a]>sc[b];});double c[6],z[6],d[6]={0};
  for(int j=0;j<top;j++){c[j]=std::max(-.995,std::min(.995,sc[ix[j]]));z[j]=std::atanh(c[j]);}
  auto add=[&](const Board&o,double w){for(int j=0;j<top;j++){Board h=o;apply(h,mv[ix[j]]);int l=bestLoss(h.b,s);if(l)d[j]+=w*(c[j]-std::tanh(z[j]-l/600.));}};
  for(int k=0;k<200;k++){Board o;sampleBoard(m,g,s,pp,r,o);add(o,1/200.);}for(int k=0;k<S;k++)add(bs[k],-1./S);
  double low=9;for(int j=0;j<top;j++){double&v=sc[ix[j]];v-=p.wall*d[j];low=std::min(low,v);}for(int j=top;j<n;j++)sc[ix[j]]=std::min(sc[ix[j]],low-.01);}
 if(p.wq!=0&&pp){int ix[256];for(int i=0;i<n;i++)ix[i]=i;int top=std::min(n,6);std::partial_sort(ix,ix+top,ix+n,[&](int a,int b){return sc[a]>sc[b];});float x[8*KQ];int qs[8];queenFacts(g,m,s,pp,r,200,mv,ix,top,x,qs);
  if(qs[0]>=0){double low=9;for(int j=0;j<top;j++){double&v=sc[ix[j]];if(x[j*KQ+18]==0){double q0=0;for(int k=0;k<S;k++){Board h=bs[k];apply(h,mv[ix[j]]);q0+=canLose(h.b,qs[j],s)/(double)S;}double c=std::max(-.995,std::min(.995,v)),z=std::atanh(c),dl=c-std::tanh(z-800/600.);v-=p.wq*(queenOdds(x+j*KQ)-q0)*dl;}low=std::min(low,v);}for(int j=top;j<n;j++)sc[ix[j]]=std::min(sc[ix[j]],low-.01);}}
 if(p.whide!=0){int ix[256];for(int i=0;i<n;i++)ix[i]=i;int top=std::min(n,6);std::partial_sort(ix,ix+top,ix+n,[&](int a,int b){return sc[a]>sc[b];});double cut[6]={0};
  bool fair=p.hideFair==1||p.hideFair==3,seen=p.hideFair>=2;int R=fair?3:1;for(int k=0;k<R;k++){Board o=g;Mem em=G.m[s>0];if(fair){sampleBoard(m,g,s,pp,r,o);int rem[7];memcpy(rem,em.rem,sizeof rem);initMem(em);memcpy(em.rem,rem,sizeof rem);updMem(em,o,-s);}for(int j=0;j<top;j++)cut[j]+=p.whide*kingOdds(o,em,mv[ix[j]],s,p.net,seen)/R;}for(int j=0;j<top;j++)sc[ix[j]]-=cut[j];for(int j=top;j<n;j++)sc[ix[j]]-=p.whide;}
 if(p.wdan!=0){int ix[256];for(int i=0;i<n;i++)ix[i]=i;int top=std::min(n,6);std::partial_sort(ix,ix+top,ix+n,[&](int a,int b){return sc[a]>sc[b];});double low=9,ds[6];if(p.dnet<0)dangerShare(g,m,s,pp,r,(int)-p.dnet,mv,ix,top,ds);for(int j=0;j<top;j++){double&v=sc[ix[j]];double d=std::min(1.0,(double)p.wdan*(p.dnet<0?ds[j]:danger(g,m,mv[ix[j]],s,(int)p.dnet)));v=(1-d)*v-d;low=std::min(low,v);}for(int j=top;j<n;j++)sc[ix[j]]=std::min(sc[ix[j]],low-.01);}
 if(p.habit!=0)for(int i=0;i<n;i++){int f=mv[i].f,t=mv[i].t;if(abs(g.b[f])!=K&&((t>>3)-(f>>3))*s>0)sc[i]+=p.habit*((t&7)-3.5)/3.5;}
 double tmp=g.ply<10?p.openTemp:p.temp; int bi=0;double bv=-1e9;for(int i=0;i<n;i++){double u=r.u();double v=sc[i]-tmp*std::log(-std::log(u<1e-12?1e-12:u)+1e-300);if(v>bv){bv=v;bi=i;}} if(outScores)memcpy(outScores,sc,sizeof(double)*n);
 return mv[bi];}
// ---------- evidence from the enemy's moves ----------
// Before enemy move mv is played on G: for each likely hidden king square, how probable is what observer O is about to see, if the enemy
// chooses by our own one-move search and knows only what its (guessed) pieces see? Uses O's sight and memory, never the hidden truth.
// ll[t][q]: log of (odds that the piece now stands on q if the enemy moves sensibly) over (the same if it plays any legal move), given what O sees.
static int EVO=0; API void ev_oracle(int on){EVO=on;} // diagnosis only: everything but the king taken from the true board
static int evidence(const Game&G,Move mv,int net,int boards,int nt,const float*TT,Rng&r,float*ll,int pt=K){
 const Board&g=G.g;int e=g.stm,O=-e;const Mem&m=G.m[O<0];memset(ll,0,sizeof(float)*64*nt);for(int q=0;q<64;q++)if(g.b[q]==pt*e&&(m.vis>>q&1))return 0;if(m.rem[pt]!=1)return 0;
 float x[NF*64],pr[7*64];features(m,g,O,x);forward(nets[net],x,pr);auto idx=[&](int q){return pt*64+(O>0?q:q^56);};
 int cand[64],n=0;for(int q=0;q<64;q++)if(!(m.vis>>q&1)&&pr[idx(q)]>=.01f)cand[n++]=q;std::sort(cand,cand+n,[&](int a,int b){return pr[idx(a)]>pr[idx(b)];});n=std::min(n,8);if(n<2)return 0;
 Board after=g;apply(after,mv);u64 va=vision(after,O);auto vis=[&](int q){return EVO==2||(m.vis>>q&1);}; // EVO 2: positive control, the move itself is fully seen
 int cs=mv.fl==1?mv.t-8*e:mv.t;bool cap=g.b[cs]*O>0;int f0=vis(mv.f)?mv.f:-1,t0=(cap||vis(mv.t))?mv.t:-1,typ=(f0>=0||(t0>=0&&(va>>mv.t&1)))?abs(g.b[mv.f]):0;
 std::vector<double> num(64*nt,0),den(64,0);static const Player EV{CHEAT,0,1,1,1,4,4,6,0,0,0};Ctx c{&EV,e};float pk[7*64];
 for(int j=0;j<boards;j++){u64 sd=r.next()|1;for(int k=0;k<n;k++){memcpy(pk,pr,sizeof pk);for(int q=0;q<64;q++)pk[pt*64+q]=0;pk[idx(cand[k])]=1e4f;Rng rr{sd};Board b;if(EVO){b=g;int w=-1;for(int q=0;q<64;q++)if(b.b[q]==pt*e)w=q;if(w<0)continue;std::swap(b.b[w],b.b[cand[k]]);}else sampleBoard(m,g,O,pk,rr,b);if(b.b[cand[k]]!=pt*e)continue;
   int h0=e>0?0:56;if(b.b[h0+4]==K*e)b.castle|=((b.b[h0+7]==R*e)|(b.b[h0]==R*e)<<1)<<(e>0?0:2);
   u64 ve=vision(b,e);for(int q=0;q<64;q++)if(b.b[q]*O>0&&!(ve>>q&1))b.b[q]=0;
   Move l[256];int z=gen(b,l);if(!z)continue;double sc[256],mx=-9;for(int i=0;i<z;i++){if(abs(b.b[l[i].t])==K)sc[i]=1;else{Board h=b;apply(h,l[i]);sc[i]=std::tanh(-search(h,-2400,2400,0,4,c)/600.0);}mx=std::max(mx,sc[i]);}
   bool hit[256];for(int i=0;i<z;i++){int cq=l[i].fl==1?l[i].t-8*e:l[i].t;bool cp=b.b[cq]*O>0;hit[i]=(vis(l[i].f)?l[i].f:-1)==f0&&((cp||vis(l[i].t))?l[i].t:-1)==t0&&cp==cap&&(!typ||abs(b.b[l[i].f])==typ);}
   double w=pr[idx(cand[k])];for(int t=0;t<nt;t++)num[t*64+cand[k]]+=1e-3*w;den[cand[k]]+=1e-3*w;
   for(int i=0;i<z;i++)if(hit[i]){int d=l[i].f==cand[k]?l[i].t:cand[k];den[d]+=w/z;for(int t=0;t<nt;t++){num[t*64+d]+=.05*w/z;}}
   for(int t=0;t<nt;t++){double sm=0;for(int i=0;i<z;i++)sm+=std::exp((sc[i]-mx)/TT[t]);for(int i=0;i<z;i++)if(hit[i])num[t*64+(l[i].f==cand[k]?l[i].t:cand[k])]+=.95*w*std::exp((sc[i]-mx)/TT[t])/sm;}}}
 double sd=0;for(double v:den)sd+=v;if(sd<=0)return 0;
 for(int t=0;t<nt;t++){double sn=0;for(int q=0;q<64;q++)sn+=num[t*64+q];for(int q=0;q<64;q++)if(den[q]>0&&num[t*64+q]>0)ll[t*64+q]=(float)std::log(num[t*64+q]/sn/(den[q]/sd));}
 return n;}
// ---------- C API ----------
API int nf(){return NF;}
API void set_net(int id,int ch,int layers,const float*w,int n){nets[id].ch=ch;nets[id].layers=layers;nets[id].w.assign(w,w+n);}
API void net_forward(int id,const float*x,float*pr){forward(nets[id],x,pr);}
static Game G1; static Move L1[256];
API void g_new(){startGame(G1);} API int g_moves(int*o){int n=gen(G1.g,L1);for(int i=0;i<n;i++)o[i]=L1[i].f|L1[i].t<<6|L1[i].pr<<12;return n;}
API int g_evidence(int i,int net,int boards,int nt,const float*TT,int seed,float*ll,int pt){gen(G1.g,L1);Rng r{(u64)seed*0x9E3779B97F4A7C15ULL+88172645463325252ULL};for(int k=0;k<5;k++)r.next();return evidence(G1,L1[i],net,boards,nt,TT,r,ll,pt);}
API void g_play(int i){gen(G1.g,L1);play(G1,L1[i]);} API int g_over(){return G1.over;} API int g_res(){return G1.res;} API int g_stm(){return G1.g.stm;} API int g_lastcap(){return G1.lastCap;}
API void g_board(int*o){for(int i=0;i<64;i++)o[i]=G1.g.b[i];}
API void g_view(int s,int*vis,int*must){for(int i=0;i<64;i++){vis[i]=G1.m[s<0].vis>>i&1;must[i]=G1.m[s<0].must>>i&1;}}
API void g_belief(int net,int s,float*pr){float x[NF*64];features(G1.m[s<0],G1.g,s,x);forward(nets[net],x,pr);}
API void g_features(int s,float*x){features(G1.m[s<0],G1.g,s,x);}
API int g_think(int kind,int net,int samples,int depth,const float*w,int seed){Player p{kind,net,samples,depth,w[0],w[1],w[2],w[3],w[4],w[5],w[6],w[7],w[8],w[9],w[16],w[17],w[10],w[11],w[12],w[13],w[14],w[15],w[18],w[19],w[20],w[21],0,w[22],w[23]};Rng r{(u64)seed*0x9E3779B97F4A7C15ULL+88172645463325252ULL};for(int i=0;i<5;i++)r.next();Move m=choose(G1,p,r);int n=gen(G1.g,L1);for(int i=0;i<n;i++)if(!memcmp(&L1[i],&m,sizeof m))return i;return 0;}
#ifndef __wasm__
// Asymmetries in the spirit of Smet, Calbert, Scholz et al. (2003) and Scholz et al. (2005), DSTO: side A starts without a piece
// (HP 1 pawn .. 5 queen), sees each hidden square with chance HS, or moves twice in a row with chance HT.
static int HP=0,HPB=0; static std::atomic<long> GT(0),GR(0),GG(0),GS(0); API void set_sniper(int on){SNIPE=on;} API void set_handicap_b(int p){HPB=p;}
// since the last call: turns, rooks, guarded rooks, pieces that are the only guard of a rook, rooks taken from a distance
static std::atomic<long> GN(0); API void guard_stats(double*o){o[0]=GT;o[1]=GR;o[2]=GG;o[3]=GS;o[4]=GN;GT=GR=GG=GS=GN=0;}
static float HT=0,HS=0; API void set_handicap(int p,float tempo,float sight){HP=p;HT=tempo;HS=sight;}
// skip-a-turn test on the true board: does the side to move do better by passing, and has it a quiet move that costs nothing?
static void passTest(const Board&g,bool&zug,bool&quiet){static const Player N0{CHEAT,0,1,1,1,4,4,6,0,0,0};Ctx c{&N0,g.stm};Board z=g;z.stm=-g.stm;z.ep=-1;int pv=-search(z,-2*WIN,2*WIN,1,4,c),best=-3*WIN;quiet=false;Move mv[256];int n=gen(g,mv);
 for(int i=0;i<n;i++){Board h=g;apply(h,mv[i]);int v=-search(h,-2*WIN,2*WIN,1,4,c);best=std::max(best,v);if(!g.b[mv[i].t]&&mv[i].fl!=1&&!mv[i].pr&&v>=pv-50)quiet=true;}zug=pv-best>=50;}
API double king_odds(){double v=KN?KO/1e6/KN:0;KO=0;KN=0;return v;}
static int*CR=nullptr; API void set_class_rows(int*p){CR=p;} // 200 guessed boards per row: boards per class, king attacked after the move per class, true class
static int DR=0;static std::atomic<int> DG(0); API void set_danger_rows(int on){DR=on;} // match() then writes danger-network rows: Y bit 0 = square attacked by the enemy after our move (true board); bits 1-7 of the first seven squares = king square, how many of 32 guessed boards have the king attacked, ply/2, game (two parts), rank of the move, White
static long*TS=nullptr; API void set_trophy(int on,long*stats){TROPHY=on;TS=stats;} // stats: 16 numbers a game, for set_diag(3)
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
 auto mk=[](const float*a){return Player{(int)a[0],(int)a[1],(int)a[2],(int)a[3],a[4],a[5],a[6],a[7],a[8],a[9],a[10],a[11],a[12],a[13],a[14],a[15],a[16],a[17],a[18],a[19],a[20],a[21],a[22],a[23],a[24],a[25],a[26],a[27],a[28],a[29],a[30],a[31],a[32]};};Player A=mk(pa),Bp=mk(pb);
 std::atomic<int> nx(0);std::atomic<long> rows(0);std::vector<std::thread> th;
 for(int t=0;t<threads;t++)th.emplace_back([&]{for(;;){int i=nx++;if(i>=games)break;Rng r{(u64)(seed+i/2)*0x9E3779B97F4A7C15ULL+88172645463325252ULL};for(int k=0;k<8;k++)r.next();
  Game G;startGame(G);int as=i%2?-1:1;G.er.s=r.next()|1;G.sight[as<0]=HS;
  if(HP){static const int col[6]={0,0,1,2,0,3};int c=HP==P?r.n(8):col[HP],q=(as>0?(HP==P?8:0):(HP==P?48:56))+c;G.g.b[q]=0;G.m[as>0].rem[HP]--;}
  if(HPB){static const int col[6]={0,0,1,2,0,3};int c=HPB==P?r.n(8):col[HPB],q=(as<0?(HPB==P?8:0):(HPB==P?48:56))+c;G.g.b[q]=0;G.m[as<0].rem[HPB]--;}
  if(HP||HPB||HS>0){updMem(G.m[0],G.g,1,G.extra(0));updMem(G.m[1],G.g,-1,G.extra(1));}
  double sA=0,sB=0;int nS=0,m20=0; std::vector<int> ev[2];int stp[2]={0,0},onto=0,zq=0,nq=0,za=0,ta=0; int cst[2]={-1,-1},lv[2]={-1,-1}; int low=0,run=0,best=0,mat=0,nsq=0,turns=0,ssum=0,lastSq=-99,lastEx=-99,full=0,seq=0,nex=0;
  while(!G.over){int s=G.g.stm;bool a=s==as;
   if(X&&!DR&&(recWho&(a?1:2))&&r.u()<recp){long k=rows++;if(k<cap){float x[NF*64];features(G.m[s<0],G.g,s,x);uint8_t*xx=X+k*NF*64;for(int j=0;j<NF*64;j++)xx[j]=(uint8_t)(x[j]*255+.5f);for(int q=0;q<64;q++){int z=s>0?q:q^56;int v=-G.g.b[q]*s;Y[k*64+z]=v>0?v:0;}}}
   Move m; if(G.g.ply<randPlies){Move l[256];int n=gen(G.g,l);m=l[r.n(n)];for(int z=0;z<n;z++)if(abs(G.g.b[l[z].t])==K)m=l[z];}else m=choose(G,a?A:Bp,r); 
   if(DR&&X&&G.g.ply>=6&&(recWho&(a?1:2))&&r.u()<recp){long k=rows++;if(k<cap){double sc[256];Player p=a?A:Bp;p.wdan=0;choose(G,p,r,sc);Move l[256];int n=gen(G.g,l),ix[256],top=std::min(n,6),rk=r.n(top);for(int i=0;i<n;i++)ix[i]=i;std::partial_sort(ix,ix+top,ix+n,[&](int x,int y){return sc[x]>sc[y];});Move c_=l[ix[rk]];Move c=c_;
     const Mem&me=G.m[s<0];float x[NF*64],pr[7*64];Board h;int kq=dangerInput(G.g,me,c,s,x,h);uint8_t*xx=X+k*NF*64,*y=Y+k*64;for(int j=0;j<NF*64;j++)xx[j]=(uint8_t)(x[j]*255+.5f);for(int q=0;q<64;q++)y[s>0?q:q^56]=guards(h.b,q,-s)>0;features(me,G.g,s,x);forward(nets[p.net],x,pr);int at=0;for(int j=0;j<32;j++){Board o;sampleBoard(me,G.g,s,pr,r,o);apply(o,c);at+=guards(o.b,kq,-s)>0;}if(CR){int*c=CR+k*12;memset(c,0,48);int k0=-1;for(int q=0;q<64;q++)if(G.g.b[q]==K*s)k0=q;for(int j=0;j<200;j++){Board o;sampleBoard(me,G.g,s,pr,r,o);int u=attackClass(o,me,s,k0);apply(o,c_);c[u]++;c[5+u]+=guards(o.b,kq,-s)>0;}c[10]=attackClass(G.g,me,s,k0);}
     int z[7]={s>0?kq:kq^56,at,std::min(127,G.g.ply/2),i&127,i>>7&127,rk,s>0};for(int j=0;j<7;j++)y[j]|=z[j]<<1;}}
   {int k=a?0:1;if(m.fl==2)cst[k]=G.g.ply;if(abs(G.g.b[m.f])==K&&lv[k]<0&&((m.t&7)<=2||(m.t&7)>=6))lv[k]=G.g.ply;}
   if(DIAG==1&&!a&&G.g.ply>=10){int e0,e1,en;exits(G.g,s,e0,e1,en);if(en&&!e0){int k=e1>0;ev[k].push_back(G.g.ply);if(abs(G.g.b[m.f])==K&&m.fl!=2){stp[k]++;onto+=k;}}
    Att x,y;attacks(G.g.b,s,x);attacks(G.g.b,-s,y);int un=0;for(int q=0;q<64;q++)un+=G.g.b[q]*s>0;bool z,qt;passTest(G.g,z,qt);ta++;za+=z;if(safeMoves(G.g,x,y)<=SQ&&un>=6){zq+=z;nq+=!qt;}}
   if(DIAG==2&&G.g.ply>=8){GT++;for(int q=0;q<64;q++)if(G.g.b[q]==R*s){int w,z=guards(G.g.b,q,s,&w);GR++;GG+=z>0;GS+=z==1;}if(abs(G.g.b[m.f])==P&&abs((m.t>>3)-(m.f>>3))>1&&(m.t&7)!=(m.f&7))GN++;}
   if(DIAG==3&&G.g.ply>=8&&TS){long*z=TS+i*16;const Board&g=G.g;Board h=g;apply(h,m);for(int q=0;q<64;q++){int p=h.b[q]*s,k=p==R?0:p==B?1:p==N?2:-1;if(k>=0){z[k*2]++;z[k*2+1]+=guards(h.b,q,s)>0;}}
    int typ=-1;bool can[3]={0,0,0};Move l[256];int n=gen(g,l);for(int j=0;j<n;j++){int v=abs(g.b[l[j].t]),u=abs(g.b[l[j].f]);if(l[j].fl==6||!v||!guards(g.b,l[j].t,-s))continue;int k=v==R&&u==R?0:v==B&&(u==B||u==N)?1:v==N&&u==N?2:-1;if(k<0)continue;can[k]=true;if(!memcmp(&l[j],&m,sizeof m))typ=k;}
    for(int k=0;k<3;k++){z[6+k*2]+=can[k];z[7+k*2]+=typ==k;}z[12]+=m.fl==6;}
   if(DIAG==1&&a&&G.g.ply>=10){KO+=(long)(1e6*kingOdds(G.g,G.m[s>0],m,s,A.net));KN++;}
   if(a)play(G,m); else {Att me,op;attacks(G.g.b,s,me);attacks(G.g.b,-s,op);int sf=std::min(60,safeMoves(G.g,me,op));turns++;ssum+=sf;int un=0;for(int q=0;q<64;q++)un+=G.g.b[q]*s>0;if(sf<=SQ&&un>=6){nsq++;lastSq=G.g.ply;}int e0=ringHits(G.g.b,s,op);play(G,m);
    if(!G.over){attacks(G.g.b,-s,op);int e1=ringHits(G.g.b,s,op);if(e1>e0&&e1>=3){nex++;if(G.g.ply-lastSq<=11){seq=1;lastEx=G.g.ply;}}}}
   if(G.over&&G.res==as&&G.g.ply-lastEx<=20)full=1;
   mat=0;for(int q=0;q<64;q++){int p=abs(G.g.b[q]);if(p&&p<K)mat+=(G.g.b[q]*as>0?1:-1)*VAL[p];}low=std::min(low,mat);if(!G.over&&G.g.ply>=16&&G.g.ply<24){Board h=G.g;Att x,y;attacks(h.b,as,x);attacks(h.b,-as,y);h.stm=as;h.ep=-1;sA+=std::min(60,safeMoves(h,x,y));h.stm=-as;sB+=std::min(60,safeMoves(h,y,x));nS++;m20=mat;}
   if(!G.over&&s==as&&HT>0&&r.u()<HT)pass(G);
   run=mat<=-300?run+1:0;best=std::max(best,run);}
  int*o=out+i*30;o[0]=G.res*as;o[1]=G.g.ply;o[2]=low;o[3]=best;o[4]=mat;o[5]=nsq;o[6]=seq;o[7]=full;o[8]=turns?ssum*10/turns:0;o[9]=nex;o[10]=nS?(int)(sA*10/nS):-1;o[11]=nS?(int)(sB*10/nS):-1;o[12]=m20;o[13]=as;o[14]=cst[0];o[15]=cst[1];o[16]=lv[0];o[17]=lv[1];for(int k=0;k<2;k++){int w=0;if(G.res==as)for(int e:ev[k])w+=G.g.ply-e<=20;o[18+k]=ev[k].size();o[20+k]=stp[k];o[22+k]=w;}o[24]=zq;o[25]=nq;o[26]=za;o[27]=ta;o[28]=onto;o[29]=0;}});
 for(auto&t:th)t.join();return std::min(cap,rows.load());}
#endif
#ifndef __wasm__
// check of the measures on any position: out = safe moves, legal moves, better off skipping, has a harmless quiet move, value of skipping minus best move
API void measure(const int*b,int stm,int ep,int depth,int*out){Board g;memset(&g,0,sizeof g);for(int i=0;i<64;i++)g.b[i]=b[i];g.stm=stm;g.ep=ep;Att x,y;attacks(g.b,stm,x);attacks(g.b,-stm,y);out[0]=safeMoves(g,x,y);Move mv[256];int n=gen(g,mv);out[1]=n;
 static const Player N0{CHEAT,0,1,1,1,4,4,6,0,0,0};Ctx c{&N0,stm};Board z=g;z.stm=-stm;z.ep=-1;int pv=-search(z,-2*WIN,2*WIN,depth,4,c),best=-3*WIN,q=0;for(int i=0;i<n;i++){Board h=g;apply(h,mv[i]);int v=-search(h,-2*WIN,2*WIN,depth,4,c);best=std::max(best,v);if(!g.b[mv[i].t]&&mv[i].fl!=1&&!mv[i].pr&&v>=pv-50)q=1;}
 out[2]=pv-best>=50;out[3]=q;out[4]=pv-best;}
#endif

#ifndef __wasm__
// ---------- secret queen variant (everything else visible) ----------
static const Player SQP{CHEAT,0,1,2,1,4,4,6,0,0,0};
// value of every move for the side to move on board b, looking depth moves ahead, in winning-chance units
static int sqScores(const Board&b,int depth,Move*mv,double*sc,double price){int n=gen(b,mv);Ctx c{&SQP,b.stm};for(int i=0;i<n;i++){if(abs(b.b[mv[i].t])==K){sc[i]=1;continue;}Board h=b;apply(h,mv[i]);sc[i]=std::tanh(-search(h,-2400,2400,depth-1,4,c)/600.0)-(mv[i].fl==5?price:0);}return n;}
static const int SQF=8; // per pawn: file, squares advanced, guards, attackers, squares a queen would reach, plies since it last moved (max 30), treatment at two temperatures x100
struct SQ1{int sq[8];bool known;double L[8][2];int lastMove[8];};
static int sqReach(const Board&g,int f){int s=g.b[f]>0?1:-1,n=0;for(int d=0;d<8;d++)for(int i=0;i<T.nr[f][d];i++){int q=g.b[T.ray[f][d][i]]*s;if(q>0)break;n++;if(q<0)break;}return n;}
// price: what a side must gain before it reveals its secret queen
// modes for A and B: 0 every pawn equally likely, 1 uses treatment (temperature 1 of 2), 2 told the answer, 3 thinks there is no secret queen
// out per game (8): result for A, plies, how A's then B's secret ended (0 still hidden, 1 used, 2 captured while hidden, 3 promoted), and at which ply
// rows (per observer turn with the secret still hidden): game, ply, true pawn, then 8 pawns x (alive + SQF)
// what the watcher assumes about the owner: its price (below 0 = the true one) and its search depth (0 = the true one)
static double SQW=-1;static int SQD=0;API void sq_watch(double price,int depth){SQW=price;SQD=depth;}
API long sq_match(int ma,int mb,int games,long seed,int threads,int depth,int temp,double pa,double pb,int*out,int*rows,long cap){std::atomic<int> nx(0);std::atomic<long> nr(0);std::vector<std::thread> th;static const double TT[2]={.03,.12};
 for(int t=0;t<threads;t++)th.emplace_back([&]{for(;;){int gi=nx++;if(gi>=games)break;Rng r{(u64)(seed+gi/2)*0x9E3779B97F4A7C15ULL+88172645463325252ULL};for(int k=0;k<8;k++)r.next();
  Game G;startGame(G);int as=gi%2?-1:1;SQ1 S[2];int how[2]={0,0},when[2]={0,0};for(int k=0;k<2;k++){for(int f=0;f<8;f++){S[k].sq[f]=(k?48:8)+f;S[k].L[f][0]=S[k].L[f][1]=0;S[k].lastMove[f]=0;}S[k].known=false;G.g.sec[k]=S[k].sq[r.n(8)]+1;}
  while(!G.over){Board&g=G.g;int s=g.stm,me=s<0,op=s>0;SQ1&E=S[op];int mode=s==as?ma:mb;double price=s==as?pa:pb;double w[8]={0},tot=0;
   if(!E.known){double mx=-1e18;for(int f=0;f<8;f++)if(E.sq[f]>=0)mx=std::max(mx,E.L[f][temp]);for(int f=0;f<8;f++)if(E.sq[f]>=0){w[f]=mode==1?std::exp(E.L[f][temp]-mx):mode==2?(g.sec[op]==E.sq[f]+1):1;tot+=w[f];}
    if(rows&&g.ply>=6&&g.ply%4<2){long k=nr++;if(k<cap){int*o=rows+k*(3+8*(SQF+1));o[0]=gi;o[1]=g.ply;for(int f=0;f<8;f++){int*x=o+3+f*(SQF+1),q=E.sq[f];memset(x,0,sizeof(int)*(SQF+1));if(q<0)continue;if(g.sec[op]==q+1)o[2]=f;x[0]=1;x[1]=f;x[2]=op?6-(q>>3):(q>>3)-1;x[3]=guards(g.b,q,-s);x[4]=guards(g.b,q,s);x[5]=sqReach(g,q);x[6]=std::min(30,g.ply-E.lastMove[f]);x[7]=(int)(100*E.L[f][0]);x[8]=(int)(100*E.L[f][1]);}}}}
   Move mv[256];int n=gen(g,mv);double sc[256]={0};Move m;bool win=false;
   if(g.ply<2){m=mv[r.n(n)];while(m.fl==5)m=mv[r.n(n)];}
   else{if(E.known||mode==3||tot<=0){Board b=g;b.sec[op]=0;Move z[256];sqScores(b,depth,z,sc,price);}
    else for(int f=0;f<8;f++)if(w[f]/tot>.01){Board b=g;b.sec[op]=E.sq[f]+1;Move z[256];double v[256];sqScores(b,depth,z,v,price);for(int i=0;i<n;i++)sc[i]+=v[i]*w[f]/tot;}
    double bv=-1e9,tmp=g.ply<10?.03:.004;for(int i=0;i<n;i++){double u=r.u(),v=sc[i]-tmp*std::log(-std::log(u<1e-12?1e-12:u)+1e-300);if(abs(g.b[mv[i].t])==K){m=mv[i];win=true;break;}if(!win&&v>bv){bv=v;m=mv[i];}}}
   // the enemy watches: how sensible was this move if pawn f were the queen? It does not use its own secret, which the mover cannot know.
   SQ1&Me=S[me];if(!Me.known&&m.fl!=5&&g.ply>=2&&(rows||(s==as?mb:ma)==1))for(int f=0;f<8;f++)if(Me.sq[f]>=0){Board b=g;b.sec[me]=Me.sq[f]+1;b.sec[op]=0;Move z[256];double v[256];int c=sqScores(b,SQD?SQD:depth,z,v,SQW>=0?SQW:price),j=-1;for(int i=0;i<c;i++)if(!memcmp(&z[i],&m,sizeof m))j=i;
     for(int e=0;e<2;e++){double mx=-9,sm=0;for(int i=0;i<c;i++)mx=std::max(mx,v[i]);for(int i=0;i<c;i++)sm+=std::exp((v[i]-mx)/TT[e]);Me.L[f][e]+=(v[j]-mx)/TT[e]-std::log(sm);}}
   int cs=m.fl==1?m.t-8*s:m.t;if(g.b[cs]*s<0&&g.sec[op]==cs+1){E.known=true;how[op]=2;when[op]=g.ply;}
   for(int f=0;f<8;f++){if(E.sq[f]==cs&&g.b[cs]*s<0)E.sq[f]=-1;if(Me.sq[f]==m.f){Me.lastMove[f]=g.ply;if(m.fl==5||m.pr){if(g.sec[me]==m.f+1){Me.known=true;how[me]=m.fl==5?1:3;when[me]=g.ply;}Me.sq[f]=-1;}else Me.sq[f]=m.t;}}
   play(G,m);}
  int*o=out+gi*8,a=as<0;o[0]=G.res*as;o[1]=G.g.ply;o[2]=how[a];o[3]=how[!a];o[4]=when[a];o[5]=when[!a];o[6]=as;o[7]=0;}});
 for(auto&t:th)t.join();return std::min(cap,nr.load());}
API void sq_set(int w,int b){G1.g.sec[0]=w;G1.g.sec[1]=b;} API void sq_get(int*o){o[0]=G1.g.sec[0];o[1]=G1.g.sec[1];}
#endif

#ifndef __wasm__
// training rows for the queen estimate: game, turn, rank among the engine's best moves, danger on the true board (study label), facts
API long qdump(const float*a,int games,long seed,int threads,float rate,float*Rw,long cap){Player p{(int)a[0],(int)a[1],(int)a[2],(int)a[3],a[4],a[5],a[6],a[7],a[8],a[9],a[10],a[11],a[12],a[13],a[14],a[15],a[16],a[17],a[18],a[19],a[20],a[21],a[22],a[23],a[24],a[25],a[26],a[27],a[28],a[29],a[30],a[31],a[32]};
 std::atomic<int> nx(0),turn(0);std::atomic<long> rows(0);std::vector<std::thread> th;
 for(int w=0;w<threads;w++)th.emplace_back([&]{for(;;){int i=nx++;if(i>=games)break;Rng r{(u64)(seed+i)*0x9E3779B97F4A7C15ULL+88172645463325252ULL};for(int k=0;k<8;k++)r.next();Rng r2{r.next()|1};Game G;startGame(G);
  while(!G.over){int s=G.g.stm;Move mv[256];int n=gen(G.g,mv);Move m;if(G.g.ply<2)m=mv[r.n(n)];else{double sc[256];bool win=false;for(int j=0;j<n;j++)win|=abs(G.g.b[mv[j].t])==K;m=choose(G,p,r,sc);
    if(!win&&r2.u()<rate){int ix[256];for(int j=0;j<n;j++)ix[j]=j;int top=std::min(n,6);std::partial_sort(ix,ix+top,ix+n,[&](int c,int d){return sc[c]>sc[d];});float x[NF*64],pr[7*64];const Mem&M=G.m[s<0];features(M,G.g,s,x);forward(nets[p.net],x,pr);float f[8*KQ];int qs[8];queenFacts(G.g,M,s,pr,r2,200,mv,ix,top,f,qs);
     if(qs[0]>=0){int id=turn++;long k=rows.fetch_add(top);if(k+top<=cap)for(int j=0;j<top;j++){float*o=Rw+(k+j)*(KQ+4);Board h=G.g;apply(h,mv[ix[j]]);o[0]=i;o[1]=id;o[2]=j;o[3]=canLose(h.b,qs[j],s);memcpy(o+4,f+j*KQ,sizeof(float)*KQ);}}}}
   play(G,m);}}});
 for(auto&t:th)t.join();return std::min(cap,rows.load());}
#endif

#ifndef __wasm__
// offline: value lost by the pick of each of np players, judged by player ref, on sampled turns of games played by player 0. Row: game, then np losses.
API long regret(const float*pa,int np,const float*ref,int stride,int games,long seed,int threads,float rate,float*Rw,long cap){auto mk=[](const float*a){return Player{(int)a[0],(int)a[1],(int)a[2],(int)a[3],a[4],a[5],a[6],a[7],a[8],a[9],a[10],a[11],a[12],a[13],a[14],a[15],a[16],a[17],a[18],a[19],a[20],a[21],a[22],a[23],a[24],a[25],a[26],a[27],a[28],a[29],a[30],a[31],a[32]};};
 std::atomic<int> nx(0);std::atomic<long> rows(0);std::vector<std::thread> th;Player R0=mk(ref);
 for(int w=0;w<threads;w++)th.emplace_back([&]{for(;;){int i=nx++;if(i>=games)break;Rng r{(u64)(seed+i)*0x9E3779B97F4A7C15ULL+88172645463325252ULL};for(int k=0;k<8;k++)r.next();Rng r2{r.next()|1};Game G;startGame(G);
  while(!G.over){Move mv[256];int n=gen(G.g,mv);Move m;if(G.g.ply<2)m=mv[r.n(n)];else{m=choose(G,mk(pa),r);bool win=false;for(int j=0;j<n;j++)win|=abs(G.g.b[mv[j].t])==K;
   if(!win&&r2.u()<rate){double rs[256],sc[256];choose(G,R0,r2,rs);double best=*std::max_element(rs,rs+n),lowk=9;for(int j=0;j<n;j++)if(rs[j]>-1.02)lowk=std::min(lowk,rs[j]);if(lowk>8)lowk=best;long k=rows++;if(k<cap){float*o=Rw+k*(np+1);o[0]=i;for(int a=0;a<np;a++){choose(G,mk(pa+a*stride),r2,sc);double pick=rs[std::max_element(sc,sc+n)-sc];o[1+a]=best-std::max(pick,lowk);}}}}
   play(G,m);}}});
 for(auto&t:th)t.join();return std::min(cap,rows.load());}
#endif
