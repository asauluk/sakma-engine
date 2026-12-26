"""Make a private copy of the fog engine with castling switches. usage: patch_engine.py OUTDIR  (never edits engine/)"""
import sys; o=sys.argv[1]; S='../../../engine/'; c=open(S+'fog.cpp').read()
def r(a,b):
    global c; assert c.count(a)==1,(c.count(a),a[:60]); c=c.replace(a,b)
r('wsq,wexp; };','wsq,wexp, cb=0,cl=0,ln=0,cm=0,ks=0; };')
r('static void sampleBoard(const Mem&m,const Board&g,int s,const float*pr,Rng&r,Board&o){','static void sampleBoard(const Mem&m,const Board&g,int s,const float*pr,Rng&r,Board&o,int ks=0){ int kq=-1; if(ks)for(int q=0;q<64;q++)if(g.b[q]==-K*s)kq=q;')
r('if(t==P&&(rk==0||rk==7))return 0;','if(t==P&&(rk==0||rk==7))return 0; if(ks==2&&(t==K)!=(q==kq))return 0; if(ks==1&&t==K&&((q&7)>3)!=((kq&7)>3))return 0;')
r('sampleBoard(m,g,s,pp,r,o);','sampleBoard(m,g,s,pp,r,o,(int)p.ks);')
r(' float pr[7*64]; const float*pp=nullptr;',''' int mv_no=g.ply/2+1; double adj[256]={0}; bool ban[256]={0};
 if(p.cm>0&&mv_no>=p.cm)for(int i=0;i<n;i++)if(mv[i].fl==2)return mv[i];
 int mine=s>0?3:12; for(int i=0;i<n;i++){ if(mv[i].fl==2){adj[i]+=p.cb; if(p.cm>0&&mv_no<p.cm)ban[i]=true;}
  if(p.cl==0&&p.ln==0)continue; Board h=g;apply(h,mv[i]); if(mv[i].fl!=2&&(g.castle&mine)&&!(h.castle&mine))adj[i]-=p.cl;
  if(p.ln!=0&&m.rem[Q]>0){int k=-1;for(int q=0;q<64;q++)if(h.b[q]==K*s)k=q; static const int up[3]={0,4,5},dn[3]={1,6,7}; for(int j=0;j<3;j++){int d=s>0?up[j]:dn[j],L=0;bool blk=false;for(int z=0;z<T.nr[k][d];z++){int t=T.ray[k][d][z],x=h.b[t]*s;if(x>0||(x<0&&(m.vis>>t&1))){blk=true;break;}L++;} if(!blk&&L>=2)adj[i]-=p.ln;}}}
 float pr[7*64]; const float*pp=nullptr;''')
r('sc[i]+=std::tanh(v/600.0)/S;','if(abs(v)<WIN/2)v+=(int)adj[i]; sc[i]+=ban[i]?-1.5/S:std::tanh(v/600.0)/S;')
r('a[11],a[12]};};Player A=','a[11],a[12],a[13],a[14],a[15],a[16],a[17]};};Player A=')
r('Move m; if(G.g.ply<randPlies)','Move m; int mn0=G.g.ply/2+1; if(G.g.ply<randPlies)')
r('if(a)play(G,m); else {','if(m.fl==2)cs[a?0:1]=mn0*10+((m.t&7)==6?1:2); if(a)play(G,m); else {')
r('double sA=0,sB=0;','int cs[2]={0,0}; double sA=0,sB=0;')
r('o[13]=as;','o[13]=as;o[5]=cs[0]/10;o[6]=cs[0]%10;o[7]=cs[1]/10;o[8]=cs[1]%10;')
open(o+'/fog.cpp','w').write(c)
p=open(S+'fog.py').read()
p=p.replace("squeeze=0.,expose=0.)","squeeze=0.,expose=0.,cb=0,cl=0,ln=0,cm=0,ks=0)").replace("habit,squeeze,expose]","habit,squeeze,expose,cb,cl,ln,cm,ks]").replace("'/tmp/engine.so'","D+'/fog.so'")
open(o+'/fog.py','w').write(p)
