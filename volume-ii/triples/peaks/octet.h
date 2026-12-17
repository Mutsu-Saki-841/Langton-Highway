// Optional exact implementation of count(). Input bits little-endian
// within each byte. The lookup carries the previous seven bits.
struct Pack {
    unsigned charge[32768]{};
    Pack(){
        for(unsigned v=0;v<32768;v++){
            unsigned y=0;
            for(int i=0;i<15;i++){
                y=(2*y+((v>>i)&1u))&255u;
                if(i>=7)charge[v]+=look.bill[y];
            }
        }
    }
} pack;
inline Vec many(int length,const unsigned char* c){
    unsigned v=0,acc=0;
    Vec res{};work+=length;
    int i=0;
    auto absorb=[&](unsigned u){
        for(int k=0;k<32;k+=8){
            v=(v>>8)+(((u>>k)&255u)<<7);
            acc+=pack.charge[v];
        }
    };
    auto flush=[&](){
        for(int r=0;r<4;r++)res[r]+=(acc>>(8*r))&255u;
        acc=0;
    };
    // For the path variant, step j ends at way[j+1] except at the
    // final step. Save a whole 32-bit sign vector before taking XORs.
    unsigned incoming=c?0:unsigned(way[0]<original->z[start-1]);
    constexpr unsigned signs=0xaaaaaaaau;
    int bulk=length-(c?0:1);
    for(;i+32<=bulk;i+=32){
        if(c){
            __m256i raw=_mm256_loadu_si256((const __m256i*)(c+i));
            absorb(unsigned(_mm256_movemask_epi8(_mm256_slli_epi16(raw,7))));
        }else{
            unsigned m=0;
            #pragma GCC unroll 4
            for(int k=0;k<32;k+=8){
                __m256i p=_mm256_loadu_si256((const __m256i*)(way+i+k));
                __m256i q=_mm256_loadu_si256((const __m256i*)(way+i+k+1));
                unsigned b=unsigned(_mm256_movemask_ps(_mm256_castsi256_ps(_mm256_cmpgt_epi32(p,q))));
                m|=b<<k;
            }
            absorb(m^(m<<1)^incoming^((start&1)?~signs:signs));
            incoming=m>>31;
        }
        if((i&127)==96)flush();
    }
    flush();
    unsigned last7=0;
    for(int k=8;k<15;k++)last7=2*last7+((v>>k)&1u);
    for(;i<length;i++){
        unsigned bit;
        if(c)bit=c[i]&1;
        else{
            unsigned out=unsigned(way[i]>(i+1<length?way[i+1]:last));
            bit=out^incoming^((start+i)&1);
            incoming=out;
        }
        last7=(2*last7+bit)&255u;
        acc+=look.bill[last7];
    }
    flush();return res;
}
