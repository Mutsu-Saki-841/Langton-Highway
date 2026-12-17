// Exact first-seal enumeration. Cell coordinates are Cartesian, stored
// in row order with rows increasing to the south. Uses no previous table.
// The optionally generated header is shared with record/replay.
#include <cstdio>
#include <algorithm>
#include <cstring>
#include <string>
#include <cstdlib>
using Count=unsigned long long;
static constexpr int Q=4096,L=3600,O=Q/2*(Q+1);
#ifndef CUT
#define CUT 85
#endif
static_assert(CUT>=45&&CUT<160);
static const int inc[]={1,-Q,-1,Q};
static const char W[]="10110000110110000110000110100001011110000100100001111010000100001111010000101100111100110000110010110110";
static char word[L+1],pattern[728];
static int phase,budget,part,parts,lo,beginZ,beginH,high[4];
static unsigned char cells[Q*Q],possible[128];
static Count seq,nodes[32],leaves[32][4];
static int longest[32];
[[noreturn]] static void fail(int t){std::fprintf(stderr,"phase %d fail at %d\n",phase,t);std::exit(2);}
static constexpr int delta[]={1,0,3,2};
static int height(int z,int h){
    int x=z%Q-Q/2,y=Q/2-z/Q;
    switch(h){
        case 0:return x+y;
        case 1:return y-x;
        case 2:return -x-y;
        default:return x-y;
    }
}
static inline void record(int t,int n,int used){
    nodes[used]+=n;longest[used]=std::max(longest[used],t+n);
}
static inline void safe(int z,int t){
    int f=Q-z/Q-z%Q;
    lo=std::min(lo,f);
    // At a compressed call the longest omitted chain is at most 40.
    // Stop well above the earliest incoming history. t<L and the
    // alternating axes imply |x|,|y| <= 52+1800 plus the last step.
    if(f< -90||t>=L)fail(t);
}
static bool ends(int t,int used){
    if(std::memcmp(word+t-728,pattern,728))return false;
    // Reconstruct the heading and positions only for plausible seals.
    // The seven copies return to the same orientation at their end.
    int z=beginZ,h=beginH,bound[4]={-4000,-4000,-4000,-4000};
    for(int i=0;i<t-728;i++){
        for(int j=0;j<4;j++)bound[j]=std::max(bound[j],height(z,j));
        h=(h+3+2*(word[i]-'0'))&3;
        z+=inc[h];
    }
    int goal=height(z,h)+28;
    if(bound[h]>=goal-20)return false;
    if(h==3){if(goal<22)return false;}
    else if(high[h]>=goal-20)return false;
    if(used<11||(h==3&&used<15))fail(t);
    ++leaves[used][delta[h]];
    std::printf("%d %d %d %d %.*s\n",phase,delta[h],used,t,t,word);
    return true;
}
#ifdef FUSED
#include "rays.hpp"
#else
constexpr int K=8,KM=(1<<K)-1;
#endif
static void visit(int t,int z,int h,int k,int used){
    if(t==CUT&&seq++%parts!=(unsigned)part)return;
    safe(z,t);
#ifdef FUSED
    if(t>CUT&&fused(t,z,h,k,used))return;
#endif
    if(t>=CUT||part==0)record(t-1,1,used);
    if(t>=728&&ends(t,used))return;
    int old=cells[z],mask=possible[k&127];
    if(old)mask&=old;else if(used==budget)mask&=1;
    for(int b=0;b<2;b++)if(mask>>b&1){
        word[t]=char('0'+b);cells[z]=2-b;
        int g=(h+3+2*b)&3;
        visit(t+1,z+inc[g],g,(2*k+b)&KM,used+(b&&!old));
    }
    cells[z]=old;
}
int main(int argc,char**argv){
    if(argc!=4||std::strlen(W)!=104)return 1;
    budget=std::atoi(argv[1]);part=std::atoi(argv[2]);parts=std::atoi(argv[3]);
    if(budget<1||budget>31||parts<1||part<0||part>=parts)return 1;
    for(int i=0;i<728;i++)pattern[i]=W[i%104];
    for(int i=0;i<104;i++){
        int c=0;
        for(int j=0;j<7;j++)c=2*c+W[(i+j)%104]-'0';
        possible[c]|=1<<(W[(i+7)%104]-'0');
    }
    int z=O,h=1,k=0;
    // Backwards from phase zero by 4200 steps to phase 64.
    for(int i=1;i<=4200;i++){
        z-=inc[h];h=(h+1-2*(W[(104-i%104)%104]-'0'))&3;
    }
    int cost=0,changes=0;
    for(int i=-4200;i<104;i++){
        if(i==0&&(z!=O||h!=1||cost!=22))fail(i);
        if(i>=0&&!cells[z]&&(possible[k&127]&2)){
            if(W[i]!='0'||cost!=22)fail(i);
            ++changes;phase=i;beginZ=z;beginH=h;
            cells[z]=1;word[0]='1';
            int g=(h+1)&3;
            visit(1,z+inc[g],g,(2*k+1)&KM,1);
            cells[z]=0;
        }
        int b=W[(i+4264)%104]-'0';
        if(cells[z]&&cells[z]!=b+1)fail(i);
        cost+=b&&!cells[z];
        cells[z]=2-b;
        for(int j=0;j<4;j++)high[j]=std::max(high[j],height(z,j));
        k=(k*2+b)&KM;h=(h+3+2*b)&3;z+=inc[h];
    }
    if(changes!=7)fail(-1);
    std::printf("end %d %d %d %llu %d\n",budget,part,parts,seq,lo);
    for(int j=0;j<=budget;j++)
        std::printf("cost %d %llu %d %llu %llu %llu %llu\n",j,nodes[j],longest[j],leaves[j][0],leaves[j][1],leaves[j][2],leaves[j][3]);
}
