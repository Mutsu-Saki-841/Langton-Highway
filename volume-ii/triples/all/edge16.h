// Vertical and horizontal edges across levels of the signed diagonal a.
// Positions t[0..n] are read in order. End point must be present.
// Compile with -mavx2. See REBUILD.md for the exact rounding argument.
#pragma once
#include <immintrin.h>
#include <cstdint>
namespace strip16 {
using namespace ant;
constexpr int factor(int s) {
    int m=WID-s;
    long long c=((m+32LL)/64*4294967296LL + m/2)/m;
    return int(c);
}
constexpr int miss(int s){
    int m=WID-s;
    long long k=1LL*factor(s)-(1LL<<26);
    long long r=1LL*m*factor(s)-(m+32LL)/64*4294967296LL;
    return int(15*((k<0?-k:k)+(r<0?-r:r)));
}
static_assert(WID>=2048&&WID<=4097&&miss(1)<(1<<26)&&miss(-1)<(1<<26));
inline __m256i mark8(const int* w,__m256i k,__m256i base,__m256i m){
    auto p=_mm256_loadu_si256((const __m256i*)w),q=_mm256_loadu_si256((const __m256i*)(w+1));
    auto d=_mm256_sub_epi32(_mm256_add_epi32(p,q),base);
    return _mm256_add_epi32(_mm256_srai_epi32(_mm256_mullo_epi32(d,k),27),m);
}
template<class Sink> inline void scan(const int* path,int n,int a,int l,int r,Sink emit){
    int factorA=(a<0?-1:1)*factor(std::abs(a)==1?1:-1);
    __m256i mul=_mm256_set1_epi32(factorA);
    __m256i above=_mm256_set1_epi32(l-1),below=_mm256_set1_epi32(r+1);
    int i=0;
    for(;i+16<=n;i+=16){
        int center=path[i+8],h=proj(center,a);
        if(h+8<l||h-7>r)continue;
        __m256i base=_mm256_set1_epi32(2*center),m=_mm256_set1_epi32(h+1);
        __m256i b0=mark8(path+i,mul,base,m);
        __m256i b1=mark8(path+i+8,mul,base,m);
        auto match=[&](__m256i v){
            auto q=_mm256_and_si256(_mm256_cmpgt_epi32(v,above),_mm256_cmpgt_epi32(below,v));
            return (unsigned)_mm256_movemask_ps(_mm256_castsi256_ps(q));
        };
        unsigned mask=match(b0)|(match(b1)<<8);
        if(mask){
            alignas(32) int k[16];
            _mm256_store_si256((__m256i*)k,b0);
            _mm256_store_si256((__m256i*)(k+8),b1);
            while(mask){
                int j=__builtin_ctz(mask);
                emit(i+j+1,k[j]);
                mask&=mask-1;
            }
        }
    }
    while(i<n){
        int k=std::max(proj(path[i],a),proj(path[i+1],a));
        if(k>=l&&k<=r)emit(i+1,k);
        i++;
    }
}
}
