#include <algorithm>
#include <cstdint>
#include <iostream>
#include <string>
#include <stdexcept>
#ifdef _WIN32
#define NOMINMAX
#include <windows.h>
#endif
using namespace std;
// Normalize the initial heading to north. Each site is unknown (0),
// known white (1) or known black (2). O is the origin. A single integer
// encodes (x,y) as O+x+y*Q, injectively throughout depth N.
constexpr int N=2496, R=N+1, Q=2*R+1, O=R*Q+R;
constexpr int dx[]={0,1,0,-1},dy[]={1,0,-1,0},step[]={Q,1,-Q,-1};
const string full="10110000110110000110000110100001011110000100100001111010000100001111010000101100111100110000110010110110";
const int START=7*104;
int cap,part,parts,pat7;
uint8_t vis[Q*Q],bits[N], allowed[256*8];
int visited[N];
uint64_t nodes,leaf,classified;
int top,eps[17],height[17]; uint64_t count_cost[17];
// At a canonical phase-zero boundary, look for seven exact periods.
// In the frame of this boundary f=-x+y, so the normal is the sum
// of the current heading and the heading obtained by turning left.
// Reject the test if anything earlier reached f >= -20.
bool close(int t,int z,int h,int spent){
 for(int i=1;i<=START;++i)if(bits[t-i]!=full[(START-i)%104]-48)return false;
 int x=z%Q,y=z/Q,px=dx[(h+3)&3],py=dy[(h+3)&3],ax=px+dx[h],ay=py+dy[h];
 for(int i=0;i<t-START;++i)
   if((visited[i]%Q-x)*ax+(visited[i]/Q-y)*ay>=-20)return false;
 if(spent<5)throw runtime_error("early");
 ++classified;
 int e=t-START;
 while(e>0&&bits[e-1]==full[(e-1-t+104*N)%104]-48)--e;
 int phase=(e-t+104*N)%104;
 eps[spent]=max(eps[spent],e);
 {
  cout<<spent<<' '<<t<<' '<<e<<' '<<phase<<' ';
  if(e==0)cout<<'-';
  for(int i=0;i<e;++i)cout<<int(bits[i]);
  cout<<'\n';
 }
 return true;
}
void go(int t,int z,int h,int last,int rem){
 // Optional disjoint partitions by a hash of the first 20 letters.
 // Nodes above the split are counted only by part 0.
 if(t==20&&parts>1){
  uint32_t key=1;
  for(int i=0;i<20;++i)key=2*key+bits[i];
  if(int(((key*0x9e3779b1U)>>16)%parts)!=part)return;
 }
 if(t>=20||part==0){
  ++nodes;top=max(top,t);++count_cost[cap-rem];
  height[cap-rem]=max(height[cap-rem],t);
 }
 if(t>=START&&last==pat7&&close(t,z,h,cap-rem))return;
 if(t==N){++leaf;if(leaf<4)cerr<<"left "<<t<<' '<<cap-rem<<'\n';return;}
 // last encodes a sentinel 1 and up to seven trailing letters.
 // The next mask depends on this suffix, site status and exhaustion.
 int old=vis[z],choices=allowed[(old+4*(rem==0))*256+last];
 if(!choices)return;
 visited[t]=z;
 if(choices&1){
   int g=(h+1)&3;bits[t]=0;vis[z]=2;
   go(t+1,z+step[g],g,(last*2&255)|(last&128),rem);
 }
 if(choices&2){
   int g=(h+3)&3;bits[t]=1;vis[z]=1;
   go(t+1,z+step[g],g,(last*2&255)|(last&128)|1,rem-(old==0));
 }
 vis[z]=old;
}
int main(int argc,char**argv){
 ios::sync_with_stdio(false);
 if(full.size()!=104)throw runtime_error("period");
#ifdef _WIN32
 SetPriorityClass(GetCurrentProcess(),BELOW_NORMAL_PRIORITY_CLASS);
#endif
 cap=argc>1?stoi(argv[1]):16;
 parts=argc>2?stoi(argv[2]):1;part=argc>3?stoi(argv[3]):0;
 if(cap<0||cap>16||part<0||part>=parts)throw runtime_error("range");
 for(int k=0;k<104;++k){
  int v=1;
  for(int i=0;i<8;++i){
   int b=full[(k+i)%104]-48;
   for(int j=0;j<8;++j){
    if((j&3)?(j&3)==1+b:(!b||j<4))allowed[j*256+v]|=1<<b;
   }
   if(i==7&&k==96)pat7=(v*2&127)|128|b;
   v=v*2+b;
  }
 }

 go(0,O,0,1,cap);if(leaf)throw runtime_error("depth");
 cerr<<"cost "<<cap<<" nodes "<<nodes<<" top "<<top<<" unsolved "<<leaf<<" closed "<<classified<<'\n';
 for(int i=0;i<=cap;++i)cerr<<i<<" "<<count_cost[i]<<" "<<height[i]<<" "<<eps[i]<<'\n';
}
