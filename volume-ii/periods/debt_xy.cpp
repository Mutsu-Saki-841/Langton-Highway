// Forward-only independent checker. Build with an ISO C++17 compiler.
#include <array>
#include <cstdint>
#include <cstdio>
#include <vector>
#include <set>
#include <unordered_map>
#include <map>
#include <algorithm>
#include <tuple>
#include <cstdlib>
using namespace std;
using U = uint64_t;
constexpr int dx[]{0,1,0,-1},dy[]{1,0,-1,0};
int turn(int h,int black){return (h+(black?3:1))%4;}
#include "window.hpp"
struct State{
  int depth=0;
  array<U,6> black{},known{};
  bool operator<(const State&other)const{
    return tie(depth,black,known)<tie(other.depth,other.black,other.known);
  }
};
constexpr int J=160;
constexpr int N=2*J+1;
int a[N][N];
int cap,wall;
map<State,int> seen;
map<int,set<State>> todo;
int level=0;
unsigned long long calls;
U epoch=1,version[N];
int value[N];
int proj(int j){
 int k=j+J;
 if(k<0||k>=N)abort();
 if(version[k]==epoch)return value[k];
 version[k]=epoch;
 unsigned m=0;int b=0;
 for(auto [x,y]:Window::pixels){
   int c=a[J+x+j][J+y-j];
   if(c==1)m|=1u<<b;
   if(c==2 && (level>=4||b>=4))abort();
   ++b;
 }
 return value[k]=level==2?Window::M+(m/16):m;
}
Window::Costs route[2][109];
vector<array<uint8_t,109>> table;
void build_route(){
 using namespace Window;
 for(int z=wall;z<=wall+1;z++)for(int d=-53;d<=53;d++)if((z+d)%2==0){
   int x=(-z+d)/2,y=(-z-d)/2;
   route[z-wall][54+d]=travel(mid+x+L*y,z==wall?(wall%2):(wall%2?2:3),0);
 }
 table.resize(M+M/16);
}
// Applied only on the way in at the seam or just after moving to the exterior.
// Their parities distinguish the two cases in the cache.
bool reach(int z,int d,int r){
 if(r>=50)return true;
 if((z+d)%2!=0 || z<wall || z>wall+1)abort();
 int low=(d-r-4)/2,high=(d+r+4)/2;
 for(int j=low;j<=high;j++){
    int k=d-2*j;
    if(abs(k)>r+4)continue;
    int m=proj(j);
    auto& c=table[m][54+k];
    if(!c)c=Window::approach(m,route[z-wall][54+k]);
    if(c<=r)return true;
 }
 return false;
}
// A white set and a black set per x+y row, with two words per set.
// Both bits unset means that this site has not yet been assigned.
using Snapshot=array<U,37>;
Snapshot snapshot;
struct Hash{size_t operator()(const Snapshot&k)const{
   U v=1;
   for(U a:k)v=uint64_t((v<<5)+v)^(a*0x9e3779b97f4a7c15ULL);
   return v;
}};
unordered_map<Snapshot,int,Hash> visited;
void update(int x,int y,int c){
  int s=x+y;
  if(x<-64||x>=64||s<-7||s>1)abort();
  U mask=U(1)<<((x+64)%64);
  int z=4*(s+7)+(x+64)/64;
  for(int k=0;k<2;k++,z+=2){
    if(c==k)snapshot[z]|=mask;
    else snapshot[z]&=~mask;
  }
}
void finish(int x,int y,int t){
 State v;
 v.depth=min(level+2,6);
 for(int k=1;k<=6;k++){
   bool known=k<=v.depth;
   if(!known&&(level||t>28))break;
   // During <= 120 moves the old abscissa stays in [-60,60].
   // Initial recorded exceptions outside full rows are in [-32,31].
   for(int u=-60;u<=60;u++){
     int a0=u-x;
     int i=J+u,j=J+y-a0-k;
     if(i<0||i>=N||j<0||j>=N)abort();
     int c=a[i][j];
     if(c==2&&known)abort();
     if(c==2||(!c&&known))continue;
     if(a0<-32||a0>=32)abort();
     v.known[k-1]|=U(1)<<(32+a0);
     if(c)v.black[k-1]|=U(1)<<(32+a0);
   }
 }
 if(v.black[0]&(U(1)<<32))abort();
 int val=cap+2-t;
 auto &w=seen[v];
 if(w<val){w=val;todo[val].insert(v);}
}
void walk(int x,int y,int h,int t){
 int s=x+y;
 if(t+2-s>cap)return;
 if(++calls>18000000000ull){printf("node limit\n");exit(9);}
 if(s==2){if(h!=0||(t%2))abort();finish(x,y,t);return;}
 if(level&&s==-wall&&h==wall%2){
   if(!reach(wall,x-y,cap-t))return;
   if(wall==7||cap-t>=17){
   snapshot[36]=x+64;
   auto [it,added]=visited.try_emplace(snapshot,t);
   if(!added){if(it->second<=t)return;it->second=t;}
   if(visited.size()>4000000)visited.clear();
   }
 }
 int& c=a[J+x][J+y];int old=c;
 for(int b=0;b<2;b++)if(old==2||old==b){
   c=1-b;if(s>=-3)++epoch;if(level)update(x,y,c);
   int g=turn(h,b);
   if(level && s==-wall && g>=2){
      // The two seams have opposite parity. At -6 the immediate return
      // is W,N. At -7 it is S,E. The other displacement prices agree.
      int direct=wall%2?1:-1;
      if(g!=(wall%2?2:3))abort();
      if(!reach(wall+1,x-y+direct,cap-t-1))continue;
      int radius=(cap-t-4-(wall+2))/2;
      walk(x+direct,y-direct,wall%2,t+2);
      for(int u=-radius;u<=radius;u++)if(u!=direct)
         walk(x+u,y-u,wall%2,t+4+2*abs(u));
   }else walk(x+dx[g],y+dy[g],g,t+1);
 }
 if(s>=-3)++epoch;
 c=old;if(level)update(x,y,c);
}
void run(const State& v,int budget){
 level=v.depth;cap=budget-2;
 if(cap>120)abort();
 for(int x=-J;x<=J;x++){
   for(int y=-J;y<=J;y++){
     int k=-(x+y);
     if(k<=0)a[J+x][J+y]=0;
     else if(k>6)a[J+x][J+y]=2;
     else{
       U b=(x>=-32&&x<32)?U(1)<<(32+x):0;
       a[J+x][J+y]=k<=level||(b&v.known[k-1])?int(bool(b&v.black[k-1])):2;
     }
   }
 }
 a[J][J-1]=0;++epoch;
 visited.clear();
 for(int s=-7;s<=1;s++)for(int x=-64;x<64;x++)update(x,s-x,a[J+x][J+s-x]);
 walk(0,0,0,0);
}
int main(int argc,char**argv){
 int c=argc>1?atoi(argv[1]):44;
 if(argc>2||c<40||c>46||c%2)abort();
 wall=c==46?6:7;
 Window::build();build_route();calls=0;
 run(State{},c);
 int runs=0,maximum=0;
 while(!todo.empty()){
   auto p=prev(todo.end());int w=p->first;
   State v=*p->second.begin();p->second.erase(p->second.begin());
   if(p->second.empty())todo.erase(p);
   if(seen.at(v)!=w)continue;
   maximum=max(maximum,w);
   if(++runs<=4||runs%500==0){printf("%d: debt %d, states %d, calls %llu\n",runs,w,int(seen.size()),calls);fflush(stdout);}
   run(v,w+c);
 }
 printf("goal %d states %d runs %d debt %d calls %llu\n",c,int(seen.size()),runs,maximum,calls);
}
