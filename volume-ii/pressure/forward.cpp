/* Independent forward enumeration. Compile with c++ -O3 -std=c++17.
   All suffix costs are enforced by their last threshold positions.
   Coordinates, heading convention and search order differ from back.cpp. */
#include <algorithm>
#include <cstdio>
#include <cstdlib>
#include <cstdint>
using count_t=unsigned long long;
constexpr int N=1536, HALF=N/2+5, WIDTH=2*HALF+1, K=13, SPLIT=13;
// Direction 0=east, 1=north, 2=west, 3=south.
static const int dx[]={1,0,-1,0},dy[]={0,1,0,-1};
static short last[WIDTH][WIDTH];
static char word[N+1],longest[K+1][N+1];
static int budget,part,parts,height[K+1];
static count_t tasks,accepted,all,exact[K+1],best[K+1],length[N+1];
struct Thresholds {short v[16];};
static void explore(int t,int x,int y,int a,int peak,const Thresholds&prev){
    if(t==SPLIT){
        if(tasks++ % parts!=(unsigned)part)return;
        ++accepted;
    }
    if(t>=SPLIT || part==0){
        ++all; ++exact[peak]; ++length[t];
        if(t>height[peak]){
            std::copy_n(word,t,longest[peak]); height[peak]=t; best[peak]=0;
        }
        if(t==height[peak])++best[peak];
    }
    if(t==N){
        std::fprintf(stderr,"depth guard, no conclusion\n");
        std::exit(2);
    }
    short old=last[x][y];
    last[x][y]=(short)(t+1);
    if((!old || word[old-1]=='0') && budget && prev.v[budget-1]<=old){
        Thresholds out{};
        out.v[0]=(short)(t+1);
        for(int k=1;k<=K;++k)
            out.v[k]=prev.v[k-1]>old ? prev.v[k-1] : prev.v[k];
        int b=(a+1)&3;
        word[t]='1';
        explore(t+1,x+dx[b],y+dy[b],b,peak+(out.v[peak]>0),out);
    }
    if(!old || word[old-1]=='1'){
        int b=(a+3)&3;
        word[t]='0';
        explore(t+1,x+dx[b],y+dy[b],b,peak,prev);
    }
    last[x][y]=old;
}
int main(int argc,char**argv){
    if(argc!=2 && argc!=4)return 1;
    budget=std::atoi(argv[1]);part=argc==4?std::atoi(argv[2]):0;
    parts=argc==4?std::atoi(argv[3]):1;
    if(budget<0||budget>K||part<0||part>=parts)return 1;
    Thresholds empty{};
    explore(0,HALF,HALF,1,0,empty);
    for(int i=0;i<=budget;i++)
        std::printf("peak %d %llu %d %llu %s\n",i,exact[i],height[i],best[i],longest[i]);
    std::printf("length");
    for(int i=0;i<=*std::max_element(height,height+budget+1);++i)std::printf(" %llu",length[i]);
    std::printf("\nforward %d %d %d %llu %llu %llu done\n",budget,part,parts,tasks,accepted,all);
}
