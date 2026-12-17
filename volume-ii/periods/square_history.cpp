// Check the eight-visit statement in SQUARE-HISTORY.md. C++17.
// A local history is never identified with another having the same four
// words. The times belonging to all individual ports are kept until the
// last test. A square can only be accepted if contracting its internal
// actual steps leaves an acyclic ordering of blocks.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <set>
#include <string>
#include <vector>
using namespace std;

constexpr int K = 8;
struct Tile {
    // L,R,B,T refer to (i-1,i+1,d-1,d+1).
    array<string,4> edge{};
    array<array<int, 2*K>,4> port{};
    array<int,4> length{};
    int k=0, c=0;
    void add(int side) { port[side][length[side]++]=k; }
};
vector<Tile> tiles;

// At a vertex, low marks an unpaired lower W, high an unpaired
// upper E, and must_return an immediately reversing W.
void extend(Tile a, bool low, bool high, bool must_return) {
    if (!low && !high && !must_return) tiles.push_back(a);
    if (a.k==K) return;
    for (char in : string("ABT")) {
        if (in=='B' && high) continue;
        if (must_return && in!='B') continue;
        bool east = (in=='A') != (a.k%2!=0);
        for(char out : string(east?"E":"WD")) {
            if(out=='W' && (in=='B'||low)) continue;
            bool new_high = in=='A'?high:in=='B';
            bool new_low = out=='E'?low:out=='W';
            for(int mark=0;mark<=int(out=='W' && !new_high);++mark)
            for(int plus=0;plus<=int(in=='T' && !east && !mark);++plus) {
                Tile z=a;
                z.add(in=='A'?0:in=='B'?1:3);
                z.add(out=='E'?0:out=='W'?1:2);
                if(in=='A' && out=='E') { z.edge[0]+='C'; ++z.c; }
                else if(in=='A') z.edge[0]+='W';
                else if(out=='E') z.edge[0]+='E';
                if(out=='W') z.edge[1]+=mark?'C':'W';
                else if(in=='B' && !must_return) z.edge[1]+='E';
                if(out=='D') {
                    bool positive = in=='A'||must_return;
                    z.edge[2]+=positive?(low?'W':'E'):(low?'w':'e');
                }
                if(in=='T') z.edge[3]+=plus?(high?'E':'W'):(high?'e':'w');
                ++z.k;
                extend(z,new_low,new_high,mark);
            }
        }
    }
}

void single_round() {
    array<set<string>,4> words;
    for(auto& a:tiles) for(int q=0;q<4;++q) words[q].insert(a.edge[q]);
    vector<Tile> good;
    for(auto& a:tiles) {
        bool ok=true;
        for(int q=0;q<4;++q) if (!words[q^1].count(a.edge[q])) ok=false;
        if(ok)good.push_back(a);
    }
    tiles.swap(good);
}

struct Pair {int a,b;};
vector<Pair> pairs(int axis) {
    vector<Pair> p;
    for(int i=0;i<int(tiles.size());++i)
        for(int j=0;j<int(tiles.size());++j)
            if(tiles[i].edge[axis+1]==tiles[j].edge[axis])p.push_back({i,j});
    return p;
}

void two_vertical_rounds() {
    vector<Pair> v=pairs(2);
    cout<<"vertical pair counts "<<v.size();
    for(int round=0;round<2;++round) {
        vector<bool> first(tiles.size()),last(tiles.size());
        set<pair<string,string>> left,right;
        for(auto [a,b]:v) {
            first[a]=last[b]=true;
            left.emplace(tiles[a].edge[0],tiles[b].edge[0]);
            right.emplace(tiles[a].edge[1],tiles[b].edge[1]);
        }
        vector<Pair> ok;
        for(auto p:v) {
            if(!first[p.b]||!last[p.a])continue;
            auto& a=tiles[p.a]; auto& b=tiles[p.b];
            if(!left.count({a.edge[1],b.edge[1]})||!right.count({a.edge[0],b.edge[0]}))continue;
            ok.push_back(p);
        }
        v.swap(ok);
        cout<<" "<<v.size();
    }
    vector<bool> used(tiles.size());
    for(auto p:v)used[p.a]=true;
    vector<Tile> good;
    for(size_t i=0;i<used.size();++i)if(used[i])good.push_back(tiles[i]);
    tiles.swap(good);
    cout<<" retained lower tiles "<<tiles.size()<<"\n";
}

struct Blocks {
    int root[4*K];
    int find(int x){while(root[x]!=x)x=root[x];return x;}
    void merge(const Tile &a,int i,const Tile &b,int j,int d){
        if(a.length[d]!=b.length[d^1])throw 1;
        for(int l=0;l<a.length[d];++l)
            root[find(i*K+a.port[d][l])]=find(j*K+b.port[d^1][l]);
    }
    bool acyclic(const Tile &a,const Tile &b,const Tile &c,const Tile &d){
        for(int i=0;i<4*K;i++)root[i]=i;
        merge(a,0,b,1,1);merge(c,2,d,3,1);
        merge(a,0,c,2,3);merge(b,1,d,3,3);
        uint32_t out[4*K]={},left=0;
        int deg[4*K]={};
        int pos=0;
        for(int len:{a.k,b.k,c.k,d.k}){
            int before=-1;
            for(int j=0;j<len;++j){
                int q=find(pos+j);
                uint32_t bit=uint32_t(1)<<q;
                left|=bit;
                if(before>=0 && before!=q && !(out[before]&bit)) {
                    out[before]|=bit; ++deg[q];
                }
                before=q;
            }
            pos+=K;
        }
        uint32_t ready=0;
        for(uint32_t y=left;y;y&=y-1)if(!deg[__builtin_ctz(y)])ready|=y&-y;
        while(ready){
            int j=__builtin_ctz(ready);
            left&=~(uint32_t(1)<<j);ready&=ready-1;
            for(uint32_t y=out[j];y;y&=y-1)if(--deg[__builtin_ctz(y)]==0)ready|=y&-y;
        }
        return !left;
    }
};

struct Square {int bottom,top,left,right;};
int main(){
    static_assert(4*K<=32);
    extend(Tile{},false,false,false);
    cout<<"tiles "<<tiles.size();
    for(int j=0;j<2;++j){single_round();cout<<" "<<tiles.size();}
    cout<<"\n";
    two_vertical_rounds();
    int n=tiles.size();
    auto X=pairs(0),Y=pairs(2);
    vector<int> hindex(n*n,-1);
    for(size_t i=0;i<X.size();++i)hindex[X[i].a*n+X[i].b]=int(i);
    vector<vector<int>> up(n);
    for(size_t j=0;j<Y.size();++j)up[Y[j].a].push_back(int(j));
    vector<Square> squares;
    uint64_t examined=0;
    for(int i=0;i<int(X.size());++i) {
        auto [a,b]=X[i];
        for(int l:up[a])for(int r:up[b]) {
            int c=Y[l].b,d=Y[r].b,j=hindex[c*n+d];
            if(j<0)continue;
            ++examined;
            Blocks s;
            if(s.acyclic(tiles[a],tiles[b],tiles[c],tiles[d]))
                squares.push_back({i,j,l,r});
        }
    }
    cout<<"square candidates "<<examined<<" acyclic "<<squares.size()<<"\n";
    vector<bool> x(X.size(),true),y(Y.size(),true);
    for(int round=1;round<=8;++round){
        vector<bool> top(X.size()),bot(X.size()),lef(Y.size()),rig(Y.size());
        int count=0;
        for(auto [b,t,l,r]:squares) {
            if(x[b]&&x[t]&&y[l]&&y[r]) {
                ++count;
                bot[b]=top[t]=lef[l]=rig[r]=true;
            }
        }
        set<int> center;
        int hx=0,vy=0;
        for(int i=0;i<int(X.size());++i)if((x[i]=top[i]&&bot[i])){
            center.insert(X[i].a);++hx;
        }
        for(int i=0;i<int(Y.size());++i)if((y[i]=lef[i]&&rig[i]))++vy;
        int mixed=0,unequal=0;
        for(int i:center) {
            if(tiles[i].c)++mixed;
            if(tiles[i].edge[0]!=tiles[i].edge[1])++unequal;
        }
        cout<<"pass "<<round<<" squares "<<count<<" H "<<hx<<" V "<<vy
            <<" center "<<center.size()<<" mixed "<<mixed<<" unequal "<<unequal<<"\n";
        if(round==8&&(mixed||unequal||center.empty()))return 1;
    }
}
