// Prefix-bounded white half-strip. A connected component charged >=8 cannot
// meet a new disjoint returned component under a column-zero budget of 9.
// This lets us process both last layers in a single search, with a bounded
// cache. Evicting entries repeats work; no collision ever certifies equality.
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstring>
#include <iostream>
#include <unordered_set>
#include <vector>
#include <cstdlib>
using namespace std;
using U=uint64_t;
using Row=uint32_t;
#ifndef WIDTH
#define WIDTH 24
#endif
#ifndef BITS
#define BITS 21
#endif
constexpr int W=WIDTH,offset=32,split=8,limit=9;
constexpr unsigned bucket=1u<<BITS;
struct Board { U used[W]{},black[W]{}; };
struct Col { Row used,black; };
struct Key {
    Col p[W]{};
    bool operator==(const Key& b)const {return !memcmp(p,b.p,sizeof(p));}
};
U hashkey(const Key&k){
    U s=71;
    for(int x=0;x<W&&k.p[x].used;x++)
        s=(s^(U(k.p[x].used)*3733733737ULL+k.p[x].black))*0x94d049bb133111ebULL;
    return s^(s>>31);
}
struct Hash {size_t operator()(const Key&k)const{return hashkey(k);}};
struct Old{const Key*p;int row;};
vector<Old> touch[split][W][2];
unordered_set<Key,Hash> lower[split];
Key* cache;
vector<Key> stack_;
bool draining=false;
void drain();
int level,cap[W],reach,span,high,norm;
U nodes,returns,hits,loads,worklimit=300000000;
int deficit[W];
void check(bool ok,const char* msg){
    if(!ok){cerr<<"OPEN "<<msg<<" level "<<level<<" reach "<<reach
                  <<" nodes "<<nodes<<" loads "<<loads<<" stack "<<stack_.size()<<endl;exit(2);}
}
inline int count(U x){return __builtin_popcountll(x);}
inline bool fits(const Board&b){
    if(count(b.used[0])>level)return false;
    int n=0;
    for(int x=0;x<W;x++){
        n+=count(b.used[x]);
        if(n>cap[x])return false;
    }
    return true;
}
inline bool join(Board&b,const Key&k,int shift){
    // Check offsets by occupied cells, not by padded width.
    for(int i=0;i<W;i++){
        U a=k.p[i].used,c=k.p[i].black;
        if(!a)continue;
        if(shift>=0){
            check(shift<64 && __builtin_clzll(a)>=shift,"upper join");
            c<<=shift;a<<=shift;
        }else{
            check(shift>-64 && __builtin_ctzll(a)>=-shift,"lower join");
            c>>=-shift;a>>=-shift;
        }
        if(a&b.used[i])return false;
        b.used[i]|=a;b.black[i]|=c;
    }
    return fits(b);
}
void put(const Board&b){
    ++returns;
    U all=0;for(auto u:b.used)all|=u;
    check(all,"empty");
    int shift=__builtin_ctzll(all)&~1;
    int size=64-__builtin_clzll(all)-shift;
    check(size<=32,"encoding");
    span=max(span,size);
    Key k;
    for(int x=0;x<W;x++)k.p[x]={Row(b.used[x]>>shift),Row(b.black[x]>>shift)};
    if(level<split){
        auto e=lower[level].insert(k);
        if(!e.second)return;
    }else{
        auto&slot=cache[hashkey(k)&(bucket-1)];
        if(slot==k){++hits;return;}
        slot=k;
    }
    stack_.push_back(k);
    ++loads;
    check(loads<=worklimit && stack_.size()<1100000,"test budget");
    if(level==limit && !draining && stack_.size()>=8192)drain();
    if(!(loads%50000000))cout<<"progress "<<loads<<" nodes "<<nodes<<" reach "<<reach<<endl;
}
void advance(Board b,int x=0,int y=offset,int dx=1,int dy=0,int t=0){
    int n=0;for(auto z:b.used)n+=count(z);
    while(x>=0){
        check(t<8192 && 0<=y&&y<64,"walk");
        reach=max(reach,x);
        check(x<W,"width");
        ++nodes;
        deficit[x]=max(deficit[x],9*x-n);
        U bit=U(1)<<y;
        if(!(b.used[x]&bit)){
            int available=level-count(b.used[0]);
            for(int d=2;d<=available&&d<split&&d<level;d++){
                for(auto e:touch[d][x][y&1]){
                    Board c=b;
                    if(join(c,*e.p,y-e.row))advance(c,x,y,dx,dy,t);
                }
            }
            if(!x&&!available)return;
            b.used[x]|=bit;
            ++n;
            // When 9*(i+1)>=n no prefix reaching i can violate the rule.
            int rest=n;
            for(int i=W-1;i>x;i--){
                rest-=count(b.used[i]);
                if(rest>cap[i-1])return;
            }
            if(n>cap[W-1])return;
        }
        int old=dx;
        if(b.black[x]&bit){dx=-dy;dy=old;}
        else{dx=dy;dy=-old;}
        b.black[x]^=bit;
        x+=dx;y+=dy;++t;
        high=max(high,t);
    }
    int k=count(b.used[0]);
    if(k==level || (level==limit && k>=split))put(b);
}
void drain(){
    draining=true;
    while(!stack_.empty()){
        Key w=stack_.back();stack_.pop_back();
        U starts=w.p[0].used;
        if(count(w.p[0].used)<level)starts|=U(w.p[0].used)<<1;
        starts&=0x5555555555555555ULL;
        Board a;
        check(join(a,w,16),"loading");
        while(starts){
            int j=__builtin_ctzll(starts);starts&=starts-1;
            advance(a,0,16+j);
        }
    }
    draining=false;
}
void layer(int k){
    level=k;reach=span=high=0;nodes=returns=hits=loads=0;
    advance({});drain();
    cout<<"level "<<level<<" loaded "<<loads<<" returns "<<returns<<" hits "<<hits<<" nodes "<<nodes
        <<" reach "<<reach<<" span "<<span<<" length "<<high<<endl;
    if(k<split){
        // If a cost-seven block is hit first at x>0, the partial history
        // before this visit already costs at least three in column 0:
        // the first two new white visits alone force west exit. Impossible.
        int edges=k==7?1:W;
        for(const auto &v:lower[k])for(int x=0;x<edges;x++){
            for(U z=v.p[x].used;z;z&=z-1){
                int j=__builtin_ctzll(z);
                touch[k][x][j&1].push_back({&v,j});
            }
        }
    }
}
int main(int argc,char**argv){
    norm=argc>1?atoi(argv[1]):0;
    if(argc>2)worklimit=strtoull(argv[2],nullptr,10);
    check(0<=norm&&norm<=W,"parameter");
    for(int i=0;i<W;i++)cap[i]=9*(i+1)+(norm?i/norm:0);
    for(int k=2;k<split;k++)layer(k);
    cache=new Key[bucket];
    layer(limit);
    delete[] cache;
    cout<<"deficit";
    for(int i=0;i<=reach;i++)cout<<" "<<deficit[i];
    cout<<endl<<"closed "<<norm<<" width "<<W<<endl;
}
