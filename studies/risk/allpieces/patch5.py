"""Adds the all-pieces check. patch5.py IN OUT. wall: weight (0 = off, identical play)."""
import sys;s=open(sys.argv[1]).read()
def rep(a,b,n=1):
    global s;assert s.count(a)==n,(s.count(a),a[:60]);s=s.replace(a,b)
rep("rbeh=0,wq=0; };","rbeh=0,wq=0,wall=0; };")
rep("a[30],a[31]};};","a[30],a[31],a[32]};};")
rep("static void planTerms(const Game&G",r'''// most the enemy (side -s) could win by taking one of our knights, bishops, rooks or queen; no search
static int bestLoss(const i8*b,int s){Att th;attacks(b,-s,th);int best=0;for(int q=0;q<64;q++){int x=b[q]*s;if(x<N||x>Q||!th.n[q])continue;int v=VAL[x];if(v<=best)continue;if(guards(b,q,s))v-=th.lo[q];best=std::max(best,v);}return best;}
static void planTerms(const Game&G''')
rep(" if(p.wq!=0&&pp){",''' if(p.wall!=0&&pp){int ix[256];for(int i=0;i<n;i++)ix[i]=i;int top=std::min(n,6);std::partial_sort(ix,ix+top,ix+n,[&](int a,int b){return sc[a]>sc[b];});double c[6],z[6],d[6]={0};
  for(int j=0;j<top;j++){c[j]=std::max(-.995,std::min(.995,sc[ix[j]]));z[j]=std::atanh(c[j]);}
  auto add=[&](const Board&o,double w){for(int j=0;j<top;j++){Board h=o;apply(h,mv[ix[j]]);int l=bestLoss(h.b,s);if(l)d[j]+=w*(c[j]-std::tanh(z[j]-l/600.));}};
  for(int k=0;k<200;k++){Board o;sampleBoard(m,g,s,pp,r,o);add(o,1/200.);}for(int k=0;k<S;k++)add(bs[k],-1./S);
  double low=9;for(int j=0;j<top;j++){double&v=sc[ix[j]];v-=p.wall*d[j];low=std::min(low,v);}for(int j=top;j<n;j++)sc[ix[j]]=std::min(sc[ix[j]],low-.01);}
 if(p.wq!=0&&pp){''')
rep("a[29],a[30],a[31]};\n std::atomic<int> nx(0),turn(0)","a[29],a[30],a[31],a[32]};\n std::atomic<int> nx(0),turn(0)")
s+=r'''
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
'''
open(sys.argv[2],'w').write(s)
