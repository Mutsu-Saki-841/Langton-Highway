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

struct node {int v,prev;};
int main(){
 graph g;g.load();
 int n=g.n;
 vector<int> dist(n),best(n);
 vector<char> in(n);
 vector<node> history;
 int k,r,p,q,action;
 while(scanf("%d%d%d%d%d",&k,&r,&p,&q,&action)==5){
  auto val=[&](int j){return q*(action==2?g.d[j]==r:g.d[j]<r)-p*(g.d[j]<k);};
  fill(dist.begin(),dist.end(),-1000000000);fill(in.begin(),in.end(),0);
  deque<int> todo;
  history.clear();
  for(int i=0;i<104;i++){
    dist[i]=0;best[i]=history.size();history.push_back({i,-1});
    todo.push_back(i);in[i]=1;
  }
  int breach=-1,tie=-1;
  while(!todo.empty()&&breach<0){
    int i=todo.front();todo.pop_front();in[i]=0;
    for(int j:g.edges[i]){
      int w=dist[i]+val(j);
      if(w>dist[j]){
        dist[j]=w;best[j]=history.size();history.push_back({j,best[i]});
        if(w>0){breach=best[j];break;}
        if(w==0&&val(j)>0&&action==1&&tie<0)tie=best[j];
        if(!in[j]){in[j]=1;todo.push_back(j);}
      }
    }
  }
  if(breach<0){
    for(int i=0;i<n;i++)for(int j:g.edges[i])if(dist[j]<dist[i]+val(j))abort();
  }
  if(breach<0&&tie<0)continue;
  printf("%d %d %d %d %d %s",k,r,p,q,action,breach<0?"tie":"bad");
  for(int i=breach<0?tie:breach;i>=0;i=history[i].prev)printf(" %d",history[i].v);
  puts("");
 }
}
