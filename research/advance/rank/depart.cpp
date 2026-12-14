// Every low-cost first divergence in the middle of a clean standard tail.
#include <array>
#include <algorithm>
#include <iostream>
#include <stdexcept>
#include <cstdint>
#include <string>
#include <vector>
#ifdef _WIN32
#define NOMINMAX
#include <windows.h>
#endif
using namespace std;
constexpr char W[]="10110000110110000110000110100001011110000100100001111010000100001111010000101100111100110000110010110110";
constexpr int N=624,R=N+320,Q=2*R+1,O=R*Q+R;
constexpr int delta[]={Q,1,-Q,-1};
int8_t col[Q*Q];
int B,M,K=9,L=0;
uint64_t nodes,reach;
int phase,depth,low;
uint8_t illegal[1<<14],path[N+1];
void go(int z,int h,int t,int m,int b,int code){
  ++nodes;
  depth=max(t,depth);
  int u=z/Q-z%Q;
  low=min(low,u);
  if(u< -20)throw runtime_error("unseen history required");
  if(t==N){
    if(B!=0||K>8||m!=M||++reach>1)throw runtime_error("unresolved leaf");
    cout<<"live "<<K<<" "<<M<<" "<<phase<<" ";
    for(int i=0;i<t;i++)cout<<int(path[i]);
    cout<<endl;return;
  }
  auto old=col[z]; 
  for(int c=0;c<=1;++c){
    if((old&&c!=old-1)||(!t&&!c))continue;
    int j=m+(old==0&&c);
    int d=(code*2+c)&L,k=b+illegal[d];
    if(k>B||j>M)continue;
    col[z]=int8_t(2-c);
    int f=(h+1+2*c)&3;
    path[t]=c;
    go(z+delta[f],f,t+1,j,k,d);
  }
  col[z]=old;
}
void prove(int k,int m,int b){
 M=m;K=k;B=b;
 nodes=reach=depth=low=0;
 fill(col,col+Q*Q,int8_t(0));
 L=(1<<K)-1;
 fill(illegal,illegal+(1<<K),uint8_t(1));
 for(int p=0;p<104;p++){
    int k=0;
    for(int j=0;j<K;j++)k=2*k+W[(p+j)%104]-48;
    illegal[k]=0;
 }

 int z=O+14-14*Q,h=0,word=0,w=0;
 {
   for(int i=-7*104;i<104;i++){
     phase=(i+7*104)%104;
     int c=W[phase]-48;
     int o=col[z];
     if(o&&o!=c+1)throw logic_error("replay");
     if(i>=0 && !o){
       if(c)throw logic_error("fresh requirement");
       go(z,h,0,0,0,word);
       ++w;
     }
     col[z]=2-c;
     h=(h+1+2*c)&3;z+=delta[h];
     word=(word*2+c)&L;
   }
 }
 if(w!=22||reach!=(K<=8&&B==0&&M==(K<=6?1:K==7?9:11)))
    throw runtime_error("unexpected number of leaves");
 cout<<"K "<<K<<" B "<<B<<" M "<<M<<" fresh "<<w<<" depth "<<depth<<" nodes "<<nodes;
 cout<<" live "<<reach<<" min-height "<<low<<endl;
}
int main(){
 if(sizeof(W)!=105)throw runtime_error("period");
 // Below the frontier
 prove(7,1,3);prove(7,7,1);prove(7,8,0);
 prove(8,1,7);prove(8,7,3);prove(8,9,1);prove(8,10,0);
 prove(9,8,5);prove(9,9,4);prove(9,10,1);
 prove(10,9,6);prove(13,9,10);prove(14,9,12);
 // Exactly at the clean price
 prove(5,1,0);prove(6,1,0);prove(7,9,0);prove(8,11,0);
 cout<<"PASS"<<endl;
}
