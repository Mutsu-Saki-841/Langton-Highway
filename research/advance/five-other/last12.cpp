/*
   The two remaining width-12 profiles after width12.cpp. C++17.
   A state is a pair of exact half-board bit patterns. Intern the halves
   independently. A sparse matrix of bits stores exactly the pairs seen.
   No solver, file input or probabilistic duplicate test is used.
*/
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <memory>
#include <stdexcept>
#include <string>
#include <vector>
using namespace std;
using U=uint64_t;
constexpr int L=16, H=12;
constexpr int df[]={1,1,-1,-1}, dd[]={-1,1,1,-1};
const string W="10110000110110000110000110100001011110000100100001111010000100001111010000101100111100110000110010110110";
const string VFIELD="0000003112221", BLANK=string(13,'0');

struct HalfMap {
    struct Slot{U bits=0; uint32_t id=0;};
    vector<Slot> a;
    uint32_t size=0;
    HalfMap(): a(256) {}
    size_t find(U x) const {
        U z=(x^(x>>30))*0xbf58476d1ce4e5b9ULL;
        z=(z^(z>>27))*0x94d049bb133111ebULL;
        size_t m=a.size()-1,i=size_t(z^(z>>31))&m;
        while(a[i].id && a[i].bits!=x) i=(i+1)&m;
        return i;
    }
    uint32_t intern(U x) {
        if(size*4ULL>=a.size()*3ULL) {
            if(a.size()>=(1ULL<<23)) throw runtime_error("half-map guard");
            vector<Slot> prev;
            prev.swap(a);a.resize(2*prev.size());
            for(auto z:prev) if(z.id)a[find(z.bits)]=z;
        }
        auto& z=a[find(x)];
        if(!z.id){z.bits=x;z.id=++size;}
        return z.id-1;
    }
};

struct Board {
    // Left half d=0..5, right half d=6..12. Each row uses up to four
    // bits per half. Only one parity of d exists on each row.
    U u[2]{};
    uint32_t id[2]{};
};

struct Table {
    using Tile=array<U,64>;
    HalfMap half[2];
    vector<vector<unique_ptr<Tile>>> slots;
    U total=0, tiles=0;
    bool insert(Board& z,const Board* prev=nullptr) {
        for(int k=0;k<2;++k)
            z.id[k]=(prev && prev->u[k]==z.u[k])?prev->id[k]:half[k].intern(z.u[k]);
        uint32_t i=z.id[0], j=z.id[1];
        size_t a=i/64,b=j/64;
        if(slots.size()<=a)slots.resize(a+1);
        auto& row=slots[a];
        if(row.size()<=b)row.resize(b+1);
        if(!row[b]) {
            if(++tiles>3000000)throw runtime_error("tile guard");
            row[b]=make_unique<Tile>();
        }
        auto& q=(*row[b])[i%64];U bit=U(1)<<(j%64);
        if(q&bit)return false;
        q|=bit;++total;

        return true;
    }
};

int half(int d){return d>=6;}
U place(int f,int d){return U(1)<<(4*f+(d%6)/2+3*(d==12));}
struct Step {U bit;int part, next[2];};
int index(int f,int d,int h){return f*52+4*d+h;}
constexpr int LEAVE=-1, BACK=-2, HIGH=-3;

struct Outcome {
    U steps=0, hits=0, locks=0, delayed=0;
    int peak=0, max_onset=0, max_before=-1;
};

void high(Board z,int d,int t,Outcome& stats) {
    // Check a return-free continuation from a first arrival at layer 16.
    // This branch uses the all-white profile only.
    unsigned char grid[128][13]{}, before[12][13]{};
    for(int f=0;f<L;++f)for(int j=(f+t)%2;j<=H;j+=2)
        grid[f][j]=bool(z.u[half(j)]&place(f,j));
    int f=L,head=t%2,goal=L,start=-1,low=L; string w,all; vector<int> heights;
    ++stats.hits;
    for(int steps=0;steps<50000;++steps) {
        if(d<0||d>H)throw runtime_error("unresolved side exit");
        if(f<0||f>=128)throw runtime_error("unresolved height");
        if(f==goal) {
            if(goal>L && w.size()==104 && d==start && head==t%2 &&
               low>=goal-16 && (W+W).find(w)!=string::npos) {
                bool ok=true;
                for(int k=1;k<=12;++k) for(int i=0;i<=H;++i)
                    ok &= grid[goal-k][i]==before[k-1][i];
                if(ok){
                    ++stats.locks;
                    // Extend the certified 104-cycle to the earliest possible letter.
                    int onset=int(all.size())-104;
                    while(onset && all[onset-1]==all[onset-1+104])--onset;
                    if(onset)++stats.delayed;
                    stats.max_onset=max(stats.max_onset,onset);
                    for(int k=0;k<onset;++k)stats.max_before=max(stats.max_before,heights[k]);
                    return;
                }
            }
            for(int k=1;k<=12;++k)for(int i=0;i<=H;++i)
                before[k-1][i]=grid[goal-k][i];
            start=d;low=f;w.clear();goal+=4;
        }
        int bit=grid[f][d];grid[f][d]^=1;
        // No further window restriction is used after reaching layer 16.
        heights.push_back(f);all+=char('0'+bit);
        w+=char('0'+bit);head=(head+1-2*bit)&3;
        f+=df[head];d+=dd[head];low=min(low,f);
    }
    throw runtime_error("unresolved high path");
}

void check(const string& c,int t) {
    Board start;
    Step graph[52*L]{};
    for(int f=0;f<L;++f)for(int d=(f+t)%2;d<=H;d+=2) {
        if(((c[d]-'0')>>(((f+t-d+64)/2)%2))&1)
            start.u[half(d)]^=place(f,d);
        for(int h=(f+t)%2;h<4;h+=2){
            auto& v=graph[index(f,d,h)];
            v.bit=place(f,d);v.part=half(d);
            for(int b=0;b<2;++b){
                int a=(h+1-2*b)&3,g=f+df[a],j=d+dd[a];
                v.next[b]=(j<0||j>H)?LEAVE:g<0?BACK:g>=L?HIGH-j:index(g,j,a);
            }
        }
    }
    Table seen;seen.insert(start);
    vector<Board> todo{start};
    Outcome s;
    int top=0;
    while(!todo.empty()) {
        Board base=todo.back();todo.pop_back();
        for(int i=0;i<H;i+=2) {
            Board z=base;
            int v=index(0,i+t%2,t%2),suffix=15;
            unsigned count=0;
            while(v>=0) {
                if(++count>1000000)throw runtime_error("unfinished inner traversal");
                top=max(top,v);
                const auto& step=graph[v];
                U& row=z.u[step.part];int bit=bool(row&step.bit);row^=step.bit;
                if(suffix==5&&!bit){v=LEAVE;break;}
                suffix=(2*suffix+bit)&15;
                v=step.next[bit];
            }
            s.steps+=count;
            if(v==BACK){
                if(seen.insert(z,&base))todo.push_back(z);
            }else if(v<=HIGH){
                if(c!=BLANK)throw runtime_error("unresolved high exit");
                high(z,HIGH-v,t,s);
            }
        }
    }
    s.peak=top/52;
    cout<<c<<" phase "<<t<<" states "<<seen.total<<" steps "<<s.steps
        <<" peak "<<s.peak<<" reaches_16 "<<s.hits<<" locks "<<s.locks
        <<" delayed "<<s.delayed<<" max_onset "<<s.max_onset<<" max_before "<<s.max_before
        <<" halves "<<seen.half[0].size<<' '<<seen.half[1].size
        <<" tiles "<<seen.tiles<<endl;
}
int main(int argc,char** argv) {
    string mode=argc==1?"both":argv[1];
    if(mode!="both" && mode!="old" && mode!="blank")
        throw runtime_error("use old, blank, or both");
    if(mode!="blank")check(VFIELD,2);
    if(mode!="old")check(BLANK,0);
    cout<<"PASS\n";
}
