// One pair = a vertical move and then a horizontal move.
// Input and output directions at the first visit to a new column are east.
// Search a positive label only. See AXIS.md for the coverage proof.
#include <array>
#include <algorithm>
#include <cstdint>
#include <cstdlib>
#include <cstdio>
#include <map>
#include <vector>
#include <unordered_map>
#include <tuple>
#include "axis_wide.hpp"
using namespace std;
using U=uint64_t;
constexpr int D=5,W=31;
struct Mark{
 int full=0;
 array<U,D> black{},known{};
 bool operator<(const Mark&r)const{return tie(full,black,known)<tie(r.full,r.black,r.known);}
};
struct Item{int val;Mark prev;int cost;};
Mark start;
map<Mark,Item> best;
map<int,vector<Mark>> todo;
int threshold,goal,runs=0,seam;
unsigned long long nodes=0,all=0,hits=0;
int a[129][129];
constexpr int M=64;
// Translate the endpoint of the first arrival to the new origin.
void finish(int y,int t){
 ++hits;
 Mark v;
 v.full=min(D,start.full+1);
 for(int k=0;k<D;k++){
   bool full=k<v.full;
   if(!full&&(t>9||k>seam))break; // Retaining these extra bits is optional.
   for(int j=-M;j<=M;j++){
      int c=a[M-k][M+j];
      if(c==2&&full)abort();
      if(c==2||(c==0&&full))continue;
      int pos=W+j-y;
      if(pos<0||pos>=64){printf("overflow %d %d %d\n",j,y,t);exit(4);}
      v.known[k]|=U(1)<<pos;
      if(c)v.black[k]|=U(1)<<pos;
   }
 }
 int w=threshold-t;
 auto& old=best[v];
 if(old.val<w){old={w,start,t};todo[w].push_back(v);}
}
U epoch=1,stamp[129];
int mask[129];
Window::Costs cost[D-2][2][49];
vector<array<uint8_t,49*(D-2)>> table;
void setup(){
 using namespace Window;
 build();
 for(int p=3;p<=D;p++)for(int z=p;z<=p+1;z++)for(int k=-24;k<=24;k++)if((k+z)%2!=0)
     ::cost[p-3][z-p][24+k]=travel(mid-z+L*k,z==p?1:3,0);
 table.resize(Window::cost.size());
}
// j is the odd ordinate of the candidate target. Ignore the partial
// left column when it is not wholly known. Black bits are ordered by (x,y).
int proj(int j){
 if(j<-60||j>60)abort();
 if(epoch==stamp[j+M])return mask[j+M];
 int m=0,b=0;
 for(int x=-2;x<=0;x++)for(int y=-3;y<=3;y++,b++){
    int c=a[M+x][M+y+j];
    if(c==1)m|=1<<b;
    if(c==2&&x>=-start.full)abort();
 }
 if(start.full==1)m=Window::M+(m>>7);

 stamp[j+M]=epoch;
 return mask[j+M]=m;
}
// The parity of y-j distinguishes x=-seam from x=-seam-1.
bool reach(int z,int y,int r){
 if(r>=25)return true;
 if(r<z+1)return false;
 int first=y-r;
 if(first%2==0)first++;
 for(int j=first;j<=y+r;j+=2){
    int k=y-j;
    if((z+k)%2==0)abort();
    int m=proj(j);
    auto& v=table[m][49*(seam-3)+24+k];
    if(!v)v=Window::approach(m,cost[seam-3][z-seam][24+k]);
    if(v<=2*r)return true;
 }
 return false;
}
using State=array<U,2*(D+1)+1>;
State chart;
struct Hasher {
 size_t operator()(const State&v)const{
    U h=14029467366897019727ULL;
    for(U x:v)h=(h^x)*11400714785074694791ULL;
    return h;
 }
};
unordered_map<State,int,Hasher> memo;
int wide=0;
void setbit(int x,int y,int c){
 if(!start.full)return;
 if(y<-32||y>=32)return;
 U mask=U(1)<<(32+y);
 for(int i=0;i<2;i++){
     U& w=chart[-2*x+i];
     if(c==i)w|=mask;else w&=~mask;
 }
}
void rec(int x,int y,int h,int t){
 if(t+1-x>=threshold)return;
 // Only for the 17-pair run: after 22 pairs we may discard the fifth
 // column, once back to its right. It cannot influence the saved part.
 if(goal==17&&start.full&&seam==5&&t>=22&&x>=-4){
    seam=4;
    rec(x,y,h,t);
    seam=5;
    return;
 }
 if(start.full&&x==-seam&&h==1){
    if(!reach(seam,y,threshold-t-1))return;
    // Compare the full key, including all assigned cells in this start.
    // A changed site outside the 64-bit cache window disables memoization.
    // In the run that changes its seam, memoize only after the seam
    // is fixed. Column -5 then has no effect on future transitions.
    if(!wide && (goal==17 ? threshold-t>=21&&seam<5 : threshold-t>=19)){
       State key=chart;
       key[2*(D+1)]=y+70;
       if(goal==17){key[10]=key[11]=0;key[2*(D+1)]+=200*seam;}
       auto [it,fresh]=memo.try_emplace(key,t);
       if(!fresh){
          if(it->second<=t)return;
          it->second=t;
       }
       if(goal==17&&memo.size()>3400000)memo.clear();
       if(memo.size()>4700000){printf("mem %zu nodes=%llu\n",memo.size(),nodes);exit(8);}
    }
 }
 if(++nodes>1800000000){printf("cutoff %llu\n",nodes);exit(6);}
 if(x==1){if(h!=1||t%2==0)abort();finish(y,t);return;}
 int& a1=a[x+M][y+M];int p=a1;
 for(int b=0;b<2;b++)if(p==2||p==b){
    a1=1-b;setbit(x,y,a1);if(y<-32||y>=32)++wide;
    int v=h*(2*b-1),y2=y+v;
    int& a2=a[x+M][y2+M];int q=a2; if(y2<-32||y2>=32)++wide;
    for(int c=0;c<2;c++)if(q==2||q==c){
       a2=1-c;setbit(x,y2,a2);if(x>=-2)++epoch;
       int g=v*(1-2*c);
       if(start.full&&x==-seam&&g==-1){
          if(!reach(seam+1,y2,threshold-t-2))continue;
          // First return from the discarded half-plane: vertical shift
          // is odd and costs at least its absolute value in pairs.
          for(int u=1;t+1+u+seam+1<threshold;u+=2){
             rec(x,y2+u,1,t+1+u);
             rec(x,y2-u,1,t+1+u);
          }
       }else rec(x+g,y2,g,t+1);
    }
    a2=q;setbit(x,y2,a2);if(y2<-32||y2>=32)--wide; if(y<-32||y>=32)--wide;
 }
 a1=p;setbit(x,y,a1);if(x>=-2)++epoch;
}
void run(Mark k,int w){
 start=k;threshold=goal+w;seam=k.full?min(D,max(3,k.full+1)):D;
 if(threshold>=61){printf("large cost %d\n",threshold);exit(3);}
 for(int i=-M;i<=0;i++)for(int j=-M;j<=M;j++){
    int q=-1-i;
    U bit=j+W>=0&&j+W<64?U(1)<<(j+W):0;
    a[M+i][M+j]=q<0?0:q>=D?2:(q<k.full||(k.known[q]&bit))?int(bool(k.black[q]&bit)):2;
 }
 memo.clear();chart={};wide=0;for(int x=-D;x<=0;x++)for(int y=-32;y<32;y++)setbit(x,y,a[M+x][M+y]);
 nodes=0;rec(0,0,1,0);all+=nodes;
}
void print(Mark k){
 for(int i=0;i<D;i++){
     printf(" [");
     for(int j=0;j<64;j++)if(k.known[i]>>j&1)printf("%d%c,",j-W,k.black[i]>>j&1?'B':'w');
     printf("]");
 }
}
int main(int argc,char**argv){
 setup();
 goal=argc>1?atoi(argv[1]):17;
 if(argc>2||goal<12||goal>17)abort();
 run(Mark{},0);
 int peak=0;
 while(!todo.empty()){
    auto it=prev(todo.end());int w=it->first;
    Mark k=it->second.back();it->second.pop_back();if(it->second.empty())todo.erase(it);
    if(best[k].val!=w)continue;
    bool info=w>peak||runs%2000==0;
    if(info){
       printf("step %d w=%d states=%d total=%llu prior=%d",runs,w,int(best.size()),all,best[k].cost);print(k);printf("\n");fflush(stdout);
    }
    peak=max(peak,w);
    if(++runs>=200000)return 4;
    auto z=k;
    for(int n=0;z.full&&n<100;n++){
       z=best.at(z).prev;
       if(!(z<k)&&!(k<z)){printf("potential cycle length %d\n",n+1);for(int i=0;i<=n;i++){printf("cost=%d",best.at(z).cost);print(z);printf("\n");z=best.at(z).prev;}return 2;}
    }
    run(k,w);
 }
 printf("done D=%d goal=%d debt=%d states=%d runs=%d nodes=%llu hits=%llu\n",D,goal,peak,int(best.size()),runs,all,hits);
}


