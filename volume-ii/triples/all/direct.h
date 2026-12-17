// A logical block with fixed arrays. Precondition: by construction, lane i
// is always bound to history[i], ink[i]. No pointer alias between lanes.
// No change to the input, pilot, certificates, stopping rule, or stride.
template<int S> inline __attribute__((always_inline)) void quad(int* p,int* v, int** out,unsigned* bits){
    constexpr int dir=S%4==0?1:S%4==1?-WID:S%4==2?-1:WID;
    #pragma GCC unroll 16
    for(int i=0;i<N;i++){
        int u=p[i];
        int b=ink[i][u];
        ink[i][u]=static_cast<signed char>(~b);
        out[i][S]=u;
        v[i]^=b;
        bits[i]=bits[i]*2u-(unsigned)b;
        p[i]=u+dir+(v[i]&(-2*dir));
    }
    if constexpr(S%4!=3)quad<S+1>(p,v,out,bits);
}
inline __attribute__((noinline)) void block(Slot *a,unsigned* keys){
    static_assert(step==32);
    int p[N],v[N];int* out[N];unsigned bits[N]{};
    #pragma GCC unroll 16
    for(int i=0;i<N;i++){
        p[i]=a[i].z;v[i]=a[i].v;out[i]=history[i]+a[i].t;
    }
    for(int j=0;j<32;j+=4){
        quad<0>(p,v,out,bits);for(auto& o:out)o+=4;
    }
    #pragma GCC unroll 16
    for(int i=0;i<N;i++){
        keys[i]=bits[i];a[i].z=p[i];a[i].v=v[i];a[i].t+=32;
    }
}
