"""Adds the hopefulness correction to fogr.cpp (separate setting, off by default). patch_corr.py IN OUT"""
import sys;s=open(sys.argv[1]).read()
def rep(a,b):
    global s;assert s.count(a)==1,(s.count(a),a[:60]);s=s.replace(a,b)
rep("static Move choose(const Game&G",r'''// facts known before each move, used to predict true value minus promised average. Only visible pieces are read.
static const int KC=24; static float CW[4][KC]; static const char*CN="";
static void moveFacts(const Game&G,const Think&t,int i,const float*sb,const int*lv,float*x){const Board&g=G.g;int s=g.stm;Move m=t.mv[i];int c=m.fl==1?(int)P:abs(g.b[m.t]),p=abs(g.b[m.f]);memset(x,0,sizeof(float)*KC);
 x[0]=c==P;x[1]=c==N||c==B;x[2]=c==R;x[3]=c==Q;float cp=c>0;x[4]=cp*(p==K?1.f:VAL[p]/900.f);x[5]=cp*(p==K);
 x[6]=t.A[i];x[7]=t.Wo[i]-t.A[i];x[8]=t.Bo[i]-t.A[i];x[9]=p==N;x[10]=p==B;x[11]=p==R;x[12]=p==Q;x[13]=p==K;
 x[14]=s*((m.t>>3)-(m.f>>3))/7.f;x[15]=(s>0?m.t>>3:7-(m.t>>3))/7.f;x[16]=sb[i]/5.f;x[17]=cp*(lv[1]==1);x[18]=cp*(lv[1]==2);x[19]=cp*(lv[2]==2);x[20]=std::max(abs((m.t>>3)-(m.f>>3)),abs((m.t&7)-(m.f&7)))/7.f;x[21]=x[7]*(lv[0]==0);x[22]=x[7]*(lv[0]==2);x[23]=x[7]*(lv[1]==1);}
API void set_corr(int k,const float*w){memcpy(CW[k],w,sizeof(float)*KC);}
static Move choose(const Game&G''')
rep("float rc=0,scale=600","int corr=-1; float rc=0,scale=600")
rep("for(int i=0;i<13;i++)p.rl[i]=a[26+i];return p;}","for(int i=0;i<13;i++)p.rl[i]=a[26+i];p.corr=(int)a[39]-1;return p;}")
rep(" if(p.habit!=0)for(int i=0;i<n;i++){int f=mv[i].f,to="," if(p.corr>=0&&t.pp){float b[256],x[KC];scoutBits(G,t.pp,mv,n,b);for(int i=0;i<n;i++){moveFacts(G,t,i,b,lv,x);for(int j=0;j<KC;j++)sc[i]+=CW[p.corr][j]*x[j];}}\n if(p.habit!=0)for(int i=0;i<n;i++){int f=mv[i].f,to=")
s+=r'''
#ifndef __wasm__
// every legal move of sampled turns: game, turn, promised average, true value, facts
API long dump(const float*pa,int games,long seed,int threads,float rate,float*R,long cap){Player p=mkP(pa);std::atomic<int> nx(0);std::atomic<long> rows(0);std::atomic<int> turn(0);std::vector<std::thread> th;
 for(int q=0;q<threads;q++)th.emplace_back([&]{std::vector<double>V;for(;;){int i=nx++;if(i>=games)break;Rng r{(u64)(seed+i)*0x9E3779B97F4A7C15ULL+88172645463325252ULL};for(int k=0;k<8;k++)r.next();Rng r2{r.next()|1};Game G;startGame(G);
  while(!G.over){Think t;int lv[5];Move m=choose(G,p,r,nullptr,&t,lv);if(t.bi>=0&&t.pp&&r2.u()<rate){int n=t.n,id=turn++;long k=rows.fetch_add(n);if(k+n<=cap){float adj[256]={0},sb[256];values(G,p,r2,t.pp,t.mv,n,1,CHEAT,adj,V);scoutBits(G,t.pp,t.mv,n,sb);
    for(int j=0;j<n;j++){float*o=R+(k+j)*(KC+4);o[0]=i;o[1]=id;o[2]=t.A[j];o[3]=V[j];moveFacts(G,t,j,sb,lv,o+4);}}}play(G,m);}}});
 for(auto&t:th)t.join();return std::min(cap,rows.load());}
#endif
'''
open(sys.argv[2],'w').write(s)
