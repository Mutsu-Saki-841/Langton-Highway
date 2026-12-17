// Independent audit for horizontal width 10 (GCC / C++17).
// Black bits; actual turns in (x,y); last column orders use signed moments.
// A first-column transfer table is constructed prior to exploring suffixes.
#include <array>
#include <algorithm>
#include <cstdio>
#include <cstdlib>
#include <vector>
#include <bitset>
#include <map>
#include <cstdint>
using namespace std;
#ifndef ROWS
#define ROWS 10
#endif
constexpr int H=ROWS, B=(1<<(H-1)), A=(H+1)/2, N=16;
using U=unsigned long long;
using Set=bitset<B>;
const int dx[]={0,1,0,-1};
const int dy[]={1,0,-1,0};
void need(bool ok){if(!ok){fprintf(stderr,"check stopped\n");exit(2);}}
struct Board{
 uint16_t black[N+1]{};
};
struct Site{int x,y,h;};
static int moment[2][2*B]{};
void advance(Site& p,Board& b){
 int bit=1<<p.y;
 bool black=b.black[p.x]&bit;
 b.black[p.x]^=bit;
 p.h=(p.h+(black?3:1))%4;
 p.x+=dx[p.h];p.y+=dy[p.h];
}
int compare(const Board& a,const Board& b){
 for(int j=N;j>=1;--j){
  auto x=a.black[j],y=b.black[j];if(x==y)continue;
  int r=moment[j&1][x]-moment[j&1][y];
  return r==0?(x>y?1:-1):2*r;
 }
 return 0;
}
bool operator<(const Board&a,const Board&b){return compare(a,b)<0;}
int decode(int i){return i|((__builtin_popcount(unsigned(i))%2)*B);}
int encode(int i){int h=i&(B-1);need(decode(h)==i);return h;}
struct Output{
 Set left;
 Set child[A];
 void add(const Output& r){
  left|=r.left;for(int j=0;j<A;j++)child[j]|=r.child[j];
 }
};
static Output transfers[A+1][B];
int parity;
static void explore(int port,int id,Output& o){
 int start=port==A?parity:(2*port+parity);
 for(int r=start;r<H;r+=2){
  Site p={0,r,port==A?1:3};
  Board b;b.black[0]=decode(id);
  advance(p,b);
  if(0<=p.y&&p.y<H){
   advance(p,b);
   int j=encode(b.black[0]);
   if(p.x==-1)o.left.set(j);
   else{
    need(p.x==1 && (p.y&1)!=parity);
    o.child[p.y/2].set(j);
   }
  }
  if(port!=A)break;
 }
}
void cache(){
 for(int a=0;a<=A;a++)for(int l=0;l<B;l++){
  Output item;
  if(a==A)item.left.set(l);
  else explore(a,l,item);
  // Transitively close every return to the exterior. Re-scan when
  // new black masks appear, with no reliance on their integer order.
  Set done;
  while(done!=item.left){
   auto next=item.left&~done;
   done=item.left;
   for(auto k=next._Find_first();k<B;k=next._Find_next(k))explore(A,int(k),item);
  }
  transfers[a][l]=item;
 }
}
void run(int ph){
 parity=ph;
 for(int j=0;j<=1;j++)for(int m=0;m<2*B;m++){
  int v=0;
  for(int y=0;y<H;y++)if(m&(1<<y))v+=((y+j+ph)&1)?-y:y;
  moment[j][m]=v;
 }
 cache();
 using Inbox=array<Set,A+1>;
 map<Board,Inbox> pending;
 pending[Board{}][A].set(0);
 U boards=0,suffix=0,all=0,distinct=0;
 int high=0,life=0;
 while(!pending.empty()){
  auto p=pending.extract(pending.begin());
  ++suffix;
  Output image;
  for(int j=0;j<=A;j++){
   const auto& msg=p.mapped()[j];
   for(auto k=msg._Find_first();k<B;k=msg._Find_next(k))image.add(transfers[j][k]);
  }
  boards+=image.left.count();
  for(int y=1-ph;y<H;y+=2){
   const Set& left=image.child[y/2];
   if(left.none())continue;
   ++distinct;
   all+=left.count();
   Board b=p.key();
   Site pos={1,y,1};
   int t=0;
   while(pos.x!=0&&pos.y>=0&&pos.y<H){
    need(pos.x>0&&pos.x<=N&&t<1000000);++t;
    high=max(high,pos.x);
    advance(pos,b);
   }
   if(pos.x==0){
    need((pos.y&1)==ph&&pos.h==3&&compare(b,p.key())>=2);
    life=max(life,t);
    pending[b][pos.y/2]|=left;
   }
  }
  need(pending.size()<=1600000);
 }
 printf("height %d phase %d masks %llu right %llu queries %llu merged %llu columns %d return-steps %d\n",H,ph,boards,suffix,all,distinct,high+1,life);
 fflush(stdout);
}
int main(int argc,char**argv){
 if(argc==1){run(0);run(1);}else if(argc==2){int p=atoi(argv[1]);need(p==0||p==1);run(p);}else return 2;
}
