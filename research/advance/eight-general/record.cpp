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

// C++17. A cell is unknown (0), now white (1), or now black (2).
// O+x+y*Q is injective over all coordinates reached in N moves.
constexpr int N=1248, R=N+1, Q=2*R+1, O=R*Q+R, START=3*104;
constexpr int dx[]={0,1,0,-1},dy[]={1,0,-1,0},step[]={Q,1,-Q,-1};
const string W="10110000110110000110000110100001011110000100100001111010000100001111010000101100111100110000110010110110";
int cap=8,pat7;
uint8_t vis[Q*Q],bits[N],allowed[8*256];
int visited[N],top;
uint64_t nodes,classified;
int entry,dead,wing;

// At a canonical phase-zero boundary, look for three exact periods.
// In this frame f=-x+y, with normal current heading + left heading.
// Test that nothing before those three periods reached f >= 0.
bool standard(int t,int z,int h){
 for(int i=1;i<=START;++i)
  if(bits[t-i]!=W[(START-i)%104]-'0')return false;
 int x=z%Q,y=z/Q,ax=dx[(h+3)&3]+dx[h],ay=dy[(h+3)&3]+dy[h];
 for(int i=0;i<t-START;++i)
  if((visited[i]%Q-x)*ax+(visited[i]/Q-y)*ay>=0)return false;
 ++classified;
 int e=t-START;
 while(e>0&&bits[e-1]==W[(e-1-t+104*N)%104]-'0')--e;
 entry=max(entry,e);
 return true;
}

void go(int t,int z,int h,int last){
 ++nodes;top=max(top,t);
 int x=z%Q-R,y=z/Q-R;
 if((x< -cap||y< -cap)&&x+y<0){wing=max(wing,t);return;}
 if(t>=START&&last==pat7&&h==1&&x+y>=0&&standard(t,z,h))return;
 if(t==N){cerr<<"depth at "<<x<<","<<y<<" h="<<h<<endl;throw runtime_error("depth");}
 // last is a sentinel 1 followed by up to seven letters.
 int old=vis[z],choices=allowed[(old+4*(x+y>=0))*256+last];
 if(!choices){
  dead=max(dead,t);return;
 }
 visited[t]=z;
 int next=(last*2&255)|(last&128);
 if(choices&1){
  int g=(h+1)&3;bits[t]=0;vis[z]=2;
  go(t+1,z+step[g],g,next);
 }
 if(choices&2){
  int g=(h+3)&3;bits[t]=1;vis[z]=1;
  go(t+1,z+step[g],g,next|1);
 }
 vis[z]=old;
}

int main(int argc,char**argv){
#ifdef _WIN32
 SetPriorityClass(GetCurrentProcess(),BELOW_NORMAL_PRIORITY_CLASS);
#endif
 cap=argc>1?stoi(argv[1]):8;
 if(cap<0||cap>200||W.size()!=104)throw runtime_error("range");
 for(int k=0;k<104;++k){
  int v=1;
  for(int i=0;i<8;++i){
   int b=W[(k+i)%104]-'0';
   for(int j=0;j<8;++j){
    bool ok=(j&3)? (j&3)==1+b : (!b||j<4);
    if(ok)allowed[j*256+v]|=1<<b;
   }
   if(i==7&&k==96)pat7=(v*2&127)|128|b;
   v=v*2+b;
  }
 }
 // The preceding step came from (0,-1), read black and flipped
 // this predecessor to white. Suffix code 3 is sentinel 1 plus bit 1.
 vis[O-Q]=1;go(0,O,0,3);
 cout<<"cap "<<cap<<" nodes "<<nodes<<" top "<<top<<" closed "<<classified<<"\n";
 cout<<"max entry "<<entry<<" max dead "<<dead<<" max wing "<<wing<<"\n";
}
