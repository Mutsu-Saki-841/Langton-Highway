#include <cstdio>
#include <string>
#include <vector>
#include <algorithm>
#include <array>
#include <map>
#include <ctime>
#include <cassert>
using namespace std;
const string W="10110000110110000110000110100001011110000100100001111010000100001111010000101100111100110000110010110110";
const int N=256, C=(N+1)*(N/2), D=N+1;
struct pt {
 int x,y,h;
 pt step(int b) const {int g=(h+1+2*b)&3; return {x+(g==1)-(g==3),y+(g==0)-(g==2),g};}
 int a()const{return C+x*N+y;}
 int d()const{return x+y;}
 int f()const{return y-x;}
};
int bd[N*N]; // -1 unknown, 0/1 required next
struct ending {pt anchor; int q; vector<pair<int,int>> required;};
vector<ending> endphase[4][1024];
int phase[104], allowed[2048], histmask,k,bound,side,maxD,maxF,minF,targ,BEST,BUDGET=1<<30;
int cnt[104],best[104];
long long nodes;
string w;
void precompute(){
 histmask=(1<<(k-1))-1;
 int mask=0;
 for(int t=-104;t<104;t++){
   int b=W[(104+t)%104]-'0';
   if(t>=0)phase[t]=mask;
   mask=mask*2+b;allowed[mask]=1;mask&=histmask;
 }
 pt cur{0,0,2}; // reverse by pi
 for(int q=0;q<104;q++){
   ending e{cur,q,{}};
   pt t=cur;
   map<int,int> seen;
   for(int j=q;j<104*7;j++){
     int b=W[j%104]-'0';
     int off=t.a()-cur.a();
     if(!seen.count(off)) e.required.push_back({off,b});
     else assert(seen[off]!=b);
     seen[off]=b;t=t.step(b);
   }
   for(int h=0;h<=histmask;h++){
     if((h&1)==(W[(q+103)%104]-'0'))continue;
     bool good=true;
     int m=h;
     for(int j=q;j<q+k;j++){m=m*2+W[j%104]-'0';good&=allowed[m];m&=histmask;}
     if(good)endphase[cur.h][h].push_back(e);
   }
   cur=cur.step(W[q]-'0');
 }
}
void dfs(int p,pt cur,int mask,int cost,int lo,int hi){
 ++nodes;
 int n=w.size();
 int d=cur.d();
 for(const auto& e:endphase[cur.h][mask]){
   int delta=d-e.anchor.d(), f=cur.f()-e.anchor.f();
   if ((side>0 && (delta<8||delta>maxD||lo<-7||hi>delta+7))||
       (side<0 && (delta>-16||delta<-maxD||hi>3||lo<delta-3)))continue;
   if((targ&&delta!=targ)||f>20||f<minF-3) continue;
   int z=cost;
   bool ok=true;
   for(auto [off,b]:e.required){
     int a=bd[cur.a()+off];
     if(a==-1)z+=b;
     else if(a!=b){ok=false;break;}
   }
   if(ok&&z<=BUDGET){
     int i=abs(delta);
     if(z<best[i]||(z==best[i]&&n<cnt[i])){
       best[i]=z;cnt[i]=n;
       printf("k=%d side=%2d L=%2d cost=%2d p=%2d q=%2d d=%3d f=%3d word=%s n=%lld ms=%.1f\n",
              k,side,n,z,p,e.q,delta,f,w.c_str(),nodes,clock()*1000.0/CLOCKS_PER_SEC);
       fflush(stdout);
     }
     if(!BEST)exit(0);
   }
 }
 if(n>=bound||cost>BUDGET||cur.f()<minF||cur.f()>maxF)return;
 if(side>0?(d<-7||d>maxD+7):(d>3||d<-maxD-3))return;
 int &a=bd[cur.a()],b0=a;
 for(int b=0;b<2;b++)if((n||b==1)&&(b0<0||b==b0)&&allowed[mask*2+b]){
   a=1-b;w.push_back(b+'0');
   dfs(p,cur.step(b),(mask*2+b)&histmask,cost+(b&&b0<0),min(lo,d),max(hi,d));
   w.pop_back();a=b0;
 }
}
int main(int argc,char**argv){
 k=atoi(argv[1]);bound=atoi(argv[2]);side=atoi(argv[3]);
 maxD=argc>4?atoi(argv[4]):(side<0?16:8);
 minF=argc>5?atoi(argv[5]):-4;maxF=argc>6?atoi(argv[6]):24;
 targ=argc>7?atoi(argv[7]):0;BEST=argc>8?atoi(argv[8]):0;
 BUDGET=argc>9?atoi(argv[9]):999;
 fprintf(stderr,"k=%d n=%d side=%d maxD=%d minF=%d maxF=%d\n",k,bound,side,maxD,minF,maxF);
 fill(bd,bd+N*N,-1);fill(best,best+104,9999);
 precompute();
 pt cur{14,-14,0};
 for(int t=-104*7;t<104;t++){
   int p=(104*7+t)%104;
   int &a=bd[cur.a()],b=W[p]-'0';
   if(t>=0&&!b&&a==-1&&allowed[phase[p]*2+1])dfs(p,cur,phase[p],0,-7,3);
   assert(a==-1||a==b);a=1-b;cur=cur.step(b);
 }
 fprintf(stderr,"done nodes=%lld ms=%.3f\n",nodes,clock()*1e3/CLOCKS_PER_SEC);
}
