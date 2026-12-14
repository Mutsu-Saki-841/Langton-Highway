// The complete zero-defect census at the first unbounded mass, k=5,...,8.
// The hypotheses on C_t(k), including spatial guards, are checked separately.
// C++17. Omit concurrency argument to use one thread.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <string>
#include <map>
#include <memory>
#include <vector>
#include <thread>
#include <mutex>
#include <atomic>
#ifdef _WIN32
#define NOMINMAX
#include <windows.h>
#endif
using namespace std;
constexpr char W[]="10110000110110000110000110100001011110000100100001111010000100001111010000101100111100110000110010110110";
constexpr int UP=24,T=18432,R=1200,Q=2*R+1,O=R*Q+R,locklen=728;
constexpr int step[]={Q,1,-Q,-1},dx[]={0,1,0,-1},dy[]={1,0,-1,0};
constexpr int base[]={3,5,5,5},first[]={4,6,14,16};
struct Out {
  uint64_t nodes=0,visits=0;
  int depth=0;
  vector<string> items;
  void merge(const Out& b){
    nodes+=b.nodes;depth=max(depth,b.depth);visits+=b.visits;
    items.insert(items.end(),b.items.begin(),b.items.end());
  }
};
struct Change {int label,inc;};
Change jump[256][2];
int cap[17],pred,K,limit;
atomic<uint64_t> nextJob{0},prefixes{0};
mutex guard;
Out total;
void grammar(){
 if(sizeof(W)!=105)throw runtime_error("word");
 fill(cap,cap+17,-1);
 fill(cap,cap+first[K-5]+1,0);
 limit=(1<<K)-1;
 bool present[512]{};
 for(int p=0;p<104;p++){
   int u=1;present[u]=true;
   for(int i=1;i<=K;i++){
     u=2*u+W[(i+p-1)%104]-48;present[u]=true;
     if(i==K-1&&i+p==104)pred=u;
   }
 }
 int length[512]{};
 for(int n=1;n<=K;n++)for(int i=1<<n;i<2<<n;i++){
   length[i]=present[i]?n:length[(1<<(n-1))|(i&((1<<(n-1))-1))];
 }
 for(int a=1;a<=limit;a++)for(int c=0;c<2;c++){
   int b=2*a+c;
   int y=b<=limit?b:((b&limit)|(1<<(K-1)));
   jump[a][c]={y,length[a]+1-length[b]};
 }
}
struct Search{
 int8_t field[Q*Q]{},bit[T]{};
 int track[T]{};
 Out out;
 uint64_t ordinal=0,assigned=0;
 bool owner;
 bool terminal(int n,int z,int h,int m,int b){
   for(int i=1;i<=locklen;i++)if(bit[n-i]!=W[(locklen-i)%104]-48)return false;
   int u=dx[(h+3)&3]+dx[h],v=dy[(h+3)&3]+dy[h];
   for(int i=0;i<n-locklen;i++){
      int f=u*(track[i]%Q-z%Q)+v*(track[i]/Q-z/Q);
      if(f>=-20)return false;
   }
   int e=n-locklen;
   while(e&&bit[e-1]==W[(e-1+104*T-n)%104]-48)--e;
   string w;
   for(int i=0;i<e;i++)w.push_back(char(48+bit[i]));
   w+=':';w+=to_string((e+104*T-n)%104);
   if(m<base[K-5]||b)throw runtime_error("invalid terminal");
   out.items.push_back(to_string(m)+" "+to_string(n)+" "+w);out.visits++;
   return true;
 }
 void go(int n,int z,int h,int code,int m,int b){
   if(n==UP){
     if(ordinal++!=assigned)return;
     assigned=nextJob++;
   }
   if(n>=UP||owner){++out.nodes;out.depth=max(out.depth,n);}
   if(n>=T||z/Q==0||z/Q==2*R||z%Q==0||z%Q==2*R)
      throw runtime_error("guard n="+to_string(n)+" m="+to_string(m)+" b="+to_string(b)+" x="+to_string(z%Q-R)+" y="+to_string(z/Q-R));
   if(n>=locklen&&code==pred&&terminal(n,z,h,m,b))return;
   int old=field[z];
   track[n]=z;
   if(old!=2){
     const auto &a=jump[code][0];
     if(b+a.inc<=cap[m]){
       int j=(h+1)&3;field[z]=2;bit[n]=0;
       go(n+1,z+step[j],j,a.label,m,b+a.inc);
     }
   }
   if(old!=1){
     const auto &a=jump[code][1];int q=m+(old==0);
     if(b+a.inc<=cap[q]){
       int j=(h+3)&3;field[z]=1;bit[n]=1;
       go(n+1,z+step[j],j,a.label,q,b+a.inc);
     }
   }
   field[z]=int8_t(old);
 }
 void run(){
   assigned=nextJob++;owner=assigned==0;
   go(0,O,0,1,0,0);
   lock_guard<mutex> lock(guard);
   if(!prefixes)prefixes=ordinal;
   if(ordinal!=prefixes)throw runtime_error("split");
   total.merge(out);
 }
};
int main(int argc,char**argv){
 if(argc<2)return 1;
 K=stoi(argv[1]);int jobs=argc>2?stoi(argv[2]):1;
 if(K<5||K>8||jobs<1||jobs>24)return 2;
#ifdef _WIN32
 SetPriorityClass(GetCurrentProcess(),BELOW_NORMAL_PRIORITY_CLASS);
#endif
 grammar();
 vector<thread> ts;
 for(int i=0;i<jobs;i++)ts.emplace_back([]{auto t=make_unique<Search>();t->run();});
 for(auto &t:ts)t.join();
 if(nextJob!=prefixes+jobs)throw runtime_error("allocation");
 sort(total.items.begin(),total.items.end());
 for(auto &s:total.items)cout<<s<<'\n';
 cout<<"CLOSED k "<<K<<" prefixes "<<prefixes<<" nodes "<<total.nodes
     <<" depth "<<total.depth<<" tails "<<total.visits<<endl;
}
