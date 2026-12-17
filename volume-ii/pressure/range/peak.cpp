/* Exhaust the necessary prefix tests at a future minimum of activity.
   Can be used with or without AVX2. One local process per congruence class.
   Use a stack of at least 16 MiB. No acceptance at the depth guard. */
#include <algorithm>
#include <cstdio>
#include <cstdint>
#include <cstdlib>
#include <cstring>
#ifdef __AVX2__
#include <immintrin.h>
#endif

namespace {
using count_t = unsigned long long;
constexpr int LIM = 4096, SIDE = LIM+17, ORIGIN = (SIDE+1)*(SIDE/2);
constexpr int DIR[4] = {SIDE,1,-SIDE,-1};
constexpr int K = 16;
static short last[SIDE*SIDE]; // 0 virgin, positive after white, negative after black
static int budget, split, part, parts, high;
static count_t tasks, assigned, visits, tips, winners;
static char path[LIM+2], longest[LIM+2];

struct Last {
    // At size n, t[i-1] is one plus the last cut with suffix cost >= i
    // or zero. Only entries 1 through budget are inspected.
    alignas(32) short t[K];
    inline Last black(int prev, int n) const {
        Last a;
#ifdef __AVX2__
        __m256i r = _mm256_load_si256((const __m256i*)t);
        __m256i lo = _mm256_permute2x128_si256(r, r, 0x08);
        __m256i l = _mm256_alignr_epi8(r, lo, 14);
        __m256i mask = _mm256_cmpgt_epi16(l, _mm256_set1_epi16((short)prev));
        __m256i v = _mm256_blendv_epi8(r,l,mask);
        _mm256_store_si256((__m256i*)a.t,_mm256_insert_epi16(v,n+1,0));
#else
        a.t[0] = (short)(n+1);
        for (int j=1;j<K;++j) a.t[j]=t[j-1]>prev?t[j-1]:t[j];
#endif
        return a;
    }
};

void visit(int z, int h, int n, int start, int white, int loss, int draw, const Last &a) {
    bool account = start>=split || !part;
    if(account) {
        ++visits;
        if(n>high) { high=n; winners=0; std::memcpy(longest,path,n); }
        winners+=(high==n);
    }
    if(n>=LIM) {
        std::fprintf(stderr,"unresolved boundary at depth %d\n",n);
        std::exit(3);
    }
    int r=last[z];
    if(r<=0) {
        last[z]=(short)(n+1);
        path[n]='0';
        int k=(h+1)&3;
        visit(z+DIR[k],k,n+1,start,white+1,std::max(loss-1,0),draw,a);
    }
    if(r<0 || (!r && z==ORIGIN-SIDE)) {
        last[z]=(short)r;
        return;
    }
    const int next = start+(r==0);
    const int drop = std::max(draw,loss+1);
    if(white>0 && next+drop<=budget && a.t[budget-1]<=r) {
        if(r==0 && next==split) {
            if((tasks++ % parts)!=(unsigned)part){last[z]=(short)r;return;}
            ++assigned;
        }
        const int k=(h+3)&3;
        last[z]=(short)(-n-1);
        path[n]='1';
        Last v=a.black(r,n);
        visit(z+DIR[k],k,n+1,next,white-1,loss+1,drop,v);
    } else if(r>0 && account) {
        ++tips; // a forced black extension was excluded
    }
    last[z]=(short)r;
}
} // namespace

int main(int argc,char**argv){
    if(argc!=5) return 2;
    budget=std::atoi(argv[1]); split=std::atoi(argv[2]);
    part=std::atoi(argv[3]); parts=std::atoi(argv[4]);
    if(budget<1 || budget>K || split<1 || split>budget || part<0 || part>=parts || parts<1) return 2;
    Last a{};
    visit(ORIGIN,0,0,0,0,0,0,a);
    longest[high]=0;
    std::printf("word %s\n",longest);
    std::printf("peak M=%d split=%d part=%d/%d tasks=%llu assigned=%llu nodes=%llu tips=%llu longest=%d multiplicity=%llu unresolved=0\n",
            budget,split,part,parts,tasks,assigned,visits,tips,high,winners);
}
