#include <cstdio>
#include <cstdlib>
#include <vector>
#include <tuple>
#include <map>
#include <array>
#include <algorithm>
#include <string>
#include <cassert>
#include <random>
#include <ctime>
using namespace std;
string W="10110000110110000110000110100001011110000100100001111010000100001111010000101100111100110000110010110110";
constexpr int N=1024;
int id(int d,int f){return N*(d+384)+(f+256);}
pair<int,int> rev(int k){return {k/N-384,k%N-256};}
using vtx=pair<int,int>;
using vv=vector<vtx>;
short phase[1<<20];
bool board[N*N];
vector<int> touched;
vv I;
void put(int d,int f){
 int k=id(d,f);
 if(!board[k]){board[k]=true;touched.push_back(k);}
}
void init(){
 fill(phase,phase+(1<<20),-1);
 int h=0,d=0,f=0,m=0;
 map<vtx,int> seen;
 for(int k=0;k<208;k++){
   int b=W[k%104]-'0';
   if(k<104&&!seen.count({d,f})&&b)I.emplace_back(d,f);
   seen[{d,f}]=b;
   m=((m<<1)+b)&((1<<20)-1);if(k>=104)phase[m]=(k+1)%104;
   h=(h+1+2*b)&3;
   d+=(h>=2?-1:1);
   f+=(h==1||h==2?-1:1);
 }
 assert(I.size()==13&&d==0&&f==8&&h==0);
}
struct out {
 vv rest;
 int d,f,h,tag,n,first,phase,delta=0,offset=0,dmin=0,dmax=0;
 bool ok(){return tag==9;}
};
int caps=30000,clip=-7;
out go(const vv& input,int alt=0,bool saveWord=false){
 for(int k:touched)board[k]=false;
 touched.clear();
 int d=0,f=-40+2*alt,h=0;
 for(auto [a,b]:input)put(a,b);
 for(auto [a,b]:I)put(a,b+f);
 out p;
 int match=0,mask=0;
 p.first=-1;
 int fmin=999,fmax=-999,dmin=999,dmax=-999;
 int lowF=0,upF=0,lowD=0,upD=0;
 for(int t=0;t<=caps;t++){
   p.d=d;p.f=f;p.h=h;p.n=t;
   if(d>clip||d< -380){p.tag=1;return p;}
   if(d>=600||f>=750||f< -250){p.tag=2;return p;}
   if(p.first<0&&f>512){p.tag=2;return p;}
   if(p.first>=0){
     if(match>=416 && (phase[mask]==0)){
      if(h==2&&f<=-48){
        if(d> -16){p.tag=3;return p;}
        p.tag=4;
        for(int a=d-5;a>=min(dmin,lowD);a--)for(int b=min(fmin,lowF);b<=max(fmax,upF);b++)
          if(board[id(a,b)])p.rest.emplace_back(a,b);
        for(auto [a,b]:input)if(a<=d-5&&(a<min(dmin,lowD)||b<min(fmin,lowF)||b>max(fmax,upF))&&board[id(a,b)])p.rest.emplace_back(a,b);
        if(!p.rest.empty()){
          p.tag=9;
          int startD=d-8,startF=10000;
          for(auto [a,b]:p.rest)startF=min(startF,b);
          startF-=(startF&1);
          p.delta=startD;p.offset=startF;
          for(auto&[a,b]:p.rest){a-=startD;b-=startF;}
          sort(p.rest.begin(),p.rest.end());
        }
        return p;
      }
      if((h==0&&f>max(40,fmax-10))||(h==1&&d>max(40,dmax-10))||(h==3&&d<min(-48,dmin+10))){
        bool free=true;
        for(auto [a,b]:input)if((h==0&&b>=f)||(h==1&&a>=d)||(h==3&&a<=d))free=false;
        if(free){p.tag=5+h;return p;}
      }
     }
     fmin=min(fmin,f); fmax=max(fmax,f);dmin=min(dmin,d);dmax=max(dmax,d);
     p.dmin=dmin;p.dmax=dmax;
   }
   int k=id(d,f);
   int b=board[k];
   if(!b)touched.push_back(k);
   board[k]=!b;
   if(saveWord&&p.first>=0)putchar('0'+b);
   if(p.first<0&&b!=W[t%104]-'0'){p.first=t;p.phase=t%104;}
   int old=phase[mask];
   mask=((mask<<1)+b)&((1<<20)-1);
   if(phase[mask]<0)match=0;
   else if(old>=0&&phase[mask]==(old+1)%104)match++;
   else match=20;
   h=(h+1+2*b)&3;
   d+=(h>=2?-1:1); f+=(h==1||h==2?-1:1);
 }
 p.tag=0;return p;
}
void show(const vv& v){for(auto [a,b]:v)printf("%d,%d ",a,b);puts("");}

#include <set>
set<vv> seen;
vector<pair<vv,pair<int,int>>> stack;
long long steps=0, tried=0,edges=0;
int record=0;
void descend(const vv& state,int dep){
 if(!seen.insert(state).second){
  for(int i=0;i<stack.size();i++)if(stack[i].first==state){
   printf("cycle %d to %d at %lld tries\n",i,dep,tried);
   for(auto [st,e]:stack){printf("k=%d alt=%d ",e.first,e.second);show(st);}
   exit(0);
  }
  return;
 }
 if(dep>record){
   record=dep;
   printf("new depth %d states %d edges %lld trials %lld steps=%lld\n",dep,(int)seen.size(),edges,tried,steps);
   if(dep>=3)for(auto [st,e]:stack){printf("k=%d alt=%d ",e.first,e.second);show(st);}
   fflush(stdout);
 }
 if(dep>100)return;
 for(int dk=0;dk<=3-state[0].first;dk+=2){
  vv in=state;for(auto&[a,b]:in)a+=dk;
  clip=3+dk;
  for(int alt=0;alt<=1;alt++){
   ++tried;auto r=go(in,alt);steps+=r.n;
   if(r.ok()){
    edges++;
    stack.push_back({state,{dk,alt}});
    descend(r.rest,dep+1);
    stack.pop_back();
   }
  }
 }
}
int main(int argc,char**argv){
 init();
 int Ntry=argc>1?atoi(argv[1]):100;
 caps=argc>2?atoi(argv[2]):30000;
 int maxclip=argc>3?atoi(argv[3]):40;
 mt19937 rnd(argc>4?atoi(argv[4]):0);
 map<int,int> dist;
 long long effort=0;int ok=0;
 for(int i=0;i<Ntry;i++){
   vv u;
   if(i<22)u.emplace_back(i/2-7,((i/2-7)&1)+2*(i%2));
   else{
    int a=rnd()%11-7;u.emplace_back(a,a&1);
    int extra=rnd()%12;
    for(int j=0;j<extra;j++) {
      int b=rnd()%11-7,c=(rnd()%7)*2+(b&1);
      if(find(u.begin(),u.end(),vtx(b,c))==u.end())u.emplace_back(b,c);
    }
   }
   clip=maxclip;
   auto r=go(u,0);dist[r.tag]++;effort+=r.n;
   if(r.ok()){ok++;descend(r.rest,0);}
   if((i+1)%20000==0){fprintf(stderr,"trials=%d steps=%lld success=%d ms=%lld states %d edges %lld tries %lld steps %lld\n",i+1,effort,ok,(long long)clock(),(int)seen.size(),edges,tried,steps);}
 }
 fprintf(stderr,"trials=%d steps=%lld success=%d ms=%lld states %d edges %lld tries %lld\n",Ntry,effort,ok,(long long)clock(),(int)seen.size(),edges,tried);
}
