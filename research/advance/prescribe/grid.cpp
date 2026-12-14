// Verify the finite rectangle for exact defect targets, C++17.
// Acceptance needs the exact one-period tape agreement on all future rays.
// The limits guard the supplied positive witnesses. A guard failure aborts.
#include <algorithm>
#include <array>
#include <atomic>
#include <cstdint>
#include <cstdio>
#include <fstream>
#include <iostream>
#include <mutex>
#include <stdexcept>
#include <string>
#include <thread>
#include <tuple>
#include <utility>
#include <vector>
#ifdef _WIN32
#define NOMINMAX
#include <windows.h>
#endif
using namespace std;
constexpr int D=2048,O=(D+1)*(D/2),P=104,L=20,mask=(1<<L)-1;
constexpr int last=201,low=211,high=50000;
constexpr int del[]={D,1,-D,-1};
constexpr char W[]="10110000110110000110000110100001011110000100100001111010000100001111010000101100111100110000110010110110";
void need(bool ok,const char *text){if(!ok)throw runtime_error(text);}
int X(int p){return p%D-D/2;}
int Y(int p){return p/D-D/2;}

int site(int x,int y){
 need(abs(x)<=900&&abs(y)<=900,"coordinate guard");
 return O+x+D*y;
}
int stop(int r){
 if(r<11){int c[]={250,1450,3000,4700,6500,8300};return c[r-5];}
 return r<=15?18000:r<=25?22000:r<=45?29000:r<=200?32000:high;
}
uint8_t tab[1<<L];
void prepare(){
 for(int m=1;m<=L;m++)for(int j=0;j<P;j++){
   int a=0;
   for(int t=0;t<m;t++)a=2*a+W[(t+j)%P]-48;
   for(;a<=mask;a+=(1<<m)){
     if(m==L)need(tab[a]<L,"phase ambiguity");
     tab[a]=m==L?m+j:m;
   }
 }
}
struct Entry{
 int count,p[3],E,phase,longest,steps;
 array<int,last+1> v;
};
vector<Entry> seeds;
atomic<int> nextcase(0);
atomic<bool> failure(false);
mutex guard;
struct Ant{
 vector<uint8_t> board;
 vector<int> pos,dist;
 Ant():board(D*D){pos.reserve(300000);dist.reserve(20000);}
 bool check_forward(int n,int z){
    // Final period reads pos[n-104 : n], then moves by (dx,dy).
    int dx=X(z)-X(pos[n-P]),dy=Y(z)-Y(pos[n-P]),inc=z-pos[n-P];
    need(abs(dx)==2&&abs(dy)==2,"incorrect period drift");
    const int K=128;
    int least[K][2],cut=(n-P);
    for(auto &h:least)h[0]=h[1]=10000000;
    int x0=X(pos[cut]),y0=Y(pos[cut]);
    auto line=[&](int x,int y){return (x-x0)*(dy/2)-(y-y0)*(dx/2)+K/2;};
    for(int j=cut;j<n;j++){
       int x=X(pos[j]),y=Y(pos[j]),id=line(x,y);
       need(id>=0&&id<K,"tile guard");
       auto &v=least[id][(x+4096)%2];
       v=min(v,x*dx+y*dy);
    }
    auto on=[&](int p){
       int x=X(p),y=Y(p),d=line(x,y);
       return d>=0&&d<K&&x*dx+y*dy>=least[d][(x+4096)%2];
    };
    // At this point all initial sites have been visited. Check every
    // post-block black cell against its preimage and conversely.
    vector<int> pulled;
    for(int p:pos)if((board[p]&1)&&on(p-inc))pulled.push_back(p-inc);
    for(int j=cut;j<n;j++)board[pos[j]]^=1;
    bool ok=true;
    for(int p:pulled)if(!(board[p]&1)){ok=false;break;}
    vector<int> sent;
    if(ok)for(int p:pos)if((board[p]&1)&&on(p))sent.push_back(p+inc);
    for(int j=cut;j<n;j++)board[pos[j]]^=1;
    for(int p:sent)if(!(board[p]&1)){ok=false;break;}
    return ok;
 }
 void run(Entry &a){
   for(int u=0;u<a.count;u++){
     int p=a.p[u];
     need(!board[p],"duplicate site");board[p]=1;
   }
   int z=O,d=0,n=0,run=0,k=0,prev=-1;
   int hist[L]={};pos.clear();dist.clear();
   while(true){
     need(n<500000&&abs(X(z))<D/2-6&&abs(Y(z))<D/2-6,"simulation guard");
     int b=board[z]&1;board[z]=3-b;pos.push_back(z);
     d=(d+1+b*2)&3;z+=del[d];
     k=(k*2+b)&mask;
     int q=tab[k];
     if(n<L-1)q=min(q,n+1);
     if(run&&q!=L+(prev-L+1)%P){
       dist.push_back(run);run=0;
     }
     if(q>=L)run=run?run+1:L;
     else ++hist[q];
     n++;prev=q;
     if(run>=P*4&&q==P){
       bool ok=true;
       for(int j=0;j<a.count;j++)if(board[a.p[j]]<2)ok=false;
       if(ok&&check_forward(n,z))break;
     }
   }
   a.steps=n;a.E=n-run;a.phase=(P-run%P)%P;
   // The end of the last block is phase zero. Check exact onset by
   // reconstructing the last run backwards, including its preceding bit.
   for(int j=n-1;j>=0;j--){
     int p=pos[j];board[p]^=1;
     if(j>=a.E)need((board[p]&1)==W[(a.phase+j-a.E)%P]-48,"word");
     else if(j+1==a.E)need((board[p]&1)!=W[(a.phase+P-1)%P]-48,"first entry");
   }
   for(int p:pos)board[p]=0;
   int t=0;
   for(int r=1;r<L;r++){
     t+=hist[r-1];a.v[r]=t+1-r;
   }
   need(a.v[4]==0,"small language");
   int freq[last+1]={},m=0;
   t=a.E;
   for(int l:dist){t-=l+1-L;m=max(m,l);if(l<=last)++freq[l];}
   int count=int(dist.size());
   for(int r=L;r<last;r++){a.v[r]=t;t+=count;count-=freq[r];}
   for(int r=5;r<last;r++)need(a.v[r]>=a.v[r-1]&&a.v[r]<=a.E,"cost");
   a.longest=m;
   a.v[last]=m<last?a.E:-1;
 }
};
void worker(){
 int i=-1;
 try{
  Ant t;
  while(!failure){
    i=nextcase++;if(i>=int(seeds.size()))return;
    t.run(seeds[i]);
  }
 }catch(const exception&e){lock_guard<mutex>h(guard);failure=true;cerr<<"failed seed "<<i<<": "<<e.what()<<endl;}
}
void dump32(ostream& o,uint32_t a){for(int j=0;j<4;j++){o.put(char(a&255));a>>=8;}}
int main(int argc,char**argv)try{
#ifdef _WIN32
 SetPriorityClass(GetCurrentProcess(),BELOW_NORMAL_PRIORITY_CLASS);
#endif
 if(argc!=4){cerr<<"usage: grid sites.txt jobs output-stem\n";return 1;}
 int jobs=stoi(argv[2]);need(jobs>=1&&jobs<=48,"workers");
 ifstream f(argv[1]);need(bool(f),"input");
 int m,x,y;
 while(f>>m){
   Entry a{};need(m>=1&&m<=3,"mass");a.count=m;
   for(int i=0;i<m;i++){need(bool(f>>x>>y),"coordinates");a.p[i]=site(x,y);}
   seeds.push_back(a);
 }
 need(f.eof()&&!seeds.empty(),"end of data");
 prepare();
 vector<thread> team;
 for(int j=0;j<jobs;j++)team.emplace_back(worker);
 for(auto&t:team)t.join();
 need(!failure,"failed replay");
 string dest=argv[3];
 ofstream index(dest+".bin",ios::binary),rows(dest+".txt",ios::binary);
 vector<vector<int>> place(last+1);
 int64_t steps=0;
 for(int r=5;r<=last;r++)place[r].resize(stop(r),-1);
 for(int i=0;i<int(seeds.size());i++){
   auto &a=seeds[i];steps+=a.steps;
   rows<<a.E<<" "<<a.phase<<" "<<a.longest<<" "<<a.count;
   for(int j=0;j<a.count;j++)rows<<" "<<X(a.p[j])<<" "<<Y(a.p[j]);
   rows<<"\n";
   for(int r=5;r<=last;r++){
     int v=a.v[r];
     if(v<low||v>=stop(r))continue;
     auto &k=place[r][v];
     // At equal mass prefer an already saturated choice.
     if(k<0||make_tuple(a.count,a.E,a.longest)<make_tuple(seeds[k].count,seeds[k].E,seeds[k].longest))k=i;
   }
 }
 vector<bool> used(seeds.size());
 int64_t hit[4]={},total=0,miss=0;
 for(int r=5;r<=last;r++)for(int v=low;v<stop(r);v++){
   int i=place[r][v];
   if(i<0){
     if(miss<40)cerr<<"hole "<<r<<" "<<v<<"\n";
     miss++;
   }else{used[i]=true;hit[seeds[i].count]++;}
   dump32(index,i);total++;
 }
 rows.close();index.close();need(bool(rows)&&bool(index),"output");
 cout<<"seeds "<<seeds.size()<<" steps "<<steps<<" used "<<count(used.begin(),used.end(),true)<<"\n";
 cout<<"covered by 1,2,3 "<<hit[1]<<" "<<hit[2]<<" "<<hit[3]<<"\n";
 cout<<"total "<<total<<" missing "<<miss<<"\n";
 need(miss==0,"incomplete");
 cout<<"PASS\n";return 0;
}catch(const exception&e){cerr<<e.what()<<"\n";return 2;}
