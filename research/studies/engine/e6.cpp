// E6: small value networks for normal chess. Datagen (both sides see everything) and fast net-v-net matches.
#include "fog.cpp"
struct VN{const float*w;}; // 832x256 embedding, 256 bias, 256x32, 32, 32x1, 1
static float veval(const float*w,const Board&g){int s=g.stm;float h[256];const float*bi=w+832*256;for(int i=0;i<256;i++)h[i]=bi[i];
 for(int q=0;q<64;q++){int p=g.b[q]*s;if(!p)continue;int z=s>0?q:q^56,k=(p>0?p-1:5-p)*64+z;const float*e=w+k*256;for(int i=0;i<256;i++)h[i]+=e[i];}
 for(int i=0;i<256;i++)h[i]=h[i]>0?h[i]:0; const float*W=bi+256,*B=W+32*256,*O=B+32;float o=O[32];for(int j=0;j<32;j++){float v=B[j];for(int i=0;i<256;i++)v+=W[j*256+i]*h[i];if(v>0)o+=O[j]*v;}return o;}
static Move vpick(const float*w,const Board&g){Move mv[256];int n=gen(g,mv),bi=0;float bv=-1e30;for(int i=0;i<n;i++){if(abs(g.b[mv[i].t])==K)return mv[i];Board h=g;apply(h,mv[i]);Move r[256];int c=gen(h,r,true);float v=-veval(w,h);for(int k=0;k<c;k++)if(abs(h.b[r[k].t])==K){v=-1e20;break;}if(v>bv){bv=v;bi=i;}}return mv[bi];}
API void vmatch(const float*a,const float*b,int games,long seed,int randp,int*out){std::atomic<int> nx(0);std::vector<std::thread> th;for(int t=0;t<4;t++)th.emplace_back([&]{for(;;){int i=nx++;if(i>=games)break;Rng r{(u64)(seed+i/2)*0x9E3779B97F4A7C15ULL+12345};for(int k=0;k<8;k++)r.next();Game G;startGame(G);int as=i%2?-1:1;
  while(!G.over){Move m;if(G.g.ply<randp){Move l[256];int n=gen(G.g,l);m=l[r.n(n)];}else m=vpick(G.g.stm==as?a:b,G.g);play(G,m);}out[i]=G.res*as;}});for(auto&t:th)t.join();}
// rows: 64 bytes board from the mover's side, 8 bytes visible mask, result
API long vgen(const float*pa,int games,long seed,int8_t*X,uint8_t*V,int8_t*Z,long cap){Player A{(int)pa[0],(int)pa[1],(int)pa[2],(int)pa[3],pa[4],pa[5],pa[6],pa[7],pa[8],pa[9],pa[10]};std::atomic<int> nx(0);std::atomic<long> rows(0);std::vector<std::thread> th;
 for(int t=0;t<4;t++)th.emplace_back([&]{std::vector<Board> bs;std::vector<u64> vs;for(;;){int i=nx++;if(i>=games)break;Rng r{(u64)(seed+i)*0x9E3779B97F4A7C15ULL+777};for(int k=0;k<8;k++)r.next();Game G;startGame(G);bs.clear();vs.clear();
  while(!G.over){if(G.g.ply>=6&&r.u()<.5){bs.push_back(G.g);vs.push_back(G.m[G.g.stm<0].vis);}Move m;if(G.g.ply<6){Move l[256];int n=gen(G.g,l);m=l[r.n(n)];}else m=choose(G,A,r);play(G,m);}
  long k=rows.fetch_add(bs.size());for(size_t j=0;j<bs.size();j++,k++){if(k>=cap)break;int s=bs[j].stm;for(int q=0;q<64;q++){int z=s>0?q:q^56;X[k*64+z]=bs[j].b[q]*s;V[k*64+z]=vs[j]>>q&1;}Z[k]=G.res*s;}}});for(auto&t:th)t.join();return std::min(cap,rows.load());}
