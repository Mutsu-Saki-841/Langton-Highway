// Minimum initial mass for each prescribed earliest permanent entry time.
// Enumerate all prefixes through e + lookahead, then force a periodic future.
#include <algorithm>
#include <array>
#include <atomic>
#include <cstdint>
#include <fstream>
#include <iostream>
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
namespace spectrum {
using namespace std;
using Wide=uint64_t;
constexpr int SIZE=4096, O=(SIZE+1)*(SIZE/2), N=955, split=13;
const int dir[]={SIZE,1,-SIZE,-1};
const string w="10110000110110000110000110100001011110000100100001111010000100001111010000101100111100110000110010110110";
void require(bool p,string msg){if(!p)throw logic_error(msg);}
int bit(int t){return w[(t+104)%104]-'0';}
int x(int z){return z%SIZE-SIZE/2;}
int y(int z){return z/SIZE-SIZE/2;}
int rotate(int a,int b,int h){
  for(int j=0;j<h;j++)swap(a,b),b=-b;
  return a+SIZE*b;
}
struct Prediction{
   vector<int> black[4],white[4];
   void build(int p,vector<unsigned char> &grid,int T){
     int z=O,h=0;
     int f1=0,f2=0,copy=0;
     vector<int> used;
     for(;;++copy){
        if(copy>=3&&x(z)*f1+y(z)*f2>2*T+16)break;
        for(int j=0;j<104;j++){
           int a=x(z),b=y(z);
           require(abs(a)+T<2047&&abs(b)+T<2047,"test bounds");
           int r=bit(p+j);
           if(!grid[z]){
              require(!r||copy<3,"fresh black late");
              used.push_back(z);
              for(int k=0;k<4;k++)(r?black:white)[k].push_back(rotate(a,b,k));
           }else require(grid[z]==r+1,"alternation");
           grid[z]=2-r;
           h=(h+1+2*r)&3;z+=dir[h];
        }
        if(!copy){
          f1=x(z)/2;f2=y(z)/2;
          require(f1*f1==1&&f2*f2==1,"drift");
          for(int u:used)require(abs(x(u)*f1+y(u)*f2)<=16,"footprint");
        }
        require(!h&&x(z)==2*(copy+1)*f1&&y(z)==2*(copy+1)*f2,"period");
     }
     for(int u:used)grid[u]=0;
   }
};
Prediction tail[104];
int look,mask,cap,T;
vector<vector<int>> options;
array<bool,N+24> target;
struct Answer{
  Wide count=0;
  vector<int> witness;
};
struct Result{
  Wide nodes=0,phases=0,tries=0;
  array<Answer,N> answers;
  void merge(const Result &b){
    nodes+=b.nodes;phases+=b.phases;tries+=b.tries;
    for(int t=0;t<N;t++)if(b.answers[t].count){
      auto &o=answers[t];const auto &p=b.answers[t];
      if(!o.count||p.witness<o.witness)o.witness=p.witness;
      o.count+=p.count;
    }
  }
};
vector<int> stems;
atomic<int> upcoming;
struct Runner{
   vector<unsigned char> grid;
   int sites[32]{};
   Result found;
   Runner():grid(SIZE*SIZE){}
   void check(int t,int z,int h,int m,int p){
     found.phases++;
     const Prediction &pred=tail[p];
     int q=m;
     for(int off:pred.black[h]){
        int k=grid[z+off];
        if(k==2)return;
        if(k==0){
          if(q>=cap)return;
          sites[q++]=z+off;
        }
     }
     ++found.tries;
     for(int off:pred.white[h])if(grid[z+off]==1)return;
     require(q==cap,"a smaller mass escaped a previous stage");
     auto &hit=found.answers[t-look];
     if(!hit.count||lexicographical_compare(sites,sites+q,hit.witness.begin(),hit.witness.end()))
       hit.witness.assign(sites,sites+q);
     ++hit.count;
   }
   template<bool first>void dfs(int t,int z,int h,int m,unsigned last){
     if(first&&t==split){stems.push_back(int(last));return;}
     found.nodes++;
     if(target[t]){
        if(t==look){
           for(int j=0;j<104;j++){
              unsigned u=0;for(int k=0;k<look;k++)u=u*2+bit(j+k);
              if(u==last)check(t,z,h,m,(j+look)%104);
           }
        }else{
           for(int p:options[last&mask])check(t,z,h,m,p);
        }
     }
     if(t==T)return;
     int old=grid[z];
     if(!old&&m<cap){
        grid[z]=2;sites[m]=z;int r=(h+3)&3;
        dfs<first>(t+1,z+dir[r],r,m+1,last*2+1);
     }
     int b=old==1;
     grid[z]=b?2:1;
     int r=(h+1+2*b)&3;
     dfs<first>(t+1,z+dir[r],r,m,last*2+b);
     grid[z]=old;
   }
   void run(int bits){
     int z=O,h=0,m=0,past[split]{};
     for(int i=0;i<split;i++){
       past[i]=z;int b=(bits>>(split-i-1))&1;
       if(b&&!grid[z])sites[m++]=z;
       grid[z]=b?2:1;
       h=(h+1+2*b)&3;z+=dir[h];
     }
     dfs<false>(split,z,h,m,bits);
     for(int s:past)grid[s]=0;
   }
};
Result result;
mutex gate;
void worker(){
   auto r=make_unique<Runner>();
   for(;;){
      int i=upcoming++;
      if(i>=int(stems.size()))break;
      r->run(stems[i]);
   }
   lock_guard<mutex> hold(gate);result.merge(r->found);
}
int driver(int argc,char **argv){
#ifdef _WIN32
 SetPriorityClass(GetCurrentProcess(),BELOW_NORMAL_PRIORITY_CLASS);
#endif
 if(argc!=6){cerr<<"usage: spectrum MASS LOOKAHEAD JOBS TARGETS RESULT\n";return 1;}
 cap=stoi(argv[1]);look=stoi(argv[2]);int jobs=stoi(argv[3]);
 require(1<=cap&&cap<=20&&look>=0&&look<=20&&jobs>0&&jobs<=24,"input");
 ifstream file(argv[4]);int e;
 T=-1;
 while(file>>e){
    require(e>=0&&e<N,"target");
    target[e+look]=true;T=max(T,e+look);
 }
 require(T>=0&&file.eof(),"no targets");
 mask=(1<<(look+1))-1;options.resize(mask+1);
 auto proj=make_unique<Runner>();
 for(int p=0;p<104;p++){
   tail[p].build(p,proj->grid,T);
   int a=1-bit(p-look-1);
   for(int j=look;j>0;j--)a=a*2+bit(p-j);
   options[a].push_back(p);
 }
 proj->dfs<true>(0,O,0,0,0);
 result.merge(proj->found);
 vector<thread> pool;
 for(int j=0;j<jobs;j++)pool.emplace_back(worker);
 for(auto &w:pool)w.join();
 ofstream out(argv[5],ios::binary);require(bool(out),"output");
 int seen=0,last=-1;
 for(int j=0;j<N;j++)if(target[j+look]){
   auto &v=result.answers[j];
   out<<j<<" "<<cap<<" "<<v.count;
   if(v.count)++seen;else last=j;
   for(int z:v.witness)out<<" "<<x(z)<<" "<<y(z);
   out<<"\n";
 }
 out<<"# "<<cap<<" "<<look<<" "<<result.nodes<<" "<<result.phases<<" "<<result.tries<<" "<<seen<<" "<<last<<"\n";
 out.close();require(bool(out),"write");
 cout<<"mass="<<cap<<" look="<<look<<" nodes="<<result.nodes<<" phases="<<result.phases<<" checks="<<result.tries<<" hits="<<seen<<" last="<<last<<endl;
 return 0;
}
}
int main(int argc,char**argv){try{return spectrum::driver(argc,argv);}catch(std::exception& e){std::cerr<<e.what()<<std::endl;return 3;}}
