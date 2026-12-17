// SPDX-License-Identifier: MIT
// Reachability from white in horizontal strips. Canonical suffixes are interned
// with exact equality. Budget/coordinate overflow returns error, never success.
#include <algorithm>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <string>
#include <vector>
using namespace std;
using I=uint32_t;
using U=uint64_t;
const string W="10110000110110000110000110100001011110000100100001111010000100001111010000101100111100110000110010110110";
constexpr int K=256;
static int mask[256];
[[noreturn]] static void stop(const char* s){fprintf(stderr,"open: %s\n",s);exit(2);}
struct Store{
 vector<I> tab;
 vector<U> key;
 vector<I> work;
 I locate(U x)const{
   U h=x*0x9e3779b185ebca87ULL;
   h=(h^(h>>37))*0x165667919e3779f9ULL;
   I p=(h^(h>>33))&(tab.size()-1);
   while(tab[p] && key[tab[p]]!=x)p=(p+1)&(tab.size()-1);
   return p;
 }
 void grow(){
  tab.assign(max<size_t>(256,tab.size()*2),0);
  for(I i=1;i<key.size();i++)tab[locate(key[i])]=i;
 }
 I intern(I a,I b){
   U x=(U(a)<<32)|b;
   if(!x)return 0;
   if(key.size()*4>tab.size()*3)grow();
   auto& t=tab[locate(x)];
   if(!t){t=I(key.size());key.push_back(x);}
   return t;
 }
};
// Tags are stored separately from immutable suffix keys, so that occupancy
// at column 0 and occupancy inside a longer suffix can share the same key.
struct Boards{
 Store grid;
 vector<unsigned char> start;
 I cap;
 Boards(I c):cap(c){grid.key.push_back(0);enqueue(0);}
 void enqueue(I p){
  if(grid.key.size()>=cap)stop("suffix cap");
  if(start.size()<grid.key.size())start.resize(grid.key.size());
  if(!start[p]){grid.work.push_back(p);start[p]=1;}
 }
};
static void test(int height,int parity,int legal,I cap){
 Boards lib(cap);
 auto& x=lib.grid;
 int depth=0, length=0;
 U steps=0,returns=0,out=0,bad=0;
 I strip[K+1]={};
 for(size_t k=0;k<x.work.size();k++){
  for(int y0=parity;y0<height;y0+=2){
   I suffix=x.work[k];
   int y=y0, pos=0, loaded=0, h=0, n=0, word=1;
   for(;;){
    if(y<0||y>=height){++out;break;}
    if(pos<0){
     ++returns;
     while(loaded)suffix=x.intern(strip[--loaded],suffix);
     lib.enqueue(suffix);
     break;
    }
    if(pos>=K || n>=10000000)stop("coordinate or time");
    if(pos==loaded){
      U a=x.key[suffix];strip[loaded++]=I(a>>32);suffix=I(a);
    }
    int c=(strip[pos]>>y)&1;
    if(legal){
     if(!((mask[word]>>c)&1)){++bad;break;}
     word=word<128?2*word+c:128+((2*word+c)&127);
    }
    strip[pos]^=I(1)<<y;
    h=(h+1+2*c)&3;
    ++steps;depth=max(depth,pos);
    if(h&1)y+=(h==1?-1:1);else pos+=(h==0?1:-1);
    n++;
   }
   length=max(length,n);
  }
 }
 printf("height %d phase %d legal %d masks %zu intern %zu steps %llu returns %llu exits %llu forbidden %llu columns %d maxT %d\n",height,parity,legal,x.work.size(),x.key.size(),(unsigned long long)steps,(unsigned long long)returns,(unsigned long long)out,(unsigned long long)bad,depth+1,length);
 fflush(stdout);
}
int main(int argc,char**argv){
 if(argc!=5||W.size()!=104)return 1;
 int a=atoi(argv[1]),b=atoi(argv[2]),e=atoi(argv[3]);I cap=strtoul(argv[4],nullptr,10);
 if(a<1||b<a||b>31||(e!=0&&e!=1)||cap<10||cap>500000000)return 1;
 for(int j=0;j<104;j++){
   int state=1;
   for(int u=0;u<8;u++){
    int c=W[(j+u)%104]-'0';mask[state]|=1<<c;
    state=state*2+c;
   }
 }
 for(int k=a;k<=b;k++)for(int p=0;p<=1;p++)test(k,p,e,cap);
}
