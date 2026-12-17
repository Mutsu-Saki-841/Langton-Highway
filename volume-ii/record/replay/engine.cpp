/* Second search from the independently produced list of 316 physical heads.
   No original C or generated C code needed. Row coordinates increase south.
   The standard reference version runs one letter at a time. With -DFUSED,
   use the separate physical-window generator emit.py. */
#include <algorithm>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cstdint>
#include <fstream>
#include <string>
using Count=unsigned long long;
#ifndef CUT
#define CUT 112
#endif
static constexpr int L=3072, Q=L+13, O=(Q/2)*(Q+1);
static_assert(CUT>=63 && CUT<=400);
static const int inc[4]={1,-Q,-1,Q};
static const char W[]="10110000110110000110000110100001011110000100100001111010000100001111010000101100111100110000110010110110";
static int budget,part,parts,depth;
// INDEX29 keeps the depth-CUT enumeration and its partition unchanged.
// The budget for output nodes, closures, and all deeper branches stays b.
static inline int indexing(){
#ifdef INDEX29
    return 29;
#else
    return budget;
#endif
}
static Count nodes,split,active,success,costs[64],perhead[316];
static Count counts[64],cell[316][64];
static int longest[64];
static unsigned char cells[Q*Q],nextbits[128];
static char word[L+1],pattern[768];
[[noreturn]] static void fail(int t){
    std::fprintf(stderr,"failure at %d\n",t);
    std::exit(2);
}
static inline void record(int t,int n,int used){
    counts[used]+=n;
    if(longest[used]<t+n)longest[used]=t+n;
}
static inline bool ends(int t,int used){
    if(std::memcmp(word+t-768,pattern,768))return false;
    ++costs[used];++success;return true;
}
#ifdef FUSED
#include "chains.hpp"
#else
constexpr int K=8,KM=(1<<K)-1;
#endif
static void walk(int t,int z,int h,int k,int used){
    if(t==CUT){
        if(split++ % parts!=(unsigned)part)return;
        ++active;
        if(used>budget)return;
    }
#ifdef FUSED
    if(t>CUT && fused(t,z,h,k,used))return;
#endif
    if((t>=CUT || part==0) && used<=budget)record(t-1,1,used);
    if(t>=L)fail(t);
    if(t>=768 && ends(t,used))return;
    int old=cells[z];
    int mask=nextbits[k&127];
    if(old)mask&=old;
    else if(used>=(t<CUT ? indexing() : budget))mask&=1;
    for(int b=0;b<2;++b)if(mask&(1<<b)){
        word[t]='0'+b;
        cells[z]=2-b;
        int g=(h+3+2*b)&3;
        walk(t+1,z+inc[g],g,(2*k+b)&KM,used+(!old&&b));
    }
    cells[z]=old;
}
int main(int argc,char**argv){
    if(argc!=3 && argc!=5)return 1;
    std::ifstream data(argv[1]);
    budget=std::atoi(argv[2]);part=argc>3?std::atoi(argv[3]):0;
    parts=argc>3?std::atoi(argv[4]):1;
    if(!data || budget<0 || budget>29 || part<0 || part>=parts || std::strlen(W)!=104)return 1;
    for(int j=0;j<768;++j)pattern[j]=W[(j+64)%104];
    for(int j=0;j<104;++j){
        unsigned u=0;
        for(int i=0;i<7;++i)u=2*u+W[(i+j)%104]-48;
        nextbits[u]|=1<<(W[(j+7)%104]-48);
    }
    // Known white includes the unexplored half-plane and just-flipped predecessor.
    for(int r=0;r<Q;++r)std::fill(cells+r*Q+r,cells+(r+1)*Q,1);
    cells[O+Q]=1;
    std::string w;
    for(int j=0;j<316;++j){
        if(!(data>>w)||w.size()!=62)fail(-j-1);
        int z=O,h=1,k=1,used=0;
        int where[62],before[62];
        for(int t=0;t<62;++t){
            int b=w[t]-'0',old=cells[z];
            if((b!=0&&b!=1)||(old&&old!=1+b)||
               (t>=6&&!(nextbits[k&127]&(1<<b))))fail(t);
            where[t]=z;before[t]=old;
            word[t]=w[t];
            used+=b&&!old;
            cells[z]=2-b;
            h=(h+3+2*b)&3;
            z+=inc[h];
            k=(2*k+b)&KM;
        }
        Count v=nodes;std::copy_n(counts,budget+1,cell[j]);
        if(used<=indexing())walk(62,z,h,k,used);
        for(int i=0;i<=budget;++i){
            cell[j][i]=counts[i]-cell[j][i];
            nodes+=cell[j][i];
            depth=std::max(depth,longest[i]);
        }
        perhead[j]=nodes-v;
        for(int t=61;t>=0;--t)cells[where[t]]=before[t];
        if(j<5 || (j+1)%20==0){
            std::printf("head=%d assigned=%llu nodes=%llu depth=%d closed=%llu\n",j+1,active,nodes,depth,success);
            std::fflush(stdout);
        }
    }
    if(data>>w)fail(-317);
    for(int c=0;c<=budget;++c){
        std::printf("layer %d %llu %d %llu",c,counts[c],longest[c],costs[c]);
        for(int i=0;i<316;++i)std::printf(" %llu",cell[i][c]);
        std::puts("");
    }
    std::printf("by_cost");
    for(int c=0;c<=budget;++c)std::printf(" %llu",costs[c]);
    std::printf("\nby_head");for(auto n:perhead)std::printf(" %llu",n);
    std::printf("\nsecond budget=%d part=%d/%d assigned=%llu tasks=%llu visits=%llu closed=%llu depth=%d unresolved=0\n",
        budget,part,parts,active,split,nodes,success,depth);
}
