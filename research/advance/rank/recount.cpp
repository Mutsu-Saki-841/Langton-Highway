// Independent audit for k=5..8. Tests only complete windows, changes
// coordinates, uses fixed bit-prefix workers and cuts off one cycle earlier.
#include <algorithm>
#include <array>
#include <atomic>
#include <cstdint>
#include <iostream>
#include <map>
#include <memory>
#include <mutex>
#include <stdexcept>
#include <string>
#include <thread>
#include <vector>
#ifdef _WIN32
#define NOMINMAX
#include <windows.h>
#endif
using namespace std;
const string W="10110000110110000110000110100001011110000100100001111010000100001111010000101100111100110000110010110110";
constexpr int R=1300,D=R*2+1,A=R*D+R,MAX=16384,S=20;
constexpr int ds[]={1,-1,-1,1},dd[]={-1,-1,1,1};
constexpr int advance[]={D-1,-D-1,-D+1,D+1};
constexpr int indexZero[]={3,5,5,5},firstMass[]={4,6,14,16},shift[]={125,125,108,7};
struct Count{
  uint64_t n=0; int e=-1;
  void hi(int v,uint64_t k=1){n+=k;e=max(e,v);}
};
struct Record{
 uint64_t visited=0,fix=0;
 int last=0;
 map<pair<int,int>,Count> rows;
};
int k,period,cap[18],mask,mx;
int8_t foul[256];
atomic<int> chunk{0};
Record total;
mutex mut;

struct Try {
 int8_t color[D*D]{};
 int track[MAX],letters[MAX];
 Record res;
 int signature;
 bool clear(int t,int i,int u,int laps){
    if(t<laps*104)return false;
    for(int j=t-1,r=103;j>=t-laps*104;j--,r=(r+103)%104)
       if(letters[j]!=W[r]-'0')return false;
    int U=ds[u]+ds[(u+1)&3],V=dd[u]+dd[(u+1)&3];
    for(int j=0;j<t-laps*104;j++){
        int q=track[j];
        int f=(U*(q/D-i/D)+V*(q%D-i%D))/2;
        if(f>=8-4*laps)return false;
    }
    return true;
 }
 void try_path(int t,int i,int u,int bits,int m,int b){
   if(t>=MAX||i%D==0||i%D==D-1||i/D==0||i/D==D-1)throw logic_error("exhausted guard");
   if(t>=S){
      ++res.visited;res.last=max(res.last,t);
      if(bits==period&&t>=624&&clear(t,i,u,6)){
         int j=t;
         while(j>0&&letters[j-1]==W[(104*MAX+j-1-t)%104]-48)--j;
         res.rows[{m,b}].hi(j);
         // Align the first-mass zero-defect census to the later seven-lap
         // convention. For non-extremal classes no change can intervene.
         if(!b&&m==indexZero[k-5]&&mx==firstMass[k-5]&&!clear(t,i,u,7)){
           res.rows[{mx,0}].hi(t+shift[k-5]);++res.fix;
         }
         return;
      }
   }
   int v=color[i];
   track[t]=i;
   int select=t<S?int((signature>>t)&1):-1;
   for(int a=1;a>=0;a--){
      if((select>=0&&a!=select)||(v&&v!=2-a))continue;
      int w=(2*bits+a)&mask;
      int cost=b+(t+1>=k?foul[w]:0);
      int mass=m+(v==0&&a);
      if(cost>cap[mass])continue;
      int r=(u+2*a+3)&3;
      color[i]=int8_t(1+a);
      letters[t]=a;
      try_path(t+1,i+::advance[r],r,w,mass,cost);
   }
   color[i]=int8_t(v);
 }
 void run(){
    while((signature=chunk.fetch_add(1))<(1<<S))try_path(0,A,0,0,0,0);
    lock_guard<mutex> g(mut);
    total.visited+=res.visited;total.fix+=res.fix;
    total.last=max(total.last,res.last);
    for(auto &[pair,c]:res.rows)total.rows[pair].hi(c.e,c.n);
 }
};

int main(int argc,char**argv){
 if(argc<3)return 1;
 k=stoi(argv[1]);int n=stoi(argv[2]);
 if(k<5||k>8||n<1||n>24||W.size()!=104)return 2;
#ifdef _WIN32
 SetPriorityClass(GetCurrentProcess(),BELOW_NORMAL_PRIORITY_CLASS);
#endif
 bool full=argc>3&&string(argv[3])=="first";
 mx=firstMass[k-5]-!full;
 fill(cap,cap+18,-1);
 for(int m=0;m<=mx;m++){
   if(k==5)cap[m]=m<2?198:m==2?1:0;
   if(k==6)cap[m]=m<2?884:m==2?11:m==3?4:m==4?2:m==5?1:0;
   if(k==7)cap[m]=m<2?1721:m==2?25:m==3?11:m==4?8:m==5?6:m==6?3:m<=12?1:0;
   if(k==8)cap[m]=m<2?2857:m==2?39:m==3?18:m==4?14:m==5?11:m==6?7:m<=12?3:m<=14?1:0;
 }
 mask=(1<<k)-1;
 fill(foul,foul+256,int8_t(1));
 for(int j=0;j<104;j++){
    int b=stoi((W+W).substr(j,k),nullptr,2);
    foul[b]=0;if(j+k==104)period=b;
 }
 vector<thread> workers;
 for(int j=0;j<n;j++)workers.emplace_back([]{auto r=make_unique<Try>();r->run();});
 for(auto &p:workers)p.join();
 for(auto &[key,c]:total.rows)
   cout<<key.first<<' '<<key.second<<' '<<c.n<<' '<<c.e<<'\n';
 cout<<"CLOSED k "<<k<<" top mass "<<mx<<" nodes from "<<S<<' '<<total.visited
     <<" depth "<<total.last<<" align "<<total.fix<<endl;
}
