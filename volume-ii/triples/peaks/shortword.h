// Optional independent bounds on lengths 5,6,7,8 among the discarded
// pure witnesses. A failed bound is written out for the exact replay.
#pragma once
#include <array>
#ifdef OCTET
#include <immintrin.h>
#endif
namespace shortword {
using namespace ant;
using Vec=std::array<int,4>;
constexpr Vec limits={23102,98346,194077,313990};
Vec highs{};
U tested=0,inspect=0,saved=0,work=0;
const Pilot* original=nullptr;
Vec base{};
int start=-1,last=0,n=0;
const int *way=nullptr;
const unsigned char *colors=nullptr;
inline void parent(const Pilot& p){
    original=&p;
    base[0]=-1;
}
template<class S> void context(const S& s){
    start=s.at;n=s.t;last=s.z;way=s.trail;
    colors=nullptr;
}
inline void context(const unsigned char *w,int e){
    colors=w;start=0;n=e;way=nullptr;
}
struct Look {
    unsigned bill[256]{};
    Look(){
        for(int k=5;k<=8;k++){
            bool ok[256]{};
            for(int i=0;i<104;i++){
                int u=0;
                for(int j=i;j<i+k;j++)u=2*u+W[j%104]-'0';
                ok[u]=true;
            }
            for(int i=0;i<256;i++)if(!ok[i&((1<<k)-1)])bill[i]|=1u<<(8*(k-5));
        }
    }
} look;
template<class At> Vec count(int length,const At& at){
    // Four eight-bit counters; clear before any carry. For the first
    // seven ends a zero padding may overcount but never undercounts.
    unsigned v=0;Vec res{};work+=length;
    for(int i=0;i<length;){
        int stop=std::min(length,i+240);
        unsigned acc=0;
        for(;i<stop;++i){
            v=2*v+at(i);
            acc+=look.bill[v&255u];
        }
        for(int j=0;j<4;j++)res[j]+=(acc>>(j*8))&255u;
    }
    return res;
}
#ifdef OCTET
#include "octet.h"
#endif
bool record(const Vec& bound){
    for(int j=0;j<4;j++)if(bound[j]>=limits[j])return false;
    for(int j=0;j<4;j++)highs[j]=std::max(highs[j],bound[j]);
    return true;
}
inline bool pass(int T,int hits){
    tested++;
    // hits = the total number of exterior/interior transitions, fixed
    // when the slab is copied. Each added interior run is a W factor.
    // 01010 is the only physical five-defect. It cannot overlap by 4.
    if((T+1)/2+4*hits<limits[0]&&T+7*hits<limits[1]){
        highs[0]=std::max(highs[0],(T+1)/2+4*hits);
        for(int j=1;j<4;j++)highs[j]=std::max(highs[j],T+7*hits);
        return true;
    }
    need(start>=0 && T>=start+n && n>0,"small context");
    Vec amt{};
    for(int j=0;j<4;j++)amt[j]=(4+j)*(hits+2);
    if(!colors){
        need(original && start<original->n && original->z[start]==way[0] && start>0,"pilot alignment");
        if(base[0]<0){
#ifdef OCTET
            base=many(original->n,original->w);
#else
            base=count(original->n,[](int i){return original->w[i]&1;});
#endif
        }
        for(int j=0;j<4;j++)amt[j]+=base[j];
        Vec coarse=amt;
        coarse[0]+=(n+1)/2;
        for(int j=1;j<4;j++)coarse[j]+=n;
        if(record(coarse))return true;
    }
    inspect++;
    Vec values;
#ifdef OCTET
    if(colors)need(start==0&&T==n,"word");
    values=many(n,colors);
#else
    if(colors){
        need(start==0&&T==n,"word");
        values=count(n,[](int i){return colors[i]&1;});
    }else{
        // At even absolute times the input direction is vertical.
        int prev=way[0]-original->z[start-1];
        values=count(n,[&](int j){
            int d=(j+1==n?last:way[j+1])-way[j];
            int b=((prev<0)!=(d<0))^((start+j)&1);
            prev=d;
            return b;
        });
    }
#endif
    for(int j=0;j<4;j++)amt[j]+=values[j];
    if(record(amt))return true;
    ++saved;return false;
}
inline void totals(){
    std::printf("short %llu %llu %llu %llu %d %d %d %d\n",tested,inspect,saved,work,
                highs[0],highs[1],highs[2],highs[3]);
}
}
