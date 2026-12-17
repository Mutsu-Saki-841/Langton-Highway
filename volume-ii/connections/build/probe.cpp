/* Exhaust all surviving prefixes at either a low cut (mode 0) or a
   forced word near a new diagonal record (mode 1). Mode 2 starts exactly at the minimum qmin. Arguments:
   M first_split shard shards mode_threshold mode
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
static int qmin,more,cap,trigger,budget, split, part, parts, high;
static count_t tasks, assigned, visits, tips, winners;
static char path[LIM+2], longest[LIM+2];

struct Last {
    // At size n, t[i-1] is one plus the last cut with suffix cost >= i
    // or zero. Only entries 1 through budget are inspected.
    alignas(32) short t[K];
    alignas(32) short left[K]; // left[i]=first cut with c<=i
    inline int rise(int r) const {
        // On a black append suffix costs at cuts r..n rise by one.
        // Only pairs i<r<=j can give a larger positive difference.
        // For r>0 the new candidate is 1+max_right(c)-min_left(c).
        if(!r)return 0;
#ifdef __AVX2__
        const __m256i v=_mm256_load_si256((const __m256i*)t),l=_mm256_load_si256((const __m256i*)left);
        return 1+(__builtin_popcount((unsigned)_mm256_movemask_epi8(_mm256_cmpgt_epi16(v,_mm256_set1_epi16(r))))
            -__builtin_popcount((unsigned)_mm256_movemask_epi8(_mm256_cmpgt_epi16(l,_mm256_set1_epi16(r-1)))))/2;
#else
        int gain=1;
        for(int i=0;i<K;i++)gain+=(t[i]>r)-(left[i]>=r);
        return gain;
#endif
    }
    inline Last black(int prev, int n) const {
        Last a;
#ifdef __AVX2__
        __m256i r = _mm256_load_si256((const __m256i*)t);
        __m256i lo = _mm256_permute2x128_si256(r, r, 0x08);
        __m256i l = _mm256_alignr_epi8(r, lo, 14);
        __m256i mask = _mm256_cmpgt_epi16(l, _mm256_set1_epi16((short)prev));
        __m256i v = _mm256_blendv_epi8(r,l,mask);
        _mm256_store_si256((__m256i*)a.t,_mm256_insert_epi16(v,n+1,0));
        r=_mm256_load_si256((const __m256i*)left);
        lo=_mm256_permute2x128_si256(r,r,0x08);
        l=_mm256_alignr_epi8(r,lo,14);
        mask=_mm256_cmpgt_epi16(r,_mm256_set1_epi16((short)(prev-1)));
        v=_mm256_blendv_epi8(r,_mm256_insert_epi16(l,n+1,0),mask);
        _mm256_store_si256((__m256i*)a.left,v);
#else
        a.left[0]=left[0]<prev?left[0]:n+1;
        for(int j=1;j<K;j++)a.left[j]=left[j]<prev?left[j]:left[j-1];
        a.t[0] = (short)(n+1);
        for (int j=1;j<K;++j) a.t[j]=t[j-1]>prev?t[j-1]:t[j];
#endif
        return a;
    }
};

void visit(int z, int h, int n,int s, int target, int start, int white, int loss, int draw, const Last &a) {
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
    // Height in the fresh half-plane is x+y (s). In the high case
    // only s>=2 is forced white on a first read.
    static constexpr char fixed[]="000010000111101000010";
    if (trigger>=2 && s==target) {
       int x=z%SIDE-SIDE/2;
       if(n<20 || h!=0 || std::memcmp(path+n-5,"10011",5) || (target==2&&x>=0)) return;
       if(target==2){
         for(int j=x-1;j<=-2;j++) {
           int w=ORIGIN+j+(1-j)*SIDE;
           if(j>=x&&!last[w])return;
         }
       }
       target+=2;
    }
    if(!r&&trigger==2&&s==1&&target==2){
       int x=z%SIDE-SIDE/2;
       if(x>=-2 && x<=1 && n>18 && h!=1)return;
    }

    int allowed=(n>=(trigger>=2?21:15))?3:1<<(fixed[n]-'0');
    if(r<=0&&(allowed&1)) {
        last[z]=(short)(n+1);
        path[n]='0';
        int k=(h+1)&3;
        visit(z+DIR[k],k,n+1,s+(k<2?1:-1),target,start,white+1,std::max(loss-1,0),draw,a);
    }
    if(r<0 || !(allowed&2) || (!r&&(z==ORIGIN-SIDE || (z==ORIGIN-2&&more) || s>=(trigger>=2?2:0)))) {
        last[z]=(short)r;
        return;
    }
    const int next = start+(r==0);
    // c(j,n)-c(i,n) and a net excess of black reads are both
    // lower bounds on the necessary amplitude. The latter is a fall.
    const int drop = std::max(std::max(draw,loss+1),a.rise(r));
    if((trigger>=1? (white>qmin+4-budget && drop+qmin<=budget && next<=cap)
                : (white>0 && next<=qmin && (trigger==2?qmin:next)+drop<=budget)) && a.t[budget-1]<=r) {
        if(r==0 && next==split) {
            if((tasks++ % parts)!=(unsigned)part){last[z]=(short)r;return;}
            ++assigned;
        }
        const int k=(h+3)&3;
        last[z]=(short)(-n-1);
        path[n]='1';
        Last v=a.black(r,n);
        visit(z+DIR[k],k,n+1,s+(k<2?1:-1),target,next,white-1,loss+1,drop,v);
    } else if(r>0 && account) {
        ++tips; // a forced black extension was excluded
    }
    last[z]=(short)r;
}
} // namespace

int main(int argc,char**argv){
    if(argc!=9) return 2;
    budget=std::atoi(argv[1]); split=std::atoi(argv[2]);
    part=std::atoi(argv[3]); parts=std::atoi(argv[4]);
    if(budget<1 || budget>K || split<1 || split>budget || part<0 || part>=parts || parts<1) return 2;
    more=std::atoi(argv[8]); cap=std::atoi(argv[7]); qmin=std::atoi(argv[5]); trigger=std::atoi(argv[6]);
    if(qmin<0||qmin>budget||!(trigger==0||trigger==1||trigger==2))return 2;
    Last a{};
    visit(ORIGIN,0,0,0,2,0,0,0,0,a);
    longest[high]=0;
    std::printf("word %s\n",longest);
    std::printf("mode=%d cutoff=%d M=%d split=%d part=%d/%d tasks=%llu assigned=%llu nodes=%llu tips=%llu longest=%d multiplicity=%llu unresolved=0\n",
            trigger,qmin,budget,split,part,parts,tasks,assigned,visits,tips,high,winners);
}
