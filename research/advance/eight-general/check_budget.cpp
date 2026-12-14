#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cstdint>
#include <string>
#include <algorithm>
#include <stdexcept>
#ifdef _WIN32
#define NOMINMAX
#include <windows.h>
#endif
using namespace std;

// Independent catalogue check. Instead of current colours, store the
// preceding visit index plus one. The first 8 letters are handled by
// prefix membership in W. Thereafter mask[s] gives all extensions of s.
constexpr int stride=4096,base=2048*stride+2048,limit=1536;
constexpr int step[4]{1,stride,-1,-stride};
constexpr int dx[4]{0,1,0,-1},dy[4]{1,0,-1,0};
const string W="10110000110110000110000110100001011110000100100001111010000100001111010000101100111100110000110010110110";
string block;
int16_t past[stride*stride];
int addresses[limit],mask[8][128],budget,part,parts,top;
char word[limit];
uint64_t total,closed;

// A different stopping criterion. Six copies and no older site at f>=-16
// suffice, since still earlier standard copies have f<=-18, and the
// perturbation check queries only f>=-16.
bool finish(int n,int p,int d,int used){
 if(memcmp(word+n-624,block.c_str(),624)!=0)return false;
 int a=dx[d]+dx[(d+3)&3],b=dy[d]+dy[(d+3)&3];
 for(int i=n-625;i>=0;--i){
  int x=addresses[i]/stride-p/stride,y=addresses[i]%stride-p%stride;
  if(a*x+b*y>=-16)return false;
 }
 int k=n;
 while(k&&word[k-1]==W[103-((n-k)%104)])--k;
 ++closed;
 if(used<5)throw runtime_error("low cost");
 printf("%d %d %d %.*s\n",used,k,(104-(n-k)%104)%104,k,word);
 return true;
}
void visit(int n,int p,int d,int used,int s){
 if(n==17&&parts>1){
  unsigned key=0;
  for(int i=16;i>=0;--i)key=(key*2u)+(word[i]-'0');
  if(int((key*0x9e3779b1u>>16)%parts)!=part)return;
 }
 if(n>=17||part==0){
  ++total;top=max(top,n);
 }
 if(n>=624&&s==54&&finish(n,p,d,used))return;
 if(n==limit)throw runtime_error("depth");
 int prev=past[p],choices=mask[min(n,7)][s];
 if(prev)choices&=(word[prev-1]=='1'?1:2);
 else if(used==budget)choices&=1;
 if(!choices)return;
 addresses[n]=p;past[p]=n+1;
 if(choices&2){
  word[n]='1';int next=(d+3)&3;
  visit(n+1,p+step[next],next,used+!prev,(s*2+1)&127);
 }
 if(choices&1){
  word[n]='0';int next=(d+1)&3;
  visit(n+1,p+step[next],next,used,s*2&127);
 }
 past[p]=prev;
}
int main(int argc,char**argv){
#ifdef _WIN32
 SetPriorityClass(GetCurrentProcess(),BELOW_NORMAL_PRIORITY_CLASS);
#endif
 budget=argc>1?atoi(argv[1]):16;
 parts=argc>2?atoi(argv[2]):1;part=argc>3?atoi(argv[3]):0;
 if(budget<0||budget>16||part<0||part>=parts)throw runtime_error("parameters");
 for(int k=0;k<6;++k)block+=W;
 if(block.size()!=624||block.substr(617)!="0110110")throw runtime_error("period");
 for(int i=0;i<104;++i){
  int s=0;
  for(int j=0;j<8;++j){
   int bit=W[(i+j)%104]-'0';
   mask[j][s]|=1<<bit;s=2*s+bit;
  }
 }
 visit(0,base,0,0,0);
 fprintf(stderr,"%d %llu %llu %d\n",part,(unsigned long long)total,(unsigned long long)closed,top);
}
