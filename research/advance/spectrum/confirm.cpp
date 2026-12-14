// A separate lower check for earliest entry e=0,...,954.
// One prefix tree, increasing lookback from time zero, direct literal continuation.
// The proposed minimum masses are used only as search caps. If any were larger
// than necessary the checker fails on the first lower-cost witness.
#include <algorithm>
#include <array>
#include <atomic>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <string>
#include <thread>
#include <vector>
#ifdef _WIN32
#define NOMINMAX
#include <windows.h>
#endif
namespace other {
using namespace std;
constexpr int WID=4096,LAG=7,M=954,origin=(WID/2)*(1+WID);
int motion[]={WID+1,WID-1,-WID-1,1-WID};
const string ref="10110000110110000110000110100001011110000100100001111010000100001111010000101100111100110000110010110110";
int r(int i){return int(ref.at(i%104)-48);}
int U(int p){return p/WID-2048;}int V(int p){return p%WID-2048;}
void insist(bool p){if(!p)throw runtime_error("independent replay failed");}
using I=uint64_t;
using Table=array<I,M+1>;
int mass[M+1],last[16];
Table counts{};
vector<int> phases[1<<(LAG+1)],initial[1<<LAG];
struct Period{
  int stride=0,offset[104]{},mark[104]{},minproj=99,maxproj=-99;
  void make(int p,int h){
    int z=0,d=h;
    for(int j=0;j<104;j++){
      offset[j]=z;mark[j]=r(p+j)+1;
      d=(d+3+2*r(p+j))%4;z+=motion[d];
    }
    stride=z;
    insist(d==h&&(abs(z)==4||abs(z)==4*WID));
    for(int off:offset){
       int h0=proj(origin+off);
       minproj=min(minproj,h0);maxproj=max(maxproj,h0);
       insist(max(abs(U(origin+off)),abs(V(origin+off)))<=16);
    }
    insist(maxproj-minproj<16);
    // The fourth copy sees no sites older than the last three.
    // Its newly contacted cells are all white. This circular boundary repeats.
    vector<int> seen;
    for(int i=0;i<4;i++)for(int j=0;j<104;j++){
      int a=i*stride+offset[j],next=mark[j];
      for(int b=int(seen.size())-1;b>=0;b--)if(a==seen[b]){
          insist(mark[b%104]+next==3);next=1;break;
      }
      if(i==3)insist(next==1);
      seen.push_back(a);
    }
  }
  int proj(int z)const{return (abs(stride)==4?V(z):U(z))*(stride>0?1:-1);}
};
Period span[4][104];
struct Work{
  vector<uint8_t> board;
  int memo[60000];uint8_t save[60000];
  I nodes=0,candidates=0;
  Table hit{};
  Work():board(WID*WID){}
  // Forced walk. Each previously unvisited black requirement costs one unit.
  void attempt(int t,int z,int h,int used,int p){
    ++candidates;
    const auto &d=span[h][p];int e=t-LAG;
    int n=0;bool ok=true;int begin=d.proj(z);
    // At a period boundary use |u|, |v| <= t on the visited prefix.
    for(int j=0;j<3||begin+4*j+d.minproj<=t;j++,z+=d.stride){
       if(abs(U(z))>2000||abs(V(z))>2000||n>=59896)throw runtime_error("guard");
       for(int k=0;k<104;k++){
         int point=z+d.offset[k],w=d.mark[k];
         int old=board[point];
         if(old?old!=w:(w==2&&++used>mass[e])){ok=false;break;}
         memo[n]=point;save[n++]=uint8_t(old);board[point]=uint8_t(3-w);
       }
       if(!ok)break;
    }
    while(n){--n;board[memo[n]]=save[n];}
    if(ok){
       if(used!=mass[e])throw runtime_error("improved at "+to_string(e));
       ++hit[e];
    }
  }
  void search(int t,int z,int h,int used,unsigned tail){
    ++nodes;
    if(t>=LAG&&mass[t-LAG]>=used){
       const auto &choice=t==LAG?initial[tail]:phases[tail&255];
       for(int p:choice)attempt(t,z,h,used,p);
    }
    if(t>=last[used]+LAG)return;
    auto old=board[z];
    for(int c=0;c<2;c++){
       if(old&&old!=1+c)continue;
       int m=used+(old==0&&c==1);
       if(t>=last[m]+LAG)continue;
       int q=(h+3+2*c)%4;
       board[z]=uint8_t(2-c);
       search(t+1,z+motion[q],q,m,tail*2+c);
    }
    board[z]=old;
  }
};
int driver(int argc,char **argv){
#ifdef _WIN32
 SetPriorityClass(GetCurrentProcess(),BELOW_NORMAL_PRIORITY_CLASS);
#endif
 if(argc!=2){cerr<<"confirm table.txt\n";return 1;}
 ifstream file(argv[1]);int e,m;I x;int next=0;
 while(file>>e>>m>>x){
    insist(e==next++&&e<=M&&0<m&&m<=13&&x);mass[e]=m;counts[e]=x;
 }
 insist(next==M+1);
 fill(begin(last),end(last),-100);
 for(int i=0;i<=M;i++)for(int j=0;j<=mass[i];j++)last[j]=i;
 for(int a=0;a<104;a++){
    int u=0;
    for(int j=0;j<LAG;j++)u=2*u+r(a+j);
    initial[u].push_back((a+LAG)%104);
    int history=((1-r(a+103))<<LAG)+u;phases[history].push_back((a+LAG)%104);
    for(int k=0;k<4;k++)span[k][a].make(a,k);
 }
 Work w;w.search(0,origin,1,0,0);
 for(int i=0;i<=M;i++)if(counts[i]!=w.hit[i]){
   cerr<<"e="<<i<<" expected="<<counts[i]<<" found="<<w.hit[i]<<"\n";return 2;
 }
 cout<<"PASS e=0..954 nodes="<<w.nodes<<" forced tails="<<w.candidates<<"\n";
 return 0;
}
}
int main(int argc,char**argv){try{return other::driver(argc,argv);}catch(std::exception&x){std::cerr<<x.what()<<std::endl;return 3;}}
