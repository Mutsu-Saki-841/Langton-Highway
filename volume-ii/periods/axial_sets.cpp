// SPDX-License-Identifier: MIT
// Complete reachability of blank half-strips, no word restriction.
// Columns are stored as occupations with increasing bit index from bottom
// to top. A strictly increasing last-visited column orders right returns.
#include <algorithm>
#include <array>
#include <bitset>
#include <cstdio>
#include <cstdint>
#include <cstdlib>
#include <map>
#include <vector>
using namespace std;
#ifndef HEIGHT
#define HEIGHT 10
#endif
constexpr int H=HEIGHT,C=24,Q=1<<H;
static_assert(H<=14);
using U=uint64_t;
using Mask=bitset<Q>;
using Key=array<uint16_t,C>;
struct Pending { Mask outside, west[H/2+1]; };
using Work=array<Mask,H>;
static const char* die(const char* s){fprintf(stderr,"incomplete: %s\n",s);exit(2);}
static map<Key,Pending> todo;
static int phase;
static int farX=0,peakIt=0;
static U countC=0,countR=0,countOut=0,countD=0,countY=0;
static unsigned white(int x){
 unsigned w=0;
 for(int y=0;y<H;y++)if((x+y+phase)&1)w|=1u<<y;
 return w;
}
// A horizontal visit enters this column with sign dx=+1 or -1. 'm'
// is the bit mask of black H and white V at that instant. Return 0
// means that the vertical motion immediately left the strip.
static int moveColumn(uint16_t& m,int& y,int dx){
 int d=((m>>y)&1)?dx:-dx;
 int a=y+d;
 if(a<0||a>=H)return 0;
 int out=((m>>a)&1)?d:-d;
 m^=(1u<<y)|(1u<<a); y=a;
 return out;
}
struct Edge{int m,a,d;};
static Edge pre[2][Q][H];
static void runRight(const Key& start,int r,const Mask& set){
 Key seq=start;
 ++countY;
 int x=1,y=r,dx=1,t=0;
 while(x>0){
  if(x>C || t>=1000000)die("grid");
  farX=max(farX,x);++t;
  dx=moveColumn(seq[C-x],y,dx);
  if(!dx)return;
  x+=dx;
 }
 peakIt=max(peakIt,t);
 if(!(start<seq) || (y&1)!=phase)die("order");
 if(todo.size()>1800000)die("work cap");
 todo[seq].west[y/2]|=set;
}
static void scan(int p){
 phase=p;farX=0;peakIt=0;countC=countR=countOut=countD=countY=0;
 for(int k=0;k<2;k++)for(int i=0;i<Q;i++)for(int j=p;j<H;j+=2){
   uint16_t m=i;int a=j;
   int d=moveColumn(m,a,1-2*k);
   pre[k][i][j]={m,a,d};
 }
 Key start{};
 for(int x=1;x<=C;x++)start[C-x]=white(x);
 todo[start].outside.set(white(0));
 while(!todo.empty()){
  auto it=todo.begin();Key now=it->first;auto u=it->second;todo.erase(it);
  ++countR;countC=max(countC,U(todo.size()+1));
  Work right{};
  for(int y=p;y<H;y+=2){
    const Mask& s=u.west[y/2];
    for(size_t i=s._Find_first();i<Q;i=s._Find_next(i)){
      auto e=pre[1][i][y];
      if(e.d<0)u.outside.set(e.m);
      if(e.d>0)right[e.a].set(e.m);
    }
  }
  // A left-to-left return in column zero moves an occupied bit upward.
  for(size_t i=u.outside._Find_first();i<Q;i=u.outside._Find_next(i)){
    ++countOut;
    for(int y=p;y<H;y+=2){
      auto e=pre[0][i][y];
      if(e.d<0){
        if(e.m<=int(i))die("left closure");
        u.outside.set(e.m);
      }
      if(e.d>0)right[e.a].set(e.m);
    }
  }
  for(int y=1-p;y<H;y+=2)if(right[y].any()){
    countD+=right[y].count();
    runRight(now,y,right[y]);
  }
  if((countR%1000000)==0){fprintf(stderr,"phase %d keys %llu live %zu columns %d boards %llu\n",p,(unsigned long long)countR,todo.size(),farX+1,(unsigned long long)countOut);fflush(stderr);}
 }
 printf("height %d phase %d masks %llu right %llu live %llu queries %llu merged %llu columns %d return-pairs %d\n",H,p,(unsigned long long)countOut,(unsigned long long)countR,(unsigned long long)countC,(unsigned long long)countD,(unsigned long long)countY,farX+1,peakIt);
 fflush(stdout);
}
int main(int argc,char** argv){
 if(argc==1){scan(0);scan(1);}
 else if(argc==2&&(argv[1][0]=='0'||argv[1][0]=='1'))scan(argv[1][0]-'0');else return 1;
}
