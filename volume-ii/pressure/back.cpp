/* Exhaust finite physical words using the largest suffix cost. No legality
   restriction. Build: c++ -O3 -std=c++17 back.cpp -o back
   back budget [shard nshards]; all shards required; no success at guard. */
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <algorithm>
#include <limits>
using Count=unsigned long long;
constexpr int N=1536, Q=N+7, C=(Q/2)*(Q+1), SPLIT=14, MAX=16;
static const int dir[4]={Q,1,-Q,-1};
static unsigned char first[Q*Q]; // 0 unknown, 1 first read white, 2 first read black
static char w[N+1], example[MAX+1][N+1];
static Count total, exact[MAX+1], cnt[MAX+1], hist[N+1],tasks,assigned;
static int m,part,parts,top[MAX+1];
static void visit(int n,int z,int h,int c,int peak){
    if(n==SPLIT){
        if(tasks++ % parts!=(unsigned)part)return;
        ++assigned;
    }
    if(n>=SPLIT || !part){
        ++total; ++hist[n]; ++exact[peak];
        if(n>top[peak]){
            top[peak]=n;cnt[peak]=0;
            for(int j=0;j<n;++j)example[peak][j]=w[n-1-j];
        }
        if(top[peak]==n)++cnt[peak];
    }
    if(n==N){
        std::fprintf(stderr,"guard reached, no conclusion\n");
        std::exit(2);
    }
    int q=z-dir[h],old=first[q];
    if(old!=1){
        first[q]=1; w[n]='0';
        visit(n+1,q,(h+3)&3,c-(old==2),peak);
    }
    if(old!=2 && c<m){
        first[q]=2; w[n]='1';
        visit(n+1,q,(h+1)&3,c+1,std::max(peak,c+1));
    }
    first[q]=(unsigned char)old;
}
int main(int argc,char**argv){
    if(argc!=2 && argc!=4) return 1;
    m=std::atoi(argv[1]);part=argc==4?std::atoi(argv[2]):0;
    parts=argc==4?std::atoi(argv[3]):1;
    if(m<0||m>MAX||part<0||part>=parts)return 1;
    visit(0,C,0,0,0);
    for(int i=0;i<=m;i++){
        std::printf("peak %d %llu %d %llu %s\n",i,exact[i],top[i],cnt[i],example[i]);
    }
    std::printf("length");
    for(int n=0;n<=*std::max_element(top,top+m+1);++n)std::printf(" %llu",hist[n]);
    std::printf("\nback %d %d %d %llu %llu %llu done\n",m,part,parts,tasks,assigned,total);
}
