// Small direct check at 14 pairs per column. No cache or patch pruning.
#include <array>
#include <algorithm>
#include <cstdint>
#include <cstdlib>
#include <cstdio>
#include <map>
#include <vector>
#include <tuple>
using namespace std;
using U=uint64_t;
#ifndef DEP
#define DEP 4
#endif
constexpr int D=DEP,W=31;
struct Mark{
 int full=0;
 array<U,D> black{},known{};
 bool operator<(const Mark&r)const{return tie(full,black,known)<tie(r.full,r.black,r.known);}
};
struct Item{int val;Mark prev;int cost;};
Mark start;
map<Mark,Item> best;
map<int,vector<Mark>> todo;
int threshold,goal,runs=0;
unsigned long long nodes=0,all=0,hits=0;
int a[129][129];
constexpr int M=64;
void finish(int y,int t){
 ++hits;
 Mark v;
 v.full=min(D,start.full+1);
 for(int k=0;k<D;k++){
   bool full=k<v.full;
   if(!full&&(start.full||t>9))break;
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
void rec(int x,int y,int h,int t){
 if(t+1-x>=threshold)return;
 if(++nodes>300000000){printf("cutoff %llu\n",nodes);exit(6);}
 if(x==1){if(h!=1||t%2==0)abort();finish(y,t);return;}
 int& a1=a[x+M][y+M];int p=a1;
 for(int b=0;b<2;b++)if(p==2||p==b){
    a1=1-b;
    int v=h*(2*b-1),y2=y+v;
    int& a2=a[x+M][y2+M];int q=a2;
    for(int c=0;c<2;c++)if(q==2||q==c){
       a2=1-c;
       int g=v*(1-2*c);
       if(start.full&&x==-D&&g==-1){
          for(int u=1;t+1+u+D+1<threshold;u+=2){
             rec(x,y2+u,1,t+1+u);
             rec(x,y2-u,1,t+1+u);
          }
       }else rec(x+g,y2,g,t+1);
    }
    a2=q;
 }
 a1=p;
}
void run(Mark k,int w){
 start=k;threshold=goal+w;
 if(threshold>=60){printf("large cost %d\n",threshold);exit(3);}
 for(int i=-M;i<=0;i++)for(int j=-M;j<=M;j++){
    int q=-1-i;
    U bit=j+W>=0&&j+W<64?U(1)<<(j+W):0;
    a[M+i][M+j]=q<0?0:q>=D?2:(q<k.full||(k.known[q]&bit))?int(bool(k.black[q]&bit)):2;
 }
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
 goal=argc>1?atoi(argv[1]):14;
 if(argc>2||goal<12||goal>14)abort();
 run(Mark{},0);
 int peak=0;
 while(!todo.empty()){
    auto it=prev(todo.end());int w=it->first;
    Mark k=it->second.back();it->second.pop_back();if(it->second.empty())todo.erase(it);
    if(best[k].val!=w)continue;
    bool info=w>peak||runs<16||runs%1000==0;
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
