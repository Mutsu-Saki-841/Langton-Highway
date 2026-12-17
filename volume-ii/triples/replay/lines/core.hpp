// Second implementation of the two one-dimensional parts of the proof.
// Include after contact_check.cpp.  Never reads the primary stopping data,
// accepted traces, slope maxima or bit patterns from the search programs.
#pragma once
#include <cstring>
#include <utility>
namespace lineproof {
namespace {
// We work in (U,V), rotating (x+y,x-y) through a multiple of 90 degrees
// such that +U is the actual direction of the variable displacement.
// A generator then moves the selected sites by (4,0).
constexpr int pitch=6208, radiusU=3071, originV=pitch/2;
constexpr int origin=radiusU*pitch+originV, cells=(2*radiusU+1)*pitch;
constexpr int cap=762164, maxRate=1460, maxEdges=2*maxRate;
static_assert(cap+103+26*(2098+9)<=971194,"fourth-contact clock");
constexpr int capacity=cap+64+104*(2*radiusU/4+16);
constexpr int lastTrial=64;
static_assert(sizeof(int)>=4 && sizeof(std::uint32_t)==4 && 4*pitch<=65536);
static_assert(pitch>2*radiusU && ~0==-1 && ~(-1)==0,"coordinates and two's complement");
inline int east(int p) { return p/pitch-radiusU; }
inline int side(int p) { return p%pitch-originV; }
inline int norm(int p) { return std::max(std::abs(east(p)),std::abs(side(p))); }
inline int coordinates(Site p,int a) {
    int u=p.height(a), v=p.height(std::abs(a)==1?(a>0?2:-2):(a>0?-1:1));
    check(std::max(std::abs(u),std::abs(v))<=radiusU,"lines: site outside field");
    return origin+u*pitch+v;
}
inline int frame(int x,int y) { return pitch*x+y; }
struct Totals {
    I roots=0,points=0,strips=0,deferred=0,requests=0;
    I prefix=0,suffix=0,extension=0,trials=0;
    int base=0,rate=0,lowF=radiusU+1;
} record;
int degree=-1,job=-1;
[[noreturn]] void reject(const char* why) {
    std::ostringstream s;
    s<<"lines: "<<why<<" at degree "<<degree<<" root "<<job;
    throw std::runtime_error(s.str());
}

// For one phase and one actual heading, construct the required initial
// colours of the infinite periodic path, independently of any simulated
// board.  A cell above the maximum F of the first copy must be fresh
// white at its first occurrence. Check this as well as all revisits
// through one full overlap horizon, including the stabilized copy.
struct Pattern {
    int du=0,dv=0,umin=0,umax=0;
    int at[105]{};
    std::vector<int> black,white,rays;
    int height(int p) const { return (du?du*east(p):dv*side(p))/4; }
    void build(int j,int a,int b) {
        int x[105]{},y[105]{},u=a,v=b;
        for(int k=0;k<104;k++) {
            int bit=word[(j+k)%104];
            int nu=bit?v:-v, nv=bit?-u:u;
            u=nu;v=nv;
            x[k+1]=x[k]+u;y[k+1]=y[k]+v;
            at[k+1]=frame(x[k+1],y[k+1]);
            umin=std::min(umin,x[k]);umax=std::max(umax,x[k]);
        }
        du=x[104];dv=y[104];
        check(u==a && v==b && du*du+dv*dv==16,"lines: period geometry");
        int lo=0,hi=0;
        for(int k=0;k<104;k++) {
            int h=(du*x[k]+dv*y[k])/4;
            lo=std::min(lo,h);hi=std::max(hi,h);
        }
        check(lo>=-9 && hi<=104,"lines: period drawdown");
        int overlap=(hi-lo)/4;
        std::map<std::pair<int,int>,int> colors;
        for(int n=0;n<=overlap+1;n++) for(int k=0;k<104;k++) {
            int p=x[k]+n*du,q=y[k]+n*dv;
            int h=(du*p+dv*q)/4,bit=word[(j+k)%104];
            auto r=colors.emplace(std::make_pair(p,q),bit);
            if(r.second) {
                if(h<=hi) (bit?black:white).push_back(frame(p,q));
                else {
                    check(bit==0,"lines: nonwhite incoming front");
                    if(h<=hi+4)rays.push_back(frame(p,q));
                }
            }
            check(r.first->second==bit,"lines: inconsistent future overlap");
            r.first->second^=1;
        }
        // Every cell in the chosen band has appeared in these copies.
        // Thus these rays account for all future cells above the band too.
        check(rays.size()==22,"lines: wrong ray count");
    }
};

// Each boundary word is stored in forward time order.  At level k,
// the departure V and both signs of the step determine its two endpoints
// relative to k.  Thus identical words are exact translations, including
// direction, with no hash or comparison of shifted flattened addresses.
struct Gate { int length,last,visits; };
struct Engine {
    signed char board[cells]{};
    unsigned char label[cells]{};
    int walk[capacity+1];
    Gate fixed[radiusU+1],work[radiusU+1];
    std::uint16_t tape[radiusU+1][maxEdges];
    Pattern pattern[104][4];
    unsigned char suffixKey[1u<<20]{};
    std::uint32_t key[104]{};
    std::vector<int> stop,live,next;
    std::vector<std::pair<int,int>> marks;
    Engine() {
        for(int j=0;j<104;j++) {
            for(int t=72;t<104;t++)key[j]=(key[j]<<1)|word[(j+t)%104];
            auto& r=suffixKey[key[j]&((1u<<20)-1)];
            check(!r,"lines: nonunique 20-bit phase");r=(unsigned char)(j+1);
            for(int x:{-1,1})for(int y:{-1,1})
                pattern[j][(x>0)*2+(y>0)].build(j,x,y);
        }
    }
    bool confirms(const Pattern& f,int point,int reach) const {
        // Relative coordinates of the finite lists and ray starts cannot
        // exceed 104 + 4*(floor(208/4)+1) = 316 in either component.
        if(norm(point)>radiusU-316)return false;
        for(int z:f.black)if(!(board[point+z]&1))return false;
        for(int z:f.white)if(board[point+z]&1)return false;
        int delta=f.at[104];
        for(int z:f.rays) {
            int y=point+z;
            for(int h=f.height(y);h<=reach;h+=4,y+=delta)
                if(board[y]&1)return false;
        }
        return true;
    }
    inline void put(Gate* rows,int p,int q,int when,int l,int r) {
        // Store visits at departures U in [l,r), crossings at k in [l,r].
        int u=east(p),v=east(q);
        if(unsigned(u-l)<unsigned(r-l))++rows[u].visits;
        int k=std::max(u,v);
        if(unsigned(k-l)<=unsigned(r-l)) {
            Gate& g=rows[k];
            if(g.length<maxEdges) {
                unsigned a=unsigned(p-pitch*(radiusU+u));
                tape[k][g.length]=std::uint16_t(4*a+2*(u<v)+(q-p-(v-u)*pitch>0));
            }
            ++g.length;g.last=when;
        }
    }
    // These fixed trial levels restrict strip searches, never the point
    // obligations. Every still-live root is evaluated at every level.
    static bool attempt(int j) {
        return j==0||j==1||j==3||j==6||j==10||j==15||j==21||j==30||j==42||j==lastTrial;
    }
    void accept(const Pattern& f,int start,int rate,bool strip) {
        if(start<0||start>cap||rate<0||rate>maxRate)reject("certificate limit");
        int h=f.height(walk[start]);
        if(h< -2098)reject("terminal height below lower limit");
        record.lowF=std::min(record.lowF,h);
        record.base=std::max(record.base,start);
        record.rate=std::max(record.rate,rate);
        if(strip)++record.strips;
        else ++record.points;
    }
    bool join(const Pattern& f,int tick,int e,int l,int r) {
        if(l+4>r)return false;
        ++record.trials;
        int end=e;
        // Continue the just-proved infinite word until it stays outside
        // every candidate strip. With zero U drift each candidate gets
        // its own exact one-period test below.
        while((f.du>0&&east(walk[end])+f.umin<r) ||
              (f.du<0&&east(walk[end])+f.umax>=l)) {
            if(end+104>capacity || norm(walk[end])>radiusU-104)reject("nominal tail guard");
            for(int k=1;k<=104;k++)walk[end+k]=walk[end]+f.at[k];
            end+=104;
        }
        record.extension+=end-e;
        // Never alter a prefix entry. Subsequent branches simply overwrite
        // the tape positions after the prefix and keep their own lengths.
        std::copy(fixed+l,fixed+r+1,work+l);
        int i=tick;
        for(;i+16<=end;i+=16) {
            int u=east(walk[i+8]);
            if(u+8<l||u-8>r)continue;
            for(int j=i;j<i+16;j++)put(work,walk[j],walk[j+1],j+1,l,r);
        }
        for(;i<end;i++)put(work,walk[i],walk[i+1],i+1,l,r);
        int tail=east(walk[end]);
        for(int b=l;b+4<=r;b++) {
            if(!f.du && tail+f.umax>=b && tail+f.umin<b+4)continue;
            const Gate &x=work[b],&y=work[b+4];
            if(x.length!=y.length)continue;
            int time=x.visits+work[b+1].visits+work[b+2].visits+work[b+3].visits;
            if(time>maxRate)continue;
            // Between exterior endpoints every boundary event touches at
            // least one of these 'time' interior departures. No truncated
            // list is ever accepted.
            if(x.length>maxEdges)reject("boundary tape length");
            if(std::memcmp(tape[b],tape[b+4],sizeof(std::uint16_t)*x.length))continue;
            // The path stays outside the strip as of this arrival. In
            // particular no departure credited to time lies at/after start.
            int start=std::max({e-32,x.last,y.last});
            if(start>cap)continue;
            accept(f,start,time,true);
            return true;
        }
        return false;
    }
    // If the heading at the start of a block is (du,dv), the all-white
    // increments are A=(-dv,du), B=(-du,-dv), -A, -B. Each black read
    // reverses the sign from that very step onwards. The separate label
    // array for the two-site walk is neither read nor changed here.
    static inline void step(int& p,int& flip,std::uint32_t& bits,int delta,
                            signed char* ink,int& out) {
        int a=ink[p];
        ink[p]=static_cast<signed char>(~a);
        flip^=a;
        bits=(bits<<1)-unsigned(a);
        p+=delta-(flip&(2*delta));
        out=p;
    }
    bool branch(int tick,int du,int dv,int reach,bool search,int l,int r) {
        const int A=frame(-dv,du),B=frame(-du,-dv);
        int e=tick,point=walk[tick],flip=0;
        bool closed=false;
        ++record.requests;
        for(;;) {
            if(e>cap||norm(point)>radiusU-32)reject("three-cell suffix guard");
            std::uint32_t bits=0;
            for(int k=e;k<e+32;k+=4) {
                step(point,flip,bits, A,board,walk[k+1]);
                step(point,flip,bits, B,board,walk[k+2]);
                step(point,flip,bits,-A,board,walk[k+3]);
                step(point,flip,bits,-B,board,walk[k+4]);
            }
            // A whole block lies within radius 32 of its final point.
            e+=32;
            reach=std::max(reach,std::min(radiusU,norm(point)+32));
            int phase=int(suffixKey[bits&((1u<<20)-1)])-1;
            if(phase<0||key[phase]!=bits)continue;
            int dir=2*(east(point)>east(walk[e-1]))+(side(point)>side(walk[e-1]));
            const Pattern& f=pattern[phase][dir];
            if(!confirms(f,point,reach))continue;
            // Exact previous 32 letters plus a certified future. A later
            // start may be needed to cover a last arrival at a boundary.
            if(search)closed=join(f,tick,e,l,r);
            if(!closed)accept(f,e-32,0,false);
            break;
        }
        record.suffix+=e-tick;
        for(int t=tick;t<e;t++)board[walk[t]]^=-1;
        return closed;
    }
    static int targetAt(const Root& r,int a) {
        Site z=r.z;
        if(r.m[0].mask&4)z.shift(a,degree);
        return coordinates(z,a);
    }
    void layer(const Parent& parent,const End& end,const std::vector<Root>& roots,int a) {
        Site p=parent.p,q=parent.q;
        if(dim) {
            if(parent.move[0].mask&1)p.shift(a,degree);
            if(parent.move[0].mask&2)q.shift(a,degree);
        }
        int pi=coordinates(p,a),qi=coordinates(q,a);
        if(pi==qi || board[pi] || board[qi] || label[pi] || label[qi])reject("parent sites");
        label[pi]=3;label[qi]=5;board[pi]=board[qi]=-1;
        marks.clear();next.clear();
        bool sampling=attempt(degree);
        int right=std::max({1,east(pi),east(qi)});
        for(int id:live) {
            job=id;
            int z=targetAt(roots[id],a);
            if(board[z]||label[z])reject("overlapping targets");
            label[z]=2;
            marks.emplace_back(z,id);
            right=std::max(right,east(z));
        }
        std::sort(marks.begin(),marks.end());
        if(sampling)std::fill(fixed+1,fixed+right+1,Gate{});
        int left=int(live.size()),t=0,order=0,reach=0;
        Site north{1,-1};
        int du=north.height(a),dv=north.height(std::abs(a)==1?(a>0?2:-2):(a>0?-1:1));
        int z=origin;walk[0]=z;
        // Shared chronological prefix. At a marked first visit, prove
        // the entire three-site continuation, undo it, then let the
        // two-site walk read this site for the first time in white.
        for(;;) {
            if(t>cap || norm(z)>radiusU-1)reject("prefix guard");
            int c=label[z];
            if(c) {
                label[z]=0;
                if(c==3||c==5) {
                    if((c==3?0:1)!=order||board[z]!=-1)reject("initial contact order");
                    int old=c==3?end.tp:end.tq;
                    if(t<old || (t-old)%104 || ((!degree||!dim)&&t!=old))reject("pair clock");
                    ++order;
                } else {
                    if(c!=2||order!=2)reject("premature target");
                    auto it=std::lower_bound(marks.begin(),marks.end(),std::make_pair(z,-1));
                    if(it==marks.end()||it->first!=z)reject("unknown target");
                    job=it->second;
                    const Root& r=roots[job];
                    int dt=t-r.tick;
                    if(dt<0||dt%104||(!degree&&dt)||(!dim&&dt!=degree*104))reject("third clock");
                    int l=1,h=radiusU;
                    bool search=sampling && stop[job]<0;
                    if(search) {
                        int m=r.m[0].mask;
                        int addr[3]={pi,qi,z};
                        for(int k=0;k<3;k++) {
                            if(m>>k&1)h=std::min(h,east(addr[k]));
                            else l=std::max(l,east(addr[k])+1);
                        }
                        if(h>right||h<l)reject("initial sides");
                    }
                    if(board[z]!=0)reject("target not fresh");
                    board[z]=-1;
                    bool closed=branch(t,du,dv,std::max(reach,norm(z)),search,l,h);
                    if(board[z]!=-1)reject("bad branch rollback");
                    board[z]=0;
                    if(!closed && degree+1!=stop[job]) {
                        if(degree==lastTrial)reject("no strip through last level");
                        next.push_back(job);
                    }
                    if(!--left)break;
                }
            }
            int b=board[z];
            board[z]=static_cast<signed char>(~b);
            int u=b?dv:-dv,v=b?-du:du;
            du=u;dv=v;
            int y=z+frame(u,v);
            if(sampling)put(fixed,z,y,t+1,1,right);
            reach=std::max(reach,norm(z));
            z=y;walk[++t]=z;
        }
        record.prefix+=t;
        for(int i=0;i<t;i++)board[walk[i]]=0;
        live.swap(next);
    }
    void run(const Parent& p,const End& e,const std::vector<Root>& roots,
             const std::map<int,std::vector<Region>>& pending) {
        check((family==1&&dim==0&&roots.size()==22)||(family==2&&dim==1),"lines: family");
        int a=dim?p.move[0].a:e.axis;
        check(std::abs(a)==1||std::abs(a)==2,"lines: axis");
        stop.assign(roots.size(),-1);
        live.clear();
        for(const auto& kv:pending) {
            int id=kv.first;
            check(id>=0&&id<int(roots.size())&&kv.second.size()==1,"lines: bad pending record");
            const auto& r=kv.second.front();
            check(r.free_mask==1&&r.h[0]>=0&&r.h[0]<=lastTrial&&r.h[1]==0&&r.h[2]==0,"lines: pending interval");
            stop[id]=r.h[0];
        }
        for(int id=0;id<int(roots.size());id++) {
            const auto& r=roots[id];
            int m=r.m[0].mask;
            check(r.d==1&&r.m[0].a==a&&r.tick>e.tq&&m>0&&m<=7&&
                  (dim?((m&3)==p.move[0].mask):m==4),"lines: bad root");
            if(stop[id]!=0)live.push_back(id);
        }
        record.roots+=I(roots.size());record.deferred+=I(pending.size());
        for(degree=0;!live.empty();++degree) {
            if(degree>lastTrial)reject("unprocessed root");
            layer(p,e,roots,a);
        }
        check(record.strips+record.deferred==record.roots&&
              record.requests==record.strips+record.points,"lines: incomplete replay");
    }
};
} // namespace
inline void parent(const Parent& p,const End& e,const std::vector<Root>& roots,
                   const std::map<int,std::vector<Region>>& pending) {
    static Engine engine;
    engine.run(p,e,roots,pending);
}
inline void report(std::ostream& out) {
    const auto& r=record;
    out<<"roots "<<r.roots<<" points "<<r.points<<" strips "<<r.strips
       <<" deferred "<<r.deferred<<" base "<<r.base<<" rate "<<r.rate
       <<" steps "<<r.prefix+r.suffix<<" prefix "<<r.prefix<<" suffix "<<r.suffix
       <<" extensions "<<r.extension<<" trials "<<r.trials<<" min_height "<<(r.requests?r.lowF:0);
}
} // namespace lineproof

