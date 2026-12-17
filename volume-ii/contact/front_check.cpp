// A second implementation of the 9-per-column lemma. Independent
// bit columns, copy-on-fork recursion, unrestricted foreground layers
// through width 13. An attempt to enter column 13 fails the run.
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstdlib>
#include <deque>
#include <iostream>
#include <unordered_set>
#include <vector>

using namespace std;
using Word=uint64_t;
constexpr int cols=13, zero=32, side=16;
void must(bool ok){
    if(!ok){cerr<<"cross-check failed\n";exit(1);}
}
int pop(Word a){return __builtin_popcountll(a);}
int low(Word a){must(a!=0);return __builtin_ctzll(a);}
struct Map {
    Word seen[cols]={},black[cols]={};
    bool within()const{
        int n=0;
        for(int i=0;i<cols;i++){
            n+=pop(seen[i]);
            if(n>=9*(i+1))return false;
        }
        return true;
    }
};
struct Key {
    array<uint16_t,cols> used{},mark{};
    explicit Key(const Map& m){
        Word rows=0;
        for(auto v:m.seen)rows|=v;
        int h=low(rows)&~1;
        for(int k=0;k<cols;k++){
            must((m.seen[k]>>h)<(Word(1)<<side));
            used[k]=uint16_t(m.seen[k]>>h);mark[k]=uint16_t(m.black[k]>>h);
        }
    }
    bool operator==(const Key& b)const{return used==b.used&&mark==b.mark;}
    bool install(Map& m,int offset)const{
        must(offset>=0&&offset+side<=64);
        for(int i=0;i<cols;i++){
            Word b=Word(used[i])<<offset;
            if(b&m.seen[i])return false;
            m.seen[i]|=b;
            m.black[i]|=Word(mark[i])<<offset;
        }
        return m.within();
    }
    Word signature()const{
        Word r=42;
        for(int y=0;y<side;y++)for(int i=0;i<cols;i++)if((used[i]>>y)&1)
            r=r*1000003+256*y+2*i+((mark[i]>>y)&1);
        return r;
    }
};
struct Hasher{
    size_t operator()(const Key& b)const noexcept{
        Word x=13;
        for(int i=0;i<cols;i++)
            x=(x+Word(b.mark[i])+Word(b.used[i])*7631)*2971215073ULL;
        return size_t(x^(x>>31));
    }
};
struct Option{const Key* key;int row;};
unordered_set<Key,Hasher> catalogue[9];
vector<Option> hits[cols][2][9];
deque<const Key*> pending;
int target;
int deficit[cols]={};
int farthest;
Word nout,nodes;

void explore(Map a,int x=0,int y=zero,int vx=1,int vy=0,int time=0){
    while(x>=0){
        must(x<cols&&time<1024&&y>=0&&y<64);
        farthest=max(farthest,x);
        int seen=0;
        for(int i=0;i<cols;i++)seen+=pop(a.seen[i]);
        deficit[x]=max(deficit[x],9*x-seen);
        ++nodes;
        Word b=Word(1)<<y;
        if(!(a.seen[x]&b)){
            // A previously visited white square forces discovery just
            // like a black one. Including complete footprints is essential.
            int budget=target-pop(a.seen[0]);
            for(int d=2;d<target && d<=budget;d++){
                for(auto r:hits[x][y&1][d]){
                    Map child=a;
                    if(r.key->install(child,y-r.row))
                        explore(child,x,y,vx,vy,time);
                }
            }
            a.seen[x]|=b;
            if(pop(a.seen[0])>target||!a.within())return;
        }
        int h=vx;
        if(a.black[x]&b){vx=-vy;vy=h;}
        else{vx=vy;vy=-h;}
        a.black[x]^=b;
        x+=vx;y+=vy;time++;
    }
    if(pop(a.seen[0])==target){
        ++nout;
        auto sign=catalogue[target].emplace(a);
        if(sign.second)pending.push_back(&*sign.first);
    }
}
int main(){
    for(target=2;target<=8;target++){
        farthest=0;nodes=nout=0;
        explore(Map{});
        // Use a stack and remove by pointer. Rehashing an unordered_set
        // never invalidates references to the stored keys.
        while(!pending.empty()){
            const Key *w=pending.back();pending.pop_back();
            for(int y=0;y<side;y+=2)if((w->used[0]>>y)&1){
                Map a;
                must(w->install(a,zero-y));
                explore(a);
            }
        }
        Word sum=0;
        for(auto &w:catalogue[target]){
            sum+=w.signature();
            if(target<8)for(int i=0;i<cols;i++)for(int y=0;y<side;y++)
                if((w.used[i]>>y)&1)hits[i][y&1][target].push_back({&w,y});
        }
        cout<<target<<" states "<<catalogue[target].size()<<" returns "<<nout
            <<" nodes "<<nodes<<" reached "<<farthest<<" digest "<<sum<<endl;
    }
    cout<<"deficit";
    for(int d:deficit)cout<<' '<<d;
    cout<<endl<<"closed 9/1 guard 13"<<endl;
}
