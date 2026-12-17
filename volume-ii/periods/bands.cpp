// Exact finite checks for NARROW.md. C++17 with unsigned __int128.
// No input, no language filter, no heuristic stopping rule.
#include <vector>
#include <array>
#include <string>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <algorithm>
using namespace std;
using U=unsigned __int128;using H=uint64_t;
const int dx[]={1,0,-1,0},dy[]={0,-1,0,1};
struct Seen{
  vector<U> states;
  vector<unsigned> tab;
  static size_t hash(U m){
   H n=(H(m)^0x93778b4f5a9c1753ULL)*(H(m>>64)^0x542f36744c768d57ULL);
   n^=n>>33;n*=0xff51afd7ed558ccdULL;n^=n>>33;
   return n;
  }
  bool add(U m){
    if(states.size()*4>=tab.size()*3){
     tab.assign(max(size_t(128),tab.size()*2),0);
     for(unsigned i=0;i<states.size();i++){
       auto pos=hash(states[i])&(tab.size()-1);
       while(tab[pos])pos=(pos+1)&(tab.size()-1);
       tab[pos]=i+1;
     }
    }
    auto pos=hash(m)&(tab.size()-1);
    while(tab[pos]){
      if(states[tab[pos]-1]==m)return false;
      pos=(pos+1)&(tab.size()-1);
    }
    states.push_back(m);tab[pos]=states.size();return true;
  }
};
void ensure(bool b,int line){if(!b){fprintf(stderr,"check failed line %d\n",line);exit(1);}}
#define require(b) ensure((b),__LINE__)
void scan(int a,int b){
  Seen s;s.add(0);
  int maxX=0,maxT=0;
  H ret=0,quit=0;
  for(size_t k=0;k<s.states.size();k++){
    for(int r=b;r<a;r+=2){
      auto m=s.states[k];int x=0,y=r,h=0,t=0;
      while(x>=0&&y>=0&&y<a){
        int pos=x*a+y;
        require(pos<128);
        maxX=max(maxX,x);U z=U(1)<<pos;
        h=(h+(m&z?3:1))%4;
        m^=z;x+=dx[h];y+=dy[h];
        ++t;
      }
      maxT=max(maxT,t);
      if(x==-1){s.add(m);ret++;}else quit++;
    }
  }
  require(maxX<=10);
  printf("axis a=%d phase=%d X=%d T=%d masks=%zu returned=%llu out=%llu\n",a,b,maxX,maxT,s.states.size(),(unsigned long long)ret,(unsigned long long)quit);
  fflush(stdout);
}

const int df[]={1,1,-1,-1},dd[]={-1,1,1,-1}; // N,E,S,W
const string W="1011000011011000011000011010000101111000010010000111101000010000"
               "1111010000101100111100110000110010110110";
using Tape=array<array<int,11>,4>;  // s mod 4, transverse coordinate
void turn(int&f,int&d,int&g,int b){
    g=(g+1+2*b)%4; f+=df[g];d+=dd[g];
}
U bit(int r,int d){
    require(0<=r&&r<16&&0<=d&&d<=10);
    return U(1)<<(6*r+d/2);
}
Tape tape(int phase){
    int f=0,d=4,g=0;
    Tape marks{},visits{};
    for(int t=0;t<104;t++){
       require(-8<=f&&f<=3&&0<=d&&d<=10);
       marks[(f+8)%4][d]^=1;
       visits[(f+8)%4][d]++;
       turn(f,d,g,W[(t+phase)%104]-'0');
    }
    require(f==4&&d==4&&g==0);
    for(int i=0;i<4;i++)for(int j=i%2;j<=10;j+=2){
       require(visits[i][j] && (j%10||marks[i][j]));
    }
    return marks;
}
bool locked(U mask,int phase){
    bool old[16][11]{},cur[16][11]{},future[16][11]{};
    for(int i=8;i<16;i++)for(int d=i%2;d<=10;d+=2)
       old[i-8][d]=cur[i-8][d]=bool(mask&bit(i,d));
    int f=0,d=4,g=0;
    for(int t=0;t<104;t++){
       require(f>=-8&&f<=3&&d>=0&&d<=10);
       int b=cur[f+8][d];
       if(W[(phase+t)%104]-'0'!=b)return false;
       for(int j=f;j<=3;j+=4)future[j+8][d]=true;
       cur[f+8][d]^=1;
       turn(f,d,g,b);
    }
    require(f==4&&d==4&&g==0);
    for(int i=0;i<=11;i++)for(int j=0;j<=10;j++)
       if(future[i][j]&&old[i][j]!=cur[i+4][j])return false;
    return true;
}
void box(int lo,int hi,int q,int phase=0,bool mirror=false){
  const int width=hi-lo+1;
  bool H11=width==11;
  if(H11)require(lo==0&&q==0&&!phase);
  int depth=H11?16:(phase?14:12);
  U init=0;
  if(phase){
    auto mask=tape(phase);
    for(int r=0;r<depth;r++)for(int d=lo;d<=hi;d++){
       if((r+q+d)%2)continue;
       int i=(r+q)%4;
       if(mirror?mask[(4-i)%4][10-d]:mask[i][d])init|=bit(r,d);
    }
  }
  Seen cache;cache.add(init);
  H exits[2]{},ret=0,steps=0;
  int maxF=0;
  for(size_t i=0;i<cache.states.size();i++)for(int d=lo;d<=hi;d++){
     int g=q%2;
     if((d+q)%2||d-dd[g]<lo||d-dd[g]>hi)continue;
     int r=0,j=d;
     auto m=cache.states[i];
     while(r>=0&&r<depth&&j>=lo&&j<=hi){
       maxF=max(maxF,r);
       auto z=bit(r,j);
       int b=bool(m&z);m^=z;
       turn(r,j,g,b);
       steps++;
     }
     if(j<lo||j>hi)continue;
     if(r<0){cache.add(m);ret++;continue;}
     require(H11&&r==16&&j==4&&g==0);
     if(locked(m,45))exits[0]++;
     else{require(locked(m,55));exits[1]++;}
  }
  printf("diagonal %d..%d q=%d tape=%d reverse=%d masks=%zu ret=%llu X=%d steps=%llu 45=%llu 55=%llu\n",
        lo,hi,q,phase,int(mirror),cache.states.size(),(unsigned long long)ret,maxF,
        (unsigned long long)steps,(unsigned long long)exits[0],(unsigned long long)exits[1]);
  if(H11)require(cache.states.size()==1492019&&steps==53146401&&exits[0]==37252&&exits[1]==3536);
}
int main(){
   require(W.size()==104);
   for(int a=1;a<=9;a++)for(int r=0;r<2;r++)scan(a,r);
   for(int lo:{0,1})for(int q:{0,1})box(lo,lo+9,q);
   for(int p:{45,55})for(bool m:{false,true})for(int q=0;q<4;q++)box(1,9,q,p,m);
   box(0,10,0);
   puts("PASS");
}
