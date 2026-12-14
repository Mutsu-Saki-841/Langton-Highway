#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <ctime>
#include <map>
#include <set>
#include <string>
#include <vector>
#include <random>
using namespace std;
const string W="10110000110110000110000110100001011110000100100001111010000100001111010000101100111100110000110010110110";
using point=pair<int,int>;
using marks=vector<point>;
constexpr int N=1024,H=80;
short phase[1<<20];
int clip=33,cap=50000,defects=0,dir=-1;
int idx(int d,int f){return (d+480)*N+f+200;}
point trans(int p){return {p/N-480,p%N-200};}
struct board {
 uint32_t a[N*N];uint32_t stamp=1;
 vector<int> touched;
 bool get(int d,int f){return a[idx(d,f)]==stamp;}
 void put(int d,int f){
   if(!get(d,f)){int p=idx(d,f);a[p]=stamp;touched.push_back(p);}
 }
 void clear(){stamp++;touched.clear();}
 int flip(int d,int f){
   int p=idx(d,f);
   if(a[p]==stamp){a[p]=stamp+1;return 1;}
   if(a[p]!=stamp+1)touched.push_back(p);a[p]=stamp;return 0;
 }
} bmp;
void advance(int&d,int&f,int&h,int b){
 h=(h+1+b*2)&3;
 d+=(h>=2?-1:1);f+=((h==1||h==2)?-1:1);
}
marks I;
void init(){
 fill(phase,phase+(1<<20),-1);
 int d=0,f=0,h=0,m=0;
 set<point> seen;
 for(int i=0;i<208;i++){
   int b=W[i%104]-'0';
   if(seen.insert({d,f}).second&&b)I.push_back({d,f});
   m=((m<<1)+b)&((1<<20)-1);
   if(i>=104)phase[m]=(i+1)%104;
   advance(d,f,h,b);
 }
 assert(I.size()==13&&f==8&&d==0&&h==0);
}
int norm(int d){return dir==-1?d:-4-d;}
struct trace {
 int d,f,t,df,phase,hi,lo,tag;
 marks rest;
};
long long spent=0;
bool run(const marks&input,int dk,int alt,trace&r,int capClip=0){
 if(!capClip)capClip=clip;
 r.tag=0;
 bmp.stamp+=3;bmp.touched.clear();
 int mx=0,cf=-H-36+2*alt;
 for(auto [a,b]:input){bmp.put(a-dir*dk,b);mx=max(mx,b);}
 for(auto [a,b]:I)bmp.put(a,b+cf);
 int d=0,f=cf,h=0,m=0,p=-1,match=0,t0=-1;
 int ddlo=0,ddhi=0,fflo=0,ffhi=0;
 for(int t=0;t<cap;t++){
  ++spent;
  if(d<=-470||d>=510||f>760||f< -H-60||norm(d)>capClip+dk){r.tag=1;return false;}
  if(t0>=0){
   ddlo=min(ddlo,d);ddhi=max(ddhi,d);fflo=min(fflo,f);ffhi=max(ffhi,f);
   if(match>=416&&p==0){
    if(h==2&&f<=-H-24){
      if((dir==-1?d> -16:d<8)){r.tag=3;return false;}
      r.d=d;r.f=f;r.t=t-t0;r.lo=ddlo;r.hi=ddhi;
      int base=d+(dir==-1?-8:16);
      int offset=10000;
      for(int k:bmp.touched)if(bmp.a[k]==bmp.stamp){
        auto [a,b]=trans(k);
        if(norm(a-base)<=3&&b>=-H)offset=min(offset,b);
      }
      if(offset==10000){r.tag=4;return false;}
      offset-=(offset&1);
      r.df=offset;
      int low=max(-H,-H+offset);
      for(int k:bmp.touched)if(bmp.a[k]==bmp.stamp){
        auto [a,b]=trans(k);
        if(b>=low&&norm(a-base)<=clip)r.rest.emplace_back(a-base,b-offset);
      }
      // Below the cutoff use the completed four-layer masks of both old lanes.
      for(int a=-clip-4;a<=clip+3;a++)if(norm(a)<=clip&&norm(a)>3)
       for(int b=offset-H;b< -H;b++){
         int rd=a+base;
         int source=((rd>=-7&&rd<=3)||(rd>=d-3&&rd<=d+7))?-H-8:-H;
         if(bmp.get(rd,source+(b&3)))r.rest.emplace_back(a,b-offset);
       }
      sort(r.rest.begin(),r.rest.end());
      r.tag=9;return true;
    }
    if((h==0&&f>max(mx+10,ffhi-10))||(h==1&&d>capClip+dk+20)||(h==3&&d< -capClip-dk-20)){
      r.tag=5+h;return false;
    }
   }
   if(f< -H+4&&match<416){r.tag=2;return false;}
  }
  int b=bmp.flip(d,f);
  if(t0<0&&b!=W[t%104]-'0'){t0=t;r.phase=t%104;}
  if(t0<0&&f>mx+15){r.tag=4;return false;}
  m=((m<<1)+b)&((1<<20)-1);
  int q=phase[m];
  if(q<0)match=0;
  else if(p>=0&&q==(p+1)%104)match++;
  else match=20;p=q;
  advance(d,f,h,b);
 }
 return false;
}
uint64_t hashstate(const marks&v){
 uint64_t h=1;
 for(auto[a,b]:v)h=(h*1000000007ull+(a+512)*4096+(b+512));
 return h;
}
set<uint64_t> seen;
vector<pair<marks,pair<int,int>>> stack;
int record=0;long long edges=0,steps=0,hits=0;
void show(const marks&v,int cut=3){int n=0;for(auto[a,b]:v)if(norm(a)<=cut)n++;printf("size=%d visible=%d ",(int)v.size(),n);for(auto[a,b]:v)if(norm(a)<=cut)printf(" %d,%d",a,b);puts("");}
void descend(const marks&v,int dep){
 if(!seen.insert(hashstate(v)).second){
   ++hits;
   for(int i=0;i<stack.size();i++)if(stack[i].first==v){
    printf("CYCLE %d..%d\n",i,dep);for(auto [u,e]:stack){printf("dk=%d alt=%d ",e.first,e.second);show(u,clip);}
    exit(0);
   }
   return;
 }
 if(dep>record){record=dep;printf("depth %d states=%d edges=%lld steps=%lld\n",dep,(int)seen.size(),edges,steps);
   if(dep>=4)for(auto&[u,e]:stack){printf("dk=%d alt=%d ",e.first,e.second);show(u);}
   fflush(stdout);
 }
 if(dep>=30)return;
 int left=3;
 for(auto[a,b]:v)left=min(left,norm(a));
 for(int dk=0;dk<=3-left;dk+=2)for(int alt=0;alt<=1;alt++){
   trace r;
   ++steps;
   if(run(v,dk,alt,r)){
     ++edges;
     stack.emplace_back(v,point{dk,alt});descend(r.rest,dep+1);stack.pop_back();
   }
 }
}
int main(int argc,char**argv){
 init();
 int nn=atoi(argv[1]);cap=atoi(argv[2]);clip=atoi(argv[3]);dir=atoi(argv[4]);
 mt19937 rnd(atoi(argv[5]));
 int success=0;
 for(int i=0;i<nn;i++){
   marks u;
   int a=rnd()%11-7;
   u.emplace_back(a,a&1);
   int extra=rnd()%16;
   for(int j=0;j<extra;j++){a=rnd()%11-7;u.emplace_back(a,(rnd()%8)*2+(a&1));}
   trace r;
   if(run(u,0,0,r,max(clip,42))){success++;descend(r.rest,0);}
   if((i+1)%1000==0)fprintf(stderr,"t=%d success=%d states=%d edges=%lld probes=%lld depth=%d hits=%lld costs=%lld ms=%lld\n",i+1,success,(int)seen.size(),edges,steps,record,hits,spent,(long long)clock());
 }
}
