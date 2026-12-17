// Independent forward Cartesian dynamics and backward recognition of W factors.
// This file does not use the phase tables or the simulator of the chart writer.
#pragma once
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstring>
#include <iostream>
#include <map>
#include <set>
#include <stdexcept>
#include <string>
#include <unordered_set>
#include <vector>

namespace direct {
using namespace std;
using Count = uint64_t;
using Vec = array<int,3>;
using Values = array<int,19>;  // lengths 5..21, 46, 140
using Runs = vector<int>;
inline void require(bool ok,const char* why) { if(!ok) throw runtime_error(why); }
struct Site {
    int x=0,y=0;
    int height(int j) const { return (j&1?-x:x)+(j&2?-y:y); }
};
using Seeds = array<Site,3>;
struct Stats {
    Count leaves=0,p=0,q=0,a=0,steps=0,axes=0,qAxes=0,aAxes=0,zero=0;
    Count words=0,rings=0,fallback=0,peakE=0,peakK=0,peakR=0;
};
struct Readout {
    Values defects{};
    Runs runs; // lengths >25 of the finite runs of good 21-starts
};
struct FactorTable {
    // State is the longest prefix, capped at 21, in the cyclic dictionary.
    // On prepending a bit, the old state suffices: removing the first bit
    // of any legal word leaves a legal word.
    struct Edge { uint16_t next,length; };
    vector<array<Edge,2>> edge;
    void init(const string& period) {
        string twice=period+period;
        map<string,int> id{{"",0}};
        for(int n=1;n<=21;n++) {
            int before=int(id.size());
            for(int j=0;j<104;j++)id.emplace(twice.substr(j,n),int(id.size()));
            if(n==20)require(int(id.size())-before==104,"ambiguous phase");
        }
        edge.resize(id.size());
        for(const auto& [u,i]:id)for(int bit=0;bit<=1;bit++) {
            string z=char(bit)+u;
            while(!id.count(z))z.pop_back();
            edge[i][bit]={uint16_t(id.at(z)),uint16_t(z.size())};
        }
    }
    Readout count(const string& w,int n,bool cyclic=false) const {
        // w contains at least 20 letters following the n tested starts.
        require(n>=0 && w.size()>=size_t(n)+20,"missing right context");
        Readout out;
        int hist[22]{},len=0,join=0;
        bool seam=cyclic;
        auto flush=[&](){
            if(len>25)out.runs.push_back(len);
            len=0;
        };
        unsigned state=0;
        for(int j=n+19;j>=n;j--)state=edge[state][unsigned(w[j])].next;
        for(int j=n-1;j>=0;j--) {
            Edge e=edge[state][unsigned(w[j])];
            state=e.next;
            if(e.length==21)++len;
            else {
                ++hist[e.length];
                if(seam){join=len;len=0;seam=false;}
                else if(len)flush();
            }
        }
        require(!seam,"standard word in the nonstandard ring list");
        len+=join;
        flush();
        int sum=0;
        for(int j=0;j<=20;j++){
            sum+=hist[j];
            if(j>=4)out.defects[j-4]=sum;
        }
        sort(out.runs.begin(),out.runs.end());
        out.defects[17]=out.defects[18]=n;
        for(int h:out.runs) {
            out.defects[17]-=h-25;
            out.defects[18]-=max(0,h-119);
        }
        return out;
    }
};
// Per-orbit generation labels. A dense-board excursion restarts the orbit
// from the three original sites on the coordinate-set implementation.
struct Outside {};
struct Square {
    static constexpr int H=2049,Side=2*H+1;
    uint16_t field[Side*Side]{};
    uint16_t tag=0;
    void begin() {
        if(!++tag){memset(field,0,sizeof field);tag=1;}
    }
    void reserve(Site p,int distance) const {
        if(abs(p.x)+distance>H||abs(p.y)+distance>H)throw Outside{};
    }
    int flip(Site p) {
        auto& cell=field[(p.y+H)*Side+(p.x+H)];
        int black=(cell==tag);
        cell=black?0:tag;
        return black;
    }
};
struct Plane {
    unordered_set<uint64_t> ink;
    void begin(){ink.clear();}
    void reserve(Site,int) const {}
    int flip(Site p){
        auto [i,white]=ink.insert((uint64_t(uint32_t(p.x))<<32)|uint32_t(p.y));
        if(!white)ink.erase(i);
        return !white;
    }
};
static Square square;
static string highway, twiceHighway, pathword;
static FactorTable dictionary;
template<class Board> struct Ant {
    Board& board;
    Site p{};
    int neg=0; // sign of the incoming component, initially north (+y)
    template<bool horizontal> int move(){
        int b=board.flip(p);
        // Arrival on the vertical axis gives a horizontal step: white
        // preserves the sign. On the other axis white changes the sign.
        neg^=b^int(!horizontal);
        if constexpr(horizontal)p.x+=1-2*neg;
        else p.y+=1-2*neg;
        return b;
    }
};
template<class Board>
void execute(Board& board,const Seeds& sites,int mass,int E,Stats& st,bool initial=false) {
    require(0<=E&&E<=4000000,"entry outside checker bound");
    board.begin();
    Ant<Board> a{board};
    int old[4]{};
    auto observe=[&](Site p,int allowance){
        for(int j=0;j<4;j++)old[j]=max(old[j],p.height(j)+allowance);
    };
    for(int i=0;i<mass;i++) {
        Site p=sites[i];
        board.reserve(p,0);
        require(!board.flip(p),"repeated seed");
        observe(p,0);
    }
    // A move changes each of the four diagonal heights by exactly one.
    // Sampling every 32 moves with this allowance bounds all earlier reads.
    pathword.resize(size_t(E)+104);
    char* s=pathword.data();
    int n=0;
    while(n+32<=E) {
        board.reserve(a.p,32);
        observe(a.p,31);
        for(int j=0;j<32;j+=2) {
            s[n+j]=char(a.template move<true>());
            s[n+j+1]=char(a.template move<false>());
        }
        n+=32;
    }
    board.reserve(a.p,32);
    observe(a.p,31);
    for(;n<E;n++)s[n]=char(n%2?a.template move<false>():a.template move<true>());
    Site start=a.p;int incoming=a.neg;
    Site trace[104];
    board.reserve(a.p,104);
    for(int j=0;j<104;j++){
        trace[j]=a.p;
        s[E+j]=char((E+j)%2?a.template move<false>():a.template move<true>());
    }
    if(initial){highway=pathword.substr(E);twiceHighway=highway+highway;}
    require(twiceHighway.find(pathword.data()+E,0,104)<104,"predicted suffix is not W");
    require(!E||s[E-1]!=s[E+103],"earlier entry exists");
    int dx=a.p.x-start.x,dy=a.p.y-start.y;
    require(abs(dx)==2&&abs(dy)==2&&a.neg==incoming,"wrong displacement or turn");
    int axis=(dx<0)+2*(dy<0),lo=start.height(axis),hi=lo;
    for(Site v:trace) {
        lo=min(lo,v.height(axis));hi=max(hi,v.height(axis));
    }
    // In period K, no prehistory or seed is in reach. All potentially
    // relevant preceding periods are present by then. Execute through K.
    int K=max((hi-lo)/4,old[axis]<lo?0:1+(old[axis]-lo)/4);
    require(K<=1000000&&lo+4*K>old[axis]&&lo+4*(K+1)>hi,"tail separation bound");
    for(int k=1;k<=K;k++){
        board.reserve(a.p,104);
        for(int j=0;j<104;j++){
            int b=(E+j)%2?a.template move<false>():a.template move<true>();
            require(b==s[E+j],"permanent suffix contradicted");
        }
    }
    st.steps+=E+104*(K+1);
    st.peakE=max(st.peakE,Count(E));
    st.peakK=max(st.peakK,Count(K));
}
inline void setup() {
    Stats unused;
    execute(square,Seeds{},0,9977,unused,true);
    dictionary.init(highway);
}
inline void physical(const Seeds& sites,int E,Stats& st) {
    for(Site p:sites)st.peakR=max(st.peakR,Count(max(abs(p.x),abs(p.y))));
    try { execute(square,sites,3,E,st); }
    catch(const Outside&) { ++st.fallback; Plane fresh;execute(fresh,sites,3,E,st); }
}
} // namespace direct