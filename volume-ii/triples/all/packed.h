// For lane parity use -1 if the ant has a positive coordinate step.
// The upper 32 bits of a 64-bit shift-xor register collect the
// successive suffix parities of a block. Complement the input on
// odd substeps: the reference direction E,S,W,N changes sign
// exactly on those steps. After 32 steps the lower half still
// consists entirely of copies of the current sign.
// Only the eight possible keys matter. A tag mismatch cannot match
// check() and returns 0 (not one of those keys).
struct Recognition { unsigned state,key; };
Recognition code[256];
void encode(){
    for(int j=0;j<8;j++){
        unsigned k=probe[j][0].key,z=0;
        for(int s=0;s<32;s++){
            unsigned c=((k>>(31-s))^(unsigned)s)&1;
            z=(z>>1)^(0u-c);
        }
        need(k && !code[z>>24].key,"packed tag");
        code[z>>24]={z,k};
    }
}
template<int S> inline __attribute__((always_inline)) void packed4(U* p, U* v,int** out){
    constexpr int stride=(S&1)?WID:1;
    #pragma GCC unroll 16
    for(int i=0;i<N;i++){
        U u=p[i];
        int b=ink[i][u];
        ink[i][u]=static_cast<signed char>(~b);
        out[i][S]=int(u);
        v[i]=(v[i]>>1)^U((S&1)?~b:b);
        p[i]=u-stride+(v[i]&U(2*stride));
    }
    if constexpr(S%4!=3)packed4<S+1>(p,v,out);
}
inline __attribute__((noinline)) void block(Slot *a,unsigned* keys){
    static_assert(step==32 && sizeof(U)==8 && sizeof(unsigned)==4);
    static const bool ready=(encode(),true); (void)ready;
    U p[N],v[N];int* out[N];
    #pragma GCC unroll 16
    for(int i=0;i<N;i++){
        // A retired lane visits only the dedicated 66-row pad.
        p[i]=a[i].at<0?COUNT+32*WID+R:unsigned(a[i].z);v[i]=~U(a[i].v);out[i]=history[i]+a[i].t;
    }
    for(int j=0;j<32;j+=4){
        packed4<0>(p,v,out);for(auto& o:out)o+=4;
    }
    #pragma GCC unroll 16
    for(int i=0;i<N;i++){
        unsigned z=unsigned(v[i]>>32);
        auto& r=code[z>>24];
        keys[i]=z==r.state?r.key:0;
        a[i].z=int(p[i]);a[i].v=-int(~v[i]&1u);a[i].t+=32;
    }
}
