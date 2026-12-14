#include <cstdio>
#include <vector>
#include <deque>
#include <tuple>
#include <string>
#include <algorithm>
#include <numeric>
#include <limits>
#include <cassert>
using namespace std;
struct graph {
 int n;
 vector<vector<int>> edges;
 vector<int> d;
 void load(){
  FILE* f=fopen("sharp-graph.bin","rb");
  auto read=[&](){int x;if(fread(&x,4,1,f)!=1)abort();return x;};
  n=read();edges.resize(n);d.resize(n);
  for(int i=0;i<n;i++){d[i]=read();int w=read();while(w--)edges[i].push_back(read());}
  fclose(f);
 }
};
struct path {int v,prev,dr,dk;};
struct sol {int p=1,q=1;bool cycle=false;vector<int> ids;};
sol solve(graph&g,int r,int k,bool tests=false,bool marginal=false){
 sol res;
 int n=g.n;
 vector<int> dist(n),best(n),list(n),pred(n),start(n);
 vector<char> in(n);
 vector<path> history;
 auto num=[&](int i)->int{return marginal?(g.d[i]==r):g.d[i]<r;};
 auto den=[&](int i)->int{return g.d[i]<k;};
 if(marginal)res.p=0;
 if(tests){res.p=r-8;res.q=k-8;}
 int rounds=0;
 while(++rounds<10000){
  fill(dist.begin(),dist.end(),-1000000000);fill(in.begin(),in.end(),0);
  deque<int> deque;
  history.clear();
  for(int i=0;i<104;i++){
    dist[i]=0;best[i]=history.size();history.push_back({i,-1,0,0});
    deque.push_back(i);in[i]=1;
  }
  int witness=-1;
  while(!deque.empty()&&witness<0){
    int i=deque.front();deque.pop_front();in[i]=0;
    for(int j:g.edges[i]){
      int w=dist[i]+res.q*num(j)-res.p*den(j);
      if(w>dist[j]){
        dist[j]=w;auto old=history[best[i]];best[j]=history.size();
        history.push_back({j,best[i],old.dr+num(j),old.dk+den(j)});
        if(w>0){witness=best[j];break;}
        if(!in[j]){in[j]=1;deque.push_back(j);}
      }
    }
  }
  if(witness<0)return res;
  fill(pred.begin(),pred.end(),-1);
  int from=-1,to=witness,p=history[witness].dr,q=history[witness].dk;
  for(int a=witness;a>=0;a=history[a].prev){
    int i=history[a].v,b=pred[i];
    if(b>=0){
      int x=history[b].dr-history[a].dr,y=history[b].dk-history[a].dk;
      if(y>0&&x*q>=y*p){from=a;to=b;p=x;q=y;}
    }
    pred[i]=a;
  }
  int v=gcd(p,q);res.p=p/v;res.q=q/v;res.cycle=(from>=0);res.ids.clear();
  for(int i=to;i!=from;i=history[i].prev)res.ids.push_back(history[i].v);
  if(tests)return res;
 }
 abort();
}
int main(int argc,char**argv){
 graph g;g.load();
 int k=atoi(argv[1]),l=atoi(argv[2]),u=atoi(argv[3]),kind=argc>4?atoi(argv[4]):0;
 vector<int> rs;if(kind==3){for(int i=5;i<argc;i++)rs.push_back(atoi(argv[i]));}else for(int i=l;i<=u;i++)rs.push_back(i);
 for(int r:rs){
  auto q=solve(g,r,k,kind==1,kind==2);
  printf("%d %d %d %d %c %zu",k,r,q.p,q.q,q.cycle?'C':'F',q.ids.size());
  for(int x:q.ids)printf(" %d",x);puts("");fflush(stdout);
 }
}


