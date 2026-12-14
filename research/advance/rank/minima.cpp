// All-length lower envelopes over ALL placements of at most m black cells.
// No precomputed data. A violation of a finite guard is a failure.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>
#include <map>
#include <utility>
#ifdef _WIN32
#define NOMINMAX
#include <windows.h>
#endif
using namespace std;
const string W="10110000110110000110000110100001011110000100100001111010000100001111010000101100111100110000110010110110";
constexpr int T=20000,R=1024,Q=2*R,lower=5, maxlen=512;
constexpr int dx[]={0,1,0,-1},dy[]={1,0,-1,0};
struct Move { int node, len; bool good; };
Move links[2400][2];
int endpattern=-1;
void wordgraph(){
 map<string,int> states;
 for(int i=0;i<=20;i++)for(int j=0;j<104;j++){
    string w=(W+W).substr(j,i);
    if(!states.count(w)){int n=int(states.size());states.emplace(w,n);}
 }
 if(states.size()>=2400||states.at("")!=0)throw logic_error("word graph");
 for(auto [s,id]:states)for(int c=0;c<2;c++){
   string n=s+char('0'+c);
   bool ok=(W+W).find(n)!=string::npos;
   while(!states.count(n))n.erase(0,1);
   links[id][c]=Move{states.at(n),int(n.size()),ok};
 }
 endpattern=states.at(W.substr(84));
}

using Site=pair<int,int>;
using Seed=vector<Site>;
// Initial incumbents. These are replayed before the search. The final
// exclusion does not require them to be optimal.
const vector<Seed> starter={
 {},
 {{1,-3}},
 {{-1,0},{-2,1}},
 {{-1,0},{-2,1},{2,-3}},
 {{-2,-1},{-1,-3},{0,-2},{-3,-5}},
 {{-2,-1},{-1,-2},{0,-3},{0,-2},{-4,1}},
 {{-1,1},{-2,0},{-3,-1},{-2,-1},{-1,-1},{1,3}},
 {{-2,0},{-3,-1},{-4,-2},{-3,-2},{-2,-2},{-1,-2},{0,2}},
 {{0,1},{-1,2},{-2,3},{-2,2},{-2,1},{-2,0},{-1,-1},{2,-1}},
 {{0,1},{-1,2},{-2,3},{-2,1},{-3,0},{-3,-1},{-2,-2},{-1,-2},{2,-1}},
 {{0,1},{-1,2},{-2,3},{-2,2},{-2,1},{-3,0},{-3,-1},{-2,-2},{-1,-2},{2,-1}}
};
int M,K,X[T],Y[T],best[maxlen],credit[maxlen],inc[maxlen];
Seed past,witness[maxlen];
int8_t board[Q*Q];
uint64_t nodes=0,closed=0;
int deepest=0,initialheight=0;

struct Here {
 int t,x,y,h,state,l;
 int at()const{
   if(t>=T||x< -R||x>=R||y< -R||y>=R)throw runtime_error("position or depth");
   return (x+R)*Q+y+R;
 }
 Here next(int c) const{
   auto r=links[state][c];int b=(h+1+2*c)&3;
   return {t+1,x+dx[b],y+dy[b],b,r.node,r.good?l+1:r.len};
 }
 bool terminal() const{
   if(l<312||state!=endpattern)return false;
   int u=dx[(h+3)&3]+dx[h],v=dy[(h+3)&3]+dy[h];
   for(int j=0;j<t-312;j++)if((X[j]-x)*u+(Y[j]-y)*v>=0)return false;
   return true;
 }
};
// credit[k] counts the already failed starts which matched at least k
// letters before failure. At time t the number of known k-defects is
// t-l-credit[k]. Every counter is monotone on extensions.
int change(int x,int y,int value){
 int high=-1;
 if(y>x)return high;
 for(int k=lower;k<=min(x,K);k++){
   int a=x+1-max(k,y);
   credit[k]+=value*a;
   high=max(high,credit[k]+best[k]);
 }
 return high;
}
void award(int e){
 ++closed;
 for(int k=lower;k<=K;k++){
   int cost=e-credit[k];
   if(cost<best[k]){best[k]=cost;witness[k]=past;inc[k]=e;}
 }
}
void warm(const Seed &s){
 Here v{};past.clear();
 fill(credit,credit+maxlen,0);
 vector<int> touched;
 while(!v.terminal()){
   int at=v.at();auto &o=board[at];int c;
   X[v.t]=v.x;Y[v.t]=v.y;
   if(o)c=o-1;
   else{
      c=find(s.begin(),s.end(),Site{v.x,v.y})!=s.end();
      if(c)past.emplace_back(v.x,v.y);
      touched.push_back(at);
   }
   o=2-c;
   auto u=v.next(c);
   change(v.l,u.l,1);v=u;
 }
 for(int i:touched)board[i]=0;
 award(v.t-v.l);
}
void walk(const Here &v,int high){
 ++nodes;
 deepest=max(deepest,v.t);
 if(v.terminal()){award(v.t-v.l);return;}
 const int i=v.at(),o=board[i];
 X[v.t]=v.x;Y[v.t]=v.y;
 for(int c=(!o?0:o-1);c<=(!o?int(past.size()<size_t(M)):o-1);++c){
   auto u=v.next(c);
   int upper=high;
   if(!o&&c)past.emplace_back(v.x,v.y);
   board[i]=2-c;
   if(u.l<=v.l)upper=max(upper,change(v.l,u.l,1));
   // A stale maximum only weakens pruning after a better incumbent.
   if(u.t-u.l<upper)walk(u,upper);
   if(u.l<=v.l)change(v.l,u.l,-1);
   board[i]=o;
   if(!o&&c)past.pop_back();
 }
}
int main(int argc,char**argv){
 if(argc!=2)return 1;
 M=stoi(argv[1]);
 if(M<1||M>10)return 2;
#ifdef _WIN32
 SetPriorityClass(GetCurrentProcess(),BELOW_NORMAL_PRIORITY_CLASS);
#endif
 wordgraph();K=maxlen-1;
 fill(best,best+maxlen,T);
 for(int i=1;i<=M;i++)warm(starter[i]);
 initialheight=best[K];
 if(initialheight+20>K)throw runtime_error("length");
 K=initialheight+20;
 past.clear();
 fill(credit,credit+maxlen,0);
 closed=0;
 walk(Here{},initialheight);
 for(int k=lower;k<=K;k++){
   if(credit[k]||best[k]<0||best[k]>inc[k])throw logic_error("count");
   if(k<K&&best[k]>best[k+1])throw logic_error("monotone");
   if(k>lower&&best[k]==best[k-1]&&witness[k]==witness[k-1])continue;
   cout<<M<<' '<<k<<' '<<best[k]<<' '<<inc[k];
   for(auto [x,y]:witness[k])cout<<' '<<x<<','<<y;
   cout<<'\n';
 }
 if(best[K]!=inc[K])throw logic_error("final");
 cout<<"CLOSED "<<M<<" K "<<K<<" nodes "<<nodes<<" depth "<<deepest
     <<" leaves "<<closed<<" minE "<<best[K]<<endl;
}
