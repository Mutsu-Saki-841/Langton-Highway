// Optional second pass. Collect the only leaves that can reach the
// outstanding inverse-problem progressions, and those with large slopes.
// This file does not participate in finding an expansion certificate.
#pragma once
#include <algorithm>
#include <array>
#include <vector>
#include <string>
#include <tuple>
#ifdef EXTRA
#include "../peaks/filter.h"
#endif
#ifdef SMALLR
#include "../peaks/shortword.h"
#endif
namespace ledger {
using namespace ant;
constexpr int threshold=381637,rmax=1411,fast=860;
#ifdef LEDGER_ALL
constexpr bool logall=true;
#else
constexpr bool logall=false;
#endif
U ordinary=0,ordinary_high=0,boxes=0,kept=0,mixed=0,rapid=0,cycles=0,clean=0;
int high0=0,high1=0,high2=0;
void stat(){
#ifdef SMALLR
    shortword::totals();
#endif
#ifdef EXTRA
    smallbox::totals();
#endif
    std::printf("bank %llu %llu %llu %llu %llu %llu %llu %llu %d %d %d\n",
        ordinary,ordinary_high,boxes,kept,mixed,rapid,cycles,clean,high0,high1,high2);
}
inline void one(int e,int p,int q,int z){
    ++ordinary;
    if(e>=threshold||logall){
        ++ordinary_high;
        std::printf("K %d 0 -1 %d %d %d %d %d %d\n",e,X(p),Y(p),X(q),Y(q),X(z),Y(z));
    }else{
        high0=std::max(high0,e);
#ifdef SMALLR
        if(!shortword::pass(e,0))
            std::printf("S %d 0 -1 %d %d %d %d %d %d\n",e,X(p),Y(p),X(q),Y(q),X(z),Y(z));
#endif
#ifdef EXTRA
        smallbox::one(e,p,q,z);
#endif
    }
}
struct Slab{int a,mask,b,len;}; // b measured on the positive, unsigned axis
struct Cut{
    int tick,mate,change; // crossing time, matched time, displacement
    bool operator<(const Cut& x)const{return tick<x.tick;}
};
struct Log{
    std::vector<Cut> v;
    std::vector<unsigned char> used;
    std::string w;
    int upper=0,hits=0;
    bool nonstd=false;
    Log(){v.reserve(64);used.reserve(32);w.reserve(512);}
    void begin(int e){upper=e;hits=0;nonstd=false;}
    void pair(int left,int right){
        v.push_back({left,right,-1});v.push_back({right,left,1});
    }
    bool pure()const{
        if(w.size()%104)return false;
        static const std::string twice=std::string(W)+W;
        auto j=twice.find(w.data(),0,104);
        if(j==std::string::npos)return false;
        for(int i=104;i<int(w.size());i++)if(w[i]!=w[i-104])return false;
        return true;
    }
    // Edges alternate between entry and exit. Crossing an exit in the
    // cyclic slab sends us to the entry on its paired edge.
    template<class At> void seal(int exposure,const At& position){
        hits+=int(v.size());std::sort(v.begin(),v.end());int n=int(v.size()),count=0;
        need(!(n&1),"odd rim");used.assign(n/2,0);
        for(int i=0;i<n;i+=2)if(!used[i/2]){
            int j=i,height=0,lo=0,hi=0;w.clear();
            do{
                need(0<=j&&j<n&&!(j&1)&&!used[j/2],"rim permutation");
                used[j/2]=1;
                int l=v[j].tick,r=v[j+1].tick;
                need(l>0&&l<r,"slab segment");
                lo=std::min(lo,height);hi=std::max(hi,height);
                int p=position(l-1),q=position(l);
                for(int t=l;t<r;t++){
                    int u=position(t+1);
                    int d=q-p,g=u-q;
                    int white=d==1?-WID:d==-1?WID:d==WID?1:-1;
                    need((std::abs(d)==1||std::abs(d)==WID)&&std::abs(g)==std::abs(white),"turn");
                    w+=char('0'+(g!=white));
                    p=q;q=u;
                }
                int mate=v[j+1].mate;
                height+=v[j+1].change;
                j=int(std::lower_bound(v.begin(),v.end(),Cut{mate,0,0})-v.begin());
                need(j<n&&v[j].tick==mate,"paired crossing");
            }while(j!=i);
            need(std::abs(height)==1,"winding");
            cycles++;count+=int(w.size());
            if(!pure())nonstd=true;
            else{
                clean++;
                // n copies contain at least n-(hi-lo) consecutive rounds.
                upper+=(hi-lo-1)*int(w.size())+rmax-1;
            }
        }
        need(count==exposure,"slab duration");v.clear();
    }
    void end(int e,int d,int order,const int* sites,const Slab* s){
        boxes++;mixed+=nonstd;
        // LP on at most three 0/1 columns. Include 1/2+1/2+1/2 when
        // feasible. The integer subfamilies have disjoint masks.
        int twice=0;
        for(int z=1;z<(1<<d);z++){
            int seen=0,t=0;bool ok=true;
            for(int j=0;j<d;j++)if(z>>j&1){
                ok&=(seen&s[j].mask)==0;seen|=s[j].mask;t+=s[j].len;
            }
            if(ok)twice=std::max(twice,2*t);
        }
        if(d==3&&!(s[0].mask&s[1].mask&s[2].mask))
            twice=std::max(twice,s[0].len+s[1].len+s[2].len);
        rapid+=twice>=2*fast;
        if(logall||nonstd||upper>=threshold||twice>=2*fast){
            kept++;
            std::printf("K %d %d %d",e,d,order);
            for(int j=0;j<3;j++)std::printf(" %d %d",X(sites[j]),Y(sites[j]));
            for(int j=0;j<d;j++)std::printf(" %d %d %d 1 %d",s[j].a,s[j].mask,s[j].b,s[j].len);
            std::printf("\n");
        }else{
            high1=std::max(high1,upper);
#ifdef SMALLR
            if(!shortword::pass(e,hits)){
                std::printf("S %d %d %d",e,d,order);
                for(int j=0;j<3;j++)std::printf(" %d %d",X(sites[j]),Y(sites[j]));
                for(int j=0;j<d;j++)std::printf(" %d %d %d 1 %d",s[j].a,s[j].mask,s[j].b,s[j].len);
                std::printf("\n");
            }
#endif
            high2=std::max(high2,twice);
#ifdef EXTRA
            smallbox::alternative(e,d,order,sites,s,twice);
#endif
        }
    }
} ledger;
}
