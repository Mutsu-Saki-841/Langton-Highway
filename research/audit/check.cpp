// Stand-alone Langton replay. Build with a C++17 compiler and run from the project root.
#include <algorithm>
#include <array>
#include <atomic>
#include <charconv>
#include <chrono>
#include <cstdint>
#include <cstdlib>
#include <cstring>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <map>
#include <memory>
#include <set>
#include <sstream>
#include <stdexcept>
#include <thread>
#include <tuple>
#include <vector>
#ifdef _WIN32
#define NOMINMAX
#include <windows.h>
#undef near
#undef far
#endif
using namespace std;
using i64 = int64_t;
using Byte = uint8_t;
using Point = pair<int,int>;
using Clock = chrono::steady_clock;
constexpr int Period=104, Height=256, Onset=9977, Bound=600000;
constexpr int Pitch=2176, Center=Pitch/2, Origin=Center*(Pitch+1);
constexpr int Span=16;
constexpr static Point dirs[]={{0,1},{1,0},{0,-1},{-1,0}};
static Point operator+(Point p,Point q){return {p.first+q.first,p.second+q.second};}
static Point operator-(Point p,Point q){return {p.first-q.first,p.second-q.second};}
static int height(Point p){return -p.first-p.second;}
static int parity(int x){return (x%2+2)%2;}
static int address(Point p){return Origin+p.first+Pitch*p.second;}
static Point decode(int i){return {i%Pitch-Center,i/Pitch-Center};}
static string str(Point p){return "("+to_string(p.first)+","+to_string(p.second)+")";}
static void require(bool ok,const string& message){if(!ok)throw runtime_error(message);}
static bool inside(Point p,int margin=0){
    return unsigned(p.first+Center-margin)<unsigned(Pitch-2*margin) &&
           unsigned(p.second+Center-margin)<unsigned(Pitch-2*margin);
}
static void flip(set<Point>& s,Point p){if(!s.erase(p))s.insert(p);}
static Point forced(Point p,int& d,int bit){d=(d+1+2*bit)%4;return p+dirs[d];}

// At an aligned block boundary let U be the union of all future read sites,
// in coordinates relative to the head. Each ray in U starts at its first
// spatial site along delta, and continues without gaps indefinitely.
struct Ray { Point p; uint64_t need; };
struct Pattern {
    Point delta{};
    int hMin=0,hMax=0;
    vector<Ray> rays;
    void init(int d0,const array<Byte,Period>& w){
        set<Point> sites,odd;
        Point p{0,0};
        int d=d0;
        for(int bit:w){
            sites.insert(p);
            flip(odd,p);
            hMin=min(hMin,height(p)); hMax=max(hMax,height(p));
            p=forced(p,d,bit);
        }
        delta=p;
        require(abs(p.first)==2 && abs(p.second)==2 && d==d0,"word drift");
        // Group by exact arithmetic progression, using an explicit backward
        // scan. No assumption about gaps between sites of the first block.
        set<Point> starts;
        for(auto a:sites){
            Point first=a,t=a;
            for(int j=0;j<Period;++j){t=t-delta;if(sites.count(t))first=t;}
            starts.insert(first);
        }
        // The required initial colour at u is the parity of the one-block
        // writes strictly ahead of u along its ray. Check the resulting
        // finite black set emits the word and reproduces its translated self.
        set<Point> required;
        for(Point a:starts){
            Point u=a;
            uint64_t need=0;
            for(int j=0;j<Period;++j,u=u+delta){
                bool black=false;
                Point v=u;
                for(int k=0;k<Period;++k){v=v+delta;black^=odd.count(v)>0;}
                if(black){
                    require(j<64,"template bit overflow");
                    need|=uint64_t(1)<<j;
                    required.insert(u);
                }
            }
            rays.push_back({a,need});
        }
        auto after=required;
        p={0,0};
        for(int bit:w){
            require(after.count(p)==size_t(bit),"template read");
            flip(after,p);p=forced(p,d,bit);
        }
        for(const auto& r:rays){
            Point u=r.p;
            for(int j=0;j<=Period;++j,u=u+delta)
                require(after.count(u+delta)==required.count(u),"template closure");
        }
        require(rays.size()==22,"future-ray count");
    }
};

// Before the first seed hit the true ant has exactly the empty-board path.
// Save these states once. A checkpoint is never mutated by a worker.
struct Snapshot {
    int time=0,pos=0,dir=0,bad=0,lo=0,hi=0;
    uint32_t reg=0;
    vector<int> black;
};
struct Empty {
    array<Byte,Period> word{};
    array<Byte,1024> illegal{};
    array<Pattern,4> pat;
    uint32_t tail=0;
    vector<Byte> bits;
    vector<Point> path;
    vector<Snapshot> checkpoints;
    vector<int> first;
    Empty():first(Pitch*Pitch,-1){
        set<Point> black;
        int d=0;
        Point p{};
        // A second, elementary simulator used only during preprocessing.
        for(int t=0;t<45000;++t){
            require(inside(p),"empty walk exceeds board");
            path.push_back(p);
            bits.push_back(Byte(black.count(p)));
            flip(black,p);p=forced(p,d,bits.back());
        }
        copy_n(bits.data()+Onset,Period,word.data());
        for(int t=Onset;t<int(bits.size());++t)
            require(bits[t]==word[(t-Onset)%Period],"blank periodicity");
        require(bits[Onset-1]!=word.back(),"blank onset");
        for(int i=1;i<Period;++i){
            bool same=true;
            for(int j=0;j<Period;++j)same&=word[j]==word[(i+j)%Period];
            require(!same,"nonprimitive W");
        }
        for(auto b:word)tail=(tail<<1)|b;
        illegal.fill(1);
        for(int t=0;t<Period;++t){
            int reg=0;
            for(int i=0;i<10;++i)reg=2*reg+word[(t+i)%Period];
            illegal[reg]=0;
        }
        require(count(illegal.begin(),illegal.end(),0)==84,"cyclic windows");
        for(int i=0;i<4;++i)pat[i].init(i,word);
        black.clear();
        d=0;
        Snapshot s;
        for(int t=0;t<int(path.size());++t){
            Point here=path[t];
            int a=address(here);
            if(t==Onset){
                require(pat[d].delta==Point{-2,-2},"blank heading");
                for(const auto& r:pat[d].rays){
                    Point u=here+r.p;
                    uint64_t need=r.need;
                    while(inside(u)){
                        require(black.count(u)==(need&1),"blank infinite continuation");
                        need>>=1;u=u+pat[d].delta;
                    }
                    require(!need,"blank footprint outside board");
                }
            }
            if(first[a]<0){
                first[a]=int(checkpoints.size());
                s.time=t;s.pos=a;s.dir=d;
                checkpoints.push_back(s);
                auto& b=checkpoints.back().black;
                b.reserve(black.size());
                for(auto v:black)b.push_back(address(v));
            }
            s.lo=min(s.lo,here.second);s.hi=max(s.hi,here.second);
            s.reg=(s.reg<<1)|bits[t];
            if(t>=9)s.bad+=illegal[s.reg&1023];
            flip(black,here);d=(d+1+2*bits[t])%4;
        }
    }
};

struct Answer { int E,S,D; Point delta; };
struct Replay {
    const Empty& blank;
    vector<uint16_t> plane;
    uint16_t generation=0;
    vector<Byte> out;
    int hit=0,lo=0,hi=0;
    i64 updates=0;
    Replay(const Empty& e):blank(e),plane(Pitch*Pitch,0),out(Bound+Span+1){}
    int read(int t)const{return t<hit?blank.bits[t]:out[t];}
    bool continuation(int pos,int d)const{
        const Pattern& pat=blank.pat[d];
        int dx=pat.delta.first,dy=pat.delta.second,step=dx+Pitch*dy;
        auto p=decode(pos);
        for(const auto& r:pat.rays){
            Point v=p+r.p;
            uint64_t need=r.need;
            if(!inside(v))throw runtime_error("ray start outside workspace");
            int nx=(dx>0?Center-1-v.first:Center+v.first)/2+1;
            int ny=dy>0?hi-v.second:v.second-lo;
            int n=ny<0?0:min(nx,ny/2+1);
            int j=address(v);
            for(int i=0;i<n;++i,j+=step,need>>=1)
                if((plane[j]==generation)!=bool(need&1))return false;
            // Beyond n sites the real board is all white, by its y bounds
            // or because the ray is leaving the square monotonically.
            if(need)return false;
        }
        return true;
    }
    // The heading alternates between the vertical and horizontal axes.
    // sign is the high bit in the N,E,S,W convention.
    template<int Axis>
    inline bool move(int& p,int& sign,int& t,uint32_t& reg,int& bad,Answer& a){
        int bit=plane[p]==generation;
        plane[p]=bit?0:generation;
        out[t++]=Byte(bit);
        sign^=bit^Axis;
        p+=(1-2*sign)*(Axis?Pitch:1);
        reg=(reg<<1)|uint32_t(bit);
        if(t>=10)bad+=blank.illegal[reg&1023];
        if(reg!=blank.tail || t<hit+Period)return false;
        if(memcmp(out.data()+t-Period,blank.word.data(),Period))return false;
        const int d=2*sign+(t&1);
        if(!continuation(p,d))return false;
        int e=t-Period;
        while(e>0 && read(e-1)==read(e-1+Period))--e;
        a={e,e+(t-e)%Period,bad,blank.pat[d].delta};
        updates+=t-hit;
        return true;
    }
    inline void guard(int p){
        Point x=decode(p);
        if(!inside(x,Span))throw runtime_error("workspace exhausted");
        lo=min(lo,x.second-Span);
        hi=max(hi,x.second+Span);
    }
    Answer run(const vector<Point>& shape,Point b){
        if(++generation==0){fill(plane.begin(),plane.end(),0);++generation;}
        int idx=int(blank.checkpoints.size());
        int low=b.second,high=b.second;
        for(Point z:shape){
            Point q=z+b;
            if(!inside(q))throw runtime_error("seed outside workspace");
            int addr=address(q);
            plane[addr]=generation;
            high=max(high,q.second);low=min(low,q.second);
            int j=blank.first[addr];
            if(j>=0)idx=min(idx,j);
        }
        if(idx==int(blank.checkpoints.size()))throw runtime_error("no first contact");
        const auto& s=blank.checkpoints[idx];
        for(int z:s.black)plane[z]=generation;
        hit=s.time;lo=min(s.lo,low);hi=max(s.hi,high);
        int p=s.pos,sign=s.dir/2,t=s.time,bad=s.bad;
        uint32_t reg=s.reg;
        Answer ans{};
        if(t&1){
            guard(p);
            if(move<1>(p,sign,t,reg,bad,ans))return ans;
        }
        while(t<Bound){
            guard(p);
            for(int j=0;j<Span/2;++j){
                if(move<0>(p,sign,t,reg,bad,ans))return ans;
                if(move<1>(p,sign,t,reg,bad,ans))return ans;
            }
        }
        throw runtime_error("step budget exhausted");
    }
};

// Crossing reports use actual translated arrival coordinates, not a hash.
struct Certificate {
    Point b;
    int E,S,D;
    Point delta;
    int c,delay,extra,cross,all,k;
};
struct Strip { int delay=0,extra=0,cross=0,all=0; };
static Strip verifySplice(const Replay& replay,const Answer& a,const Certificate& cert,int H){
    const int l=cert.c,r=l+4*cert.k;
    require(l>0 && r<=H && a.E>0,"cut separation");
    using Event=tuple<Point,int,int,int>;
    vector<Event> low,high;
    Point p{};
    int d=0,t=0;
    uint32_t reg=1; // Sentinel, then at most 9 retained bits.
    Strip observed;
    int totalBad=0;
    auto step=[&](int bit){
        int h=height(p);
        bool insideBand=(l<=h && h<r);
        if(t==a.E-1 && insideBand)throw runtime_error("last mismatch in band");
        Point q=forced(p,d,bit);
        reg=(reg<<1)|bit;
        int fault=reg>=1024?replay.blank.illegal[reg&1023]:0;
        if(reg>=1024)reg=512+(reg&511);
        totalBad+=fault;
        if(insideBand){
            observed.all++;
            observed.delay+=(t<a.E);
            observed.extra+=fault;
        }
        ++t;
        int next=height(q);
        if((h<l)!=(next<l)){
            int phase=t<a.E?-1:(t-a.S+Period)%Period;
            low.emplace_back(q,d,reg,phase);
        }
        if((h<r)!=(next<r)){
            int phase=t<a.E?-1:(t-a.S+Period)%Period;
            high.emplace_back(q+Point{2*cert.k,2*cert.k},d,reg,phase);
        }
        p=q;
    };
    while(t<a.S)step(replay.read(t));
    const Pattern& pat=replay.blank.pat[d];
    require(pat.delta==a.delta,"drift at independently recovered S");
    int dh=height(pat.delta);
    // Process one full block for all windows that could straddle E, then
    // continue up to the first whole future block beyond the strip.
    do {
        for(int bit:replay.blank.word)step(bit);
        if(dh>=0 && height(p)+pat.hMin>=r)break;
        if(dh<=0 && height(p)+pat.hMax<l)break;
        if(dh==0 || t>2*Bound)throw runtime_error("no final outgoing block");
    } while(true);
    require(totalBad==a.D,"direct observer mismatch");
    require(!low.empty() && low==high,"nonidentical crossing words");
    observed.cross=int(low.size());
    return observed;
}

namespace fs=std::filesystem;
template<class F> static void csv(const fs::path& file,const string& header,F accept){
    ifstream in(file);
    string row;
    if(!in || !getline(in,row))throw runtime_error("cannot read "+file.string());
    if(!row.empty() && row.back()==13)row.pop_back();
    require(row==header,"unexpected CSV header in "+file.string());
    while(getline(in,row)){
        if(!row.empty() && row.back()==13)row.pop_back();
        accept(row);
    }
    require(in.eof(),"input error "+file.string());
}
template<int N> static array<i64,N> fields(const string& s,string* tail=nullptr){
    array<i64,N> a;
    const char *begin=s.data(),*end=begin+s.size();
    for(int i=0;i<N;++i){
        auto parsed=from_chars(begin,end,a[i]);
        if(parsed.ec!=errc())throw runtime_error("invalid integer in "+s);
        begin=parsed.ptr;
        if(i+1<N || tail){
            if(begin==end || *begin!=',')throw runtime_error("invalid field in "+s);
            ++begin;
        }
    }
    if(tail)*tail=string(begin,end);
    else if(begin!=end)throw runtime_error("trailing fields in "+s);
    return a;
}
template<int N> static array<int,N> small(const string& s){
    array<int,N> a;
    auto v=fields<N>(s);
    for(int i=0;i<N;++i){
        if(v[i] < -10000000 || v[i] > 10000000)throw runtime_error("out-of-range integer");
        a[i]=int(v[i]);
    }
    return a;
}
static map<int,i64> parseSlopes(const string& line){
    istringstream in(line);
    int k; i64 n; char sep;
    map<int,i64> result;
    while(in>>k){
        if(!(in>>sep>>n) || sep!=':' || !result.emplace(k,n).second)
            throw runtime_error("invalid slope histogram");
    }
    require(in.eof(),"invalid slope histogram");
    return result;
}
static vector<fs::path> shards(const fs::path& dir,const string& prefix){
    vector<fs::path> files;
    for(const auto& f:fs::directory_iterator(dir)){
        const string name=f.path().filename().string();
        if(name.rfind(prefix+"-",0)==0 && f.path().extension()==".csv")
            files.push_back(f.path());
    }
    require(!files.empty(),"no "+prefix+" files in "+dir.string());
    sort(files.begin(),files.end());
    return files;
}
struct Box {
    string name;
    int w,h,masks,near,ordinary,prefix;
    Point offset(int j)const{return {j%w,j/w};}
    vector<Point> shape(int m)const{
        vector<Point> s;
        for(int j=0;j<w*h;++j)if(m>>j&1)s.push_back(offset(j));
        return s;
    }
    bool accepts(int m)const{
        if(m<=0 || m>=(1<<(w*h)))return false;
        vector<Point> s=shape(m);
        int left=w,bottom=h,right=0,top=0;
        for(auto [x,y]:s){
            left=min(left,x);right=max(right,x);
            bottom=min(bottom,y);top=max(top,y);
        }
        if(left || bottom)return false;
        if(w==4 && h==4)return true;
        if(min(w,h)<=2)return min(right,top)+1==min(w,h) && max(right,top)>=4;
        if(right!=w-1 || top!=h-1 || s.size()!=7)return false;
        set<Point> todo(s.begin(),s.end());
        vector<Point> queue{s[0]};todo.erase(s[0]);
        for(size_t i=0;i<queue.size();++i)
            for(auto d:dirs)if(todo.erase(queue[i]+d))queue.push_back(queue[i]+d);
        return todo.empty();
    }
};
static const Box boxes[]={
    {"4x4",4,4,57856,210200761,1832960,2939},
    {"1x12",1,12,2040,9221070,85808,120},
    {"12x1",12,1,2040,9008948,85808,164},
    {"2x6",2,6,2832,10412551,91424,147},
    {"6x2",6,2,2832,10346209,91424,135},
    {"3x5",3,5,83,294070,2542,0},
    {"5x3",5,3,83,293221,2542,10}
};
struct Anchor { Point p; int hit,near; };
// Recompute anchors and masks, and require equality to both public count files.
struct Domain {
    Box box;
    map<int,Point> counts;
    vector<Anchor> anchors;
    map<Point,int> lanes;
    Domain(const Empty& empty,Box b):box(b){
        fs::path root="counts";
        if(b.name!="4x4")root/=b.name;
        csv(root/"by-mask.csv","mask,direct,ordinary_rays",[&](const string& line){
            auto [m,n,r]=small<3>(line);
            require(box.accepts(m) && counts.emplace(m,Point{n,r}).second,"bad mask "+line);
        });
        for(int m=1;m<(1<<(box.w*box.h));++m)
            if(box.accepts(m) && !counts.count(m))throw runtime_error("omitted mask");
        i64 near=0,ordinary=0;
        for(auto& entry:counts){near+=entry.second.first;ordinary+=entry.second.second;}
        require(int(counts.size())==b.masks && near==b.near && ordinary==b.ordinary,"box counts");
        map<Point,int> hit;
        for(int j=0;j<b.w*b.h;++j){
            auto z=b.offset(j);
            for(const auto& s:empty.checkpoints){
                Point p=decode(s.pos)-z;
                if(height(p)<Height+b.w+b.h-2)hit[p]|=1<<j;
            }
            for(int t=Onset;t<Onset+Period;++t){
                Point p=empty.path[t]-z;
                lanes[{p.first-p.second,parity(p.first)}]|=1<<j;
            }
        }
        csv(root/"anchors.csv","bx,by,hit,near",[&](const string& line){
            auto [x,y,h,n]=small<4>(line);
            int near=0;
            Point p{x,y};
            for(int j=0;j<b.w*b.h;++j)
                if(height(p+b.offset(j))<Height)near|=1<<j;
            require(near==n && hit.count(p) && h==hit.at(p),"anchor mismatch "+line);
            hit.erase(p);
            anchors.push_back({p,h,n});
        });
        require(hit.empty(),"missing blank anchors");
    }
};

struct Peak {
    int value=-1,mask=0;
    Point b{};
    void add(int n,int m,Point p){
        if(n>value || (n==value && tie(m,p)<tie(mask,b))){value=n;mask=m;b=p;}
    }
    void merge(const Peak& w){add(w.value,w.mask,w.b);}
    auto key()const{return make_tuple(value,mask,b);}
};
struct Summary {
    i64 direct=0,extra=0,rays=0,steps=0;
    Peak E,D;
    map<int,i64> slopes;
    void merge(const Summary& s){
        direct+=s.direct;extra+=s.extra;rays+=s.rays;steps+=s.steps;
        E.merge(s.E);D.merge(s.D);
        for(auto [k,n]:s.slopes)slopes[k]+=n;
    }
};
using Key=tuple<int,int,int>; // k, delay, radius
using Extrema=map<Key,Peak>;
struct Work {
    int mask=0,nNear=0,nOrdinary=0;
    vector<Certificate> certs;
    Summary target,actual;
    bool seen=false;
};
struct Worker {
    Replay sim;
    Extrema radial;
    map<int,i64> visits,defects,crossings;
    explicit Worker(const Empty& e):sim(e){}
    void account(Summary& s,int m,Point p,const Answer& a,int k=0,int delay=0){
        s.steps+=a.S+Period;
        s.E.add(a.E,m,p);s.D.add(a.D,m,p);
        radial[{k,delay,max(abs(p.first),abs(p.second))}].add(a.E,m,p);
        if(k){++s.rays;++s.slopes[delay];}
        else ++s.direct;
    }
    void verify(Work& w,const Domain& domain,bool ray){
        int m=w.mask;
        auto& s=w.actual;
        const auto shape=domain.box.shape(m);
        Point b{};
        try {
            if(!ray){
                for(auto a:domain.anchors){
                    if(!(a.hit&m) || !(a.near&m))continue;
                    b=a.p;
                    auto result=sim.run(shape,b);
                    account(s,m,b,result);
                }
                require(s.direct==w.nNear,"direct cases");
            }else{
                int far=0;
                for(auto z:shape)far=max(far,-height(z));
                map<Point,int> remaining;
                bool is4=domain.box.name=="4x4";
                for(const auto& entry:domain.lanes){
                    if(!(entry.second&m))continue;
                    bool split=is4 && m==0x4238 && entry.first==Point{-29,0};
                    remaining[entry.first]=split?1023:1;
                }
                require(int(remaining.size())==w.nOrdinary,"ordinary ray count");
                for(auto cert:w.certs){
                    b=cert.b;
                    Point lane{b.first-b.second,parity(b.first)};
                    const int H=height(b)-far;
                    const int q=(H-Height)/4;
                    int k=is4 && m==0x4238 && lane==Point{-29,0}?10:1;
                    require(cert.k==k && H>=Height,"ray width or height");
                    int mark=1<<(q%k);
                    require(remaining[lane]&mark,"unknown or repeated ray residue");
                    remaining[lane]^=mark;
                    auto result=sim.run(shape,b);
                    require(result.E==cert.E && result.S==cert.S && result.D==cert.D &&
                            result.delta==cert.delta,"ray E/S/D/drift");
                    auto observed=verifySplice(sim,result,cert,H);
                    require(observed.delay==cert.delay && observed.extra==cert.extra &&
                            observed.cross==cert.cross && observed.all==cert.all,"cut statistics");
                    ++visits[observed.all];++defects[observed.extra];++crossings[observed.cross];
                    account(s,m,b,result,k,observed.delay);
                    for(int j=q;j>=k;j-=k){
                        b=b+Point{2*k,2*k};
                        auto prefix=sim.run(shape,b);
                        account(s,m,b,prefix);
                        ++s.extra;
                    }
                }
                for(const auto& entry:remaining)require(entry.second==0,"missing ray residue");
            }
            const auto& a=w.target;
            require(s.direct==a.direct && s.extra==a.extra && s.rays==a.rays,"per-mask counts");
            require(s.steps==a.steps,"per-mask steps "+to_string(s.steps)+" vs "+to_string(a.steps));
            require(s.E.key()==a.E.key(),"per-mask E/witness");
            require(s.D.key()==a.D.key(),"per-mask D/witness");
            require(s.slopes==a.slopes,"per-mask delay histogram");
        } catch(const exception& e){
            throw runtime_error("mask "+to_string(m)+" at "+str(b)+": "+e.what());
        }
    }
};

static string histogram(const map<int,i64>& a){
    string s;
    for(auto [k,n]:a){
        if(!s.empty())s+="|";
        s+=to_string(k)+"="+to_string(n);
    }
    return s;
}
static string show(Peak p){
    return to_string(p.value)+","+to_string(p.mask)+","+to_string(p.b.first)+","+to_string(p.b.second);
}
struct Unit {
    const Empty& blank;
    const Domain& domain;
    fs::path dir;
    bool ray;
    int chunk;
    vector<Work> tasks;
    Extrema radii;
    string label;
    Unit(const Empty& e,const Domain& d,bool r,int part=-1)
        :blank(e),domain(d),ray(r),chunk(part){
        string name=domain.box.name;
        if(name=="4x4"){
            string num=part<10?"0"+to_string(part):to_string(part);
            if(r){dir="tmp/full";label="r4x4";}
            else {dir="tmp/direct/chunk"+num;label="n"+num;}
        } else {
            dir="tmp/slim/"+name+(r?"-rays":"-direct");
            label=string(r?"r":"n")+name;
        }
        ifstream done(dir/"summary.txt");
        string line;
        require(done && getline(done,line) && line.find(" missing=0")!=string::npos,
                "incomplete unit "+dir.string());
        vector<int> index(65536,-1);
        for(auto [m,count]:domain.counts){
            if(part>=0 && m/4096!=part)continue;
            index[m]=int(tasks.size());
            tasks.emplace_back();
            tasks.back().mask=m;
            tasks.back().nNear=count.first;
            tasks.back().nOrdinary=count.second;
        }
        auto lookup=[&](i64 m)->Work& {
            if(m<=0 || m>=65536 || index[m]<0)throw runtime_error("out-of-domain mask");
            return tasks[index[m]];
        };
        for(auto file:shards(dir,"stats")){
            csv(file,"mask,direct,extra,rays,steps,missing,maxE,mE,xE,yE,maxD,mD,xD,yD,slopes",
                [&](const string& row){
                    string tail;
                    auto [m,direct,extra,rays,steps,missing,E,mE,xE,yE,D,mD,xD,yD]=fields<14>(row,&tail);
                    auto& w=lookup(m);
                    require(!w.seen && !missing && mE==m && mD==m,"bad status "+row);
                    require(E>=0 && E<Bound && D>=0 && D<Bound &&
                            xE>=-Center && xE<Center && yE>=-Center && yE<Center &&
                            xD>=-Center && xD<Center && yD>=-Center && yD<Center,"bad witness "+row);
                    w.seen=true;
                    w.target={direct,extra,rays,steps,
                              {int(E),int(m),{int(xE),int(yE)}},
                              {int(D),int(m),{int(xD),int(yD)}},parseSlopes(tail)};
                });
        }
        for(const auto& w:tasks)require(w.seen,"missing status for mask "+to_string(w.mask));
        if(ray){
            for(auto file:shards(dir,"rays")){
                csv(file,"mask,bx,by,E,S,D,dx,dy,c,delay,extra,cross,all,k",
                    [&](const string& row){
                        auto [m,x,y,E,S,D,dx,dy,c,delay,extra,cross,all,k]=small<14>(row);
                        lookup(m).certs.push_back({{x,y},E,S,D,{dx,dy},c,delay,extra,cross,all,k});
                    });
            }
        }
        auto addRadius=[&](int k,int delay,int radius,int E,int m,int x,int y){
            lookup(m);
            require(radii.emplace(Key{k,delay,radius},Peak{E,m,{x,y}}).second,"radius key collision");
        };
        ifstream radius(dir/"radii.csv");
        require(radius && getline(radius,line),"no radius data");
        if(line.rfind("k,",0)==0){
            csv(dir/"radii.csv","k,delay,radius,E,mask,bx,by",[&](const string& row){
                auto [k,d,r,E,m,x,y]=small<7>(row);
                addRadius(k,d,r,E,m,x,y);
            });
        }else{
            csv(dir/"radii.csv","delay,radius,E,mask,bx,by",[&](const string& row){
                auto [d,r,E,m,x,y]=small<6>(row);
                addRadius(0,d,r,E,m,x,y);
            });
        }
    }
    void run(int n){
        auto start=Clock::now();
        cerr<<"BEGIN "<<label<<" masks="<<tasks.size()<<" threads="<<n<<"\n";
        vector<unique_ptr<Worker>> w;
        vector<thread> threads;
        vector<string> errors(n);
        atomic<size_t> next{0};
        atomic<bool> stop{false};
        for(int i=0;i<n;++i)w.push_back(make_unique<Worker>(blank));
        for(int i=0;i<n;++i)threads.emplace_back([&,i](){
            try {
                while(!stop){
                    size_t j=next.fetch_add(1);
                    if(j>=tasks.size())break;
                    w[i]->verify(tasks[j],domain,ray);
                }
            }catch(const exception& e){errors[i]=e.what();stop=true;}
        });
        for(auto& t:threads)t.join();
        for(auto& msg:errors)if(!msg.empty())throw runtime_error(label+" "+msg);
        Summary s;
        for(const auto& task:tasks)s.merge(task.actual);
        Extrema actualRadii;
        i64 updates=0;
        map<int,i64> visits,defects,crossings;
        for(const auto& worker:w){
            for(auto [key,p]:worker->radial)actualRadii[key].merge(p);
            for(auto [k,n]:worker->visits)visits[k]+=n;
            for(auto [k,n]:worker->defects)defects[k]+=n;
            for(auto [k,n]:worker->crossings)crossings[k]+=n;
            updates+=worker->sim.updates;
        }
        require(actualRadii.size()==radii.size(),"number of radial maxima");
        for(auto [key,p]:radii){
            require(actualRadii.count(key) && actualRadii.at(key).key()==p.key(),
                    "radial maximum mismatch at "+show(p));
        }
        const auto& box=domain.box;
        if(ray)require(s.extra==box.prefix && s.rays==box.ordinary+(box.name=="4x4"?9:0),
                        "box ray/extra counts");
        if(!ray && chunk<0)require(s.direct==box.near,"box direct counts");
        double sec=chrono::duration<double>(Clock::now()-start).count();
        cout<<label<<","<<n<<","<<tasks.size()<<","<<s.direct-s.extra<<","<<s.extra<<","<<s.rays
            <<","<<s.steps<<","<<updates<<","<<show(s.E)<<","<<show(s.D)<<","<<radii.size()<<","
            <<histogram(s.slopes)<<","<<histogram(visits)<<","<<histogram(defects)<<","
            <<histogram(crossings)<<","<<sec<<",PASS"<<endl;
        cerr<<"PASS "<<label<<" seconds="<<sec<<" updates_per_second="<<updates/sec<<"\n";
    }
};
int main(int argc,char** argv){
    try {
        if(argc<3)throw runtime_error("usage: check WORKERS {all|rays|near|n00..n15|r4x4|n1x12|r1x12|...} ...");
        const int n=stoi(argv[1]);
        require(0<n && n<=64,"invalid worker count");
#ifdef _WIN32
        require(SetPriorityClass(GetCurrentProcess(),BELOW_NORMAL_PRIORITY_CLASS)!=0,"cannot lower priority");
#endif
        set<string> wanted;
        for(int i=2;i<argc;++i)wanted.insert(argv[i]);
        const bool all=wanted.erase("all");
        const bool rays=wanted.erase("rays") || all;
        const bool direct=wanted.erase("near") || all;
        Empty blank;
        cout<<"unit,threads,masks,near,extra,rays,S_plus_104_sum,replayed_steps,maxE,mE,xE,yE,"
              "maxD,mD,xD,yD,radial_keys,delay,strip_visits,defect_increment,crossings,seconds,status"<<endl;
        for(bool ray:{true,false})for(auto b:boxes){
            bool any=ray?rays:direct;
            string token=string(ray?"r":"n")+b.name;
            if(wanted.erase(token))any=true;
            if(ray || b.name!="4x4"){
                if(any){
                    Domain domain(blank,b);
                    Unit(blank,domain,ray).run(n);
                }
            }else{
                unique_ptr<Domain> domain;
                for(int chunk=0;chunk<16;++chunk){
                    string key=(chunk<10?"n0":"n")+to_string(chunk);
                    if(wanted.erase(key)||any){
                        if(!domain)domain=make_unique<Domain>(blank,b);
                        Unit(blank,*domain,false,chunk).run(n);
                    }
                }
            }
        }
        if(!wanted.empty())throw runtime_error("unknown unit "+*wanted.begin());
        return 0;
    } catch(const exception& e){
        cerr<<"FAIL "<<e.what()<<endl;
        return 1;
    }
}
