// Independent simultaneous lower bound. No terminal or highway test.
// Run in the directory containing data/m1.txt, ..., data/m10.txt.
#include <algorithm>
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <sstream>
#include <stdexcept>
#include <string>
#ifdef _WIN32
#define NOMINMAX
#include <windows.h>
#endif
using namespace std;
const string P="10110000110110000110000110100001011110000100100001111010000100001111010000101100111100110000110010110110";
constexpr int cap=1600,R=cap+1,side=R*2+1,a0=R*(side+1),mask=(1<<20)-1;
constexpr int mv[]={1,side,-1,-side}; // east, north, west, south
int8_t cells[side*side],match[2<<20],expects[1<<20];
int minval[512],valid[512],m,K,depth;
uint64_t nodes,boundary;
void prepare(){
 fill(expects,expects+(1<<20),int8_t(-1));
 for(int p=0;p<104;p++){
  int u=1;
  for(int i=1;i<=20;i++){
   u=2*u+P[(p+i-1)%104]-'0';
   match[u]=int8_t(i);
  }
  if(expects[u&mask]!=-1)throw logic_error("20");
  expects[u&mask]=int8_t(P[(p+20)%104]-'0');
 }
 for(int r=1;r<=20;r++)for(int u=1<<r;u<(2<<r);u++)
    if(!match[u])match[u]=match[(1<<(r-1))|(u&((1<<(r-1))-1))];
}

void visit(int n,int addr,int face,int remain,int code,int len,int target){
 ++nodes;
 depth=max(depth,n);
 if(n>=cap)throw runtime_error("unresolved prefix");
 int old=cells[addr];
 for(int c=0;c<2;c++){
   if(old?(old!=1+c):(c>remain))continue;
   int bits=(2*code+c)&mask;
   int l=len>=20&&expects[code]==c ? len+1 : match[(1<<min(n+1,20))|bits];
   int end=min(l,K);
   for(int k=target;k<=end;k++)++valid[k];
   int j=target;
   // At each ending time i, L_i tells whether a full j-window is legal.
   // Short suffixes through min(j-1,L_{n+1}) are the only other
   // not-yet-disproved starts. All counts in this test are lower bounds.
   while(j<=K&&n+1-valid[j]-min(j-1,l)>=minval[j])++j;
   if(j<=K){
     int turn=(face+3+2*c)&3;
     cells[addr]=int8_t(2-c);
     visit(n+1,addr+mv[turn],turn,remain-(!old&&c),bits,l,j);
     cells[addr]=int8_t(old);
   }else ++boundary;
   for(int k=target;k<=end;k++)--valid[k];
 }
}
void run(int mass){
 nodes=boundary=0;depth=K=0;m=mass;
 ifstream f("data/m"+to_string(m)+".txt");
 string ln;
 while(getline(f,ln)&&ln.rfind("CLOSED",0)!=0){
   int u,k,b;
   istringstream in(ln);
   if(!(in>>u>>k>>b)||u!=m||b<0||k<=K||k>=512||(!K&&k!=5))
      throw runtime_error("invalid file");
   for(int j=K+1;j<k;j++)minval[j]=minval[K];
   minval[k]=b;K=k;
 }
 if(K<5)throw runtime_error("missing file");
 visit(0,a0,1,m,0,0,5);
 cout<<"mass "<<m<<" through "<<K<<" nodes "<<nodes<<" excluded edges "<<boundary
     <<" depth "<<depth<<endl;
}
int main(int argc,char**argv){
#ifdef _WIN32
 SetPriorityClass(GetCurrentProcess(),BELOW_NORMAL_PRIORITY_CLASS);
#endif
 prepare();
 if(argc==2)run(stoi(argv[1]));
 else for(int i=1;i<=10;i++)run(i);
}
