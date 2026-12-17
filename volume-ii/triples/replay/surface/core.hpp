#pragma once
// C++17, one translation unit, one shard at a time. Include the independent
// contact checker with a renamed main first. Call derive_word() once.
// No access to generators, their path dumps, permutations or answer tables.
#include <algorithm>
#include <array>
#include <cstdint>
#include <map>
#include <ostream>
#include <sstream>
#include <stdexcept>
#include <vector>

namespace highproof {
inline constexpr const char* version = "diagonal-orthants-1";

namespace {
using Count = std::uint64_t;
constexpr int cap = 800000, depth = 64;
constexpr int half = 4128, pitch = 2*half+1, center = half*(pitch+1);
static_assert(period==104 && cap%32==0);

struct Totals {
    Count roots=0, closed[4]{}, sent=0, steps=0, simulations=0, reuse=0;
    Count stopped=0, frozen[4]{}, deferred[4]{}, order_key=0;
    int max_time=0, max_cost=0;
    // A compatibility diagnostic only. None of the decisions consults it.
    void key(int k) { order_key = Count(1000003)*order_key+std::uint32_t(k); }
};
Totals total;
int root_number=-1;

[[noreturn]] void reject(const char* what, const Region* r=nullptr) {
    std::ostringstream s;
    s<<"highproof group "<<group<<" root "<<root_number;
    if(r) s<<" h "<<r->h[0]<<','<<r->h[1]<<','<<r->h[2]<<" free "<<r->free_mask;
    s<<" : "<<what;
    throw std::runtime_error(s.str());
}
inline void must(bool yes, const char* what) {
    if(!yes) reject(what);
}

// Encode (u,v)=(x+y,x-y), with both fields biased by 'half'.  A step
// changes both by one. At the start of each block of 32 steps we enforce
// |u|+|v| <= 4030, hence neither field can roll into the other, even at
// the end of a block. The first and last positions are both stored.
inline int encode(Site p) {
    must(std::abs(p.u)+std::abs(p.v)<=4090 && (p.u+p.v)%2==0,"non-lattice or oversized seed");
    return center+p.u+pitch*p.v;
}
inline int coord(int z,int axis) { return (axis ? z/pitch : z%pitch)-half; }
inline int step_value(int axis) { return axis ? pitch : 1; }
struct Orbit {
    std::uint16_t stamp[pitch*pitch], current;
    int pos[cap+1];
    int T, forward;   // signed +/-1 (u), +/-2 (v)
    int lo[2],hi[2];  // min and max for the terminal semi-infinite walk

    // Given the heading into the beginning of a block, every specified
    // colour forces a different next site. Hence comparing the positions
    // step for step proves all the reads, including the first one.
    struct Pattern {
        int approach, axis, offsets[period+1];
    };
    Pattern ref[4];
    Count end_code;
    bool ready;
    void init() {
        if(ready) return;
        end_code=0;
        for(int t=0;t<period;t++) {
            must(word[t]==0 || word[t]==1,"word bits");
            end_code=(end_code<<1) | Count(word[t]);
        }
        int k=0;
        for(int x:{-1,1}) for(int y:{-1,1}) {
            Pattern& w=ref[k++];
            w.approach=x+pitch*y;
            int u=0,v=0,du=x,dv=y;
            w.offsets[0]=0;
            for(int i=0;i<period;i++) {
                int m=word[i] ? 1 : -1;
                int a=m*dv, b=-m*du;
                du=a; dv=b; u+=du; v+=dv;
                w.offsets[i+1]=u+pitch*v;
            }
            must(du==x && dv==y && std::abs(u)+std::abs(v)==4 && u*v==0,"period geometry");
            w.axis=u ? u/4 : v/2;
            int mn=0,mx=0;
            for(int i=0;i<period;i++) {
                int h=coord(center+w.offsets[i],std::abs(w.axis)-1)*(w.axis<0?-1:1);
                mn=std::min(mn,h); mx=std::max(mx,h);
            }
            must(mn==0 && mx==10,"period projection");
        }
        ready=true;
    }
    int verify(int start,int copies) const {
        int d=start ? pos[start]-pos[start-1] : 1-pitch;
        for(const auto& w:ref) if(w.approach==d) {
            for(int j=0;j<copies;j++,start+=period) {
                int z=pos[start];
                for(int i=1;i<=period;i++)
                    if(pos[start+i]!=z+w.offsets[i]) return 0;
            }
            return w.axis;
        }
        reject("illegal approach");
    }
    template<int A,int Sign>
    int preheight(int end) const {
        int h=0;
        for(int i=0;i<end;i++) h=std::max(h,Sign*coord(pos[i],A));
        return h;
    }
    void finish(int t) {
        T=t;
        const int f=std::abs(forward)-1, side=1-f;
        const int h=coord(pos[T],f);
        must((forward<0?-h:h)>=5 && T<=971194,"fourth-contact endpoint");
        lo[f]=forward>0 ? h : -pitch;
        hi[f]=forward<0 ? h : pitch;
        lo[side]=hi[side]=coord(pos[T],side);
        for(int j=T-period;j<T;j++) {
            int s=coord(pos[j],side);
            lo[side]=std::min(lo[side],s);hi[side]=std::max(hi[side],s);
        }
        total.max_time=std::max(total.max_time,T);
    }
    bool candidate(int t,const Triple& ink,int& run_end,int& ceiling) {
        if(t<3*period) return false;
        if(run_end==t-period) {
            int a=verify(t-period,1);
            if(!a) return false;
            must(forward==a,"change of direction within a standard run");
        } else {
            int start=t-3*period;
            int a=verify(start,3);
            if(!a) return false;
            forward=a;
            if(a==1) ceiling=preheight<0,1>(start);
            else if(a==-1) ceiling=preheight<0,-1>(start);
            else if(a==2) ceiling=preheight<1,1>(start);
            else ceiling=preheight<1,-1>(start);
            for(Site p:ink) ceiling=std::max(ceiling,p.height(forward));
        }
        run_end=t;
        int base=coord(pos[t-period],std::abs(forward)-1);
        if((forward<0?-base:base)<=ceiling) return false;
        finish(t);
        return true;
    }

    // At even t the incoming diagonal increments are (d,-d), at odd
    // t they are (d,d). 'neg' records whether d=-1. Advance by the
    // outgoing diagonal increment, using one bit of the old board.
    template<bool Odd>
    inline void move_one(int t,int& neg,int& z,Count& code) {
        bool black=stamp[z]==current;
        stamp[z]=black ? std::uint16_t(0) : current;
        code=(code<<1)|Count(black);
        neg^=int(black)^int(Odd);
        constexpr int d=Odd ? 1-pitch : 1+pitch;
        z+=(neg ? -d : d);
        pos[t]=z;
    }
    bool build(const Triple& seeds) {
        ++total.simulations;
        if(++current==0) {
            std::fill_n(stamp,pitch*pitch,std::uint16_t(0));
            current=1;
        }
        for(Site p:seeds) {
            int z=encode(p);
            must(stamp[z]!=current,"coincident black cells");
            stamp[z]=current;
        }
        int z=center,neg=0,last=-1,ceiling=0;
        pos[0]=center;
        Count code=0;
        for(int j=0;j<cap;j+=32) {
            if(std::abs(coord(z,0))+std::abs(coord(z,1))>4030) {
                T=j;return false;
            }
            for(int i=j;i<j+32;i+=2) {
                move_one<false>(i+1,neg,z,code);
                if(code==end_code && candidate(i+1,seeds,last,ceiling)) return true;
                move_one<true>(i+2,neg,z,code);
                if(code==end_code && candidate(i+2,seeds,last,ceiling)) return true;
            }
        }
        T=cap;
        return false;
    }
};
Orbit orbit;  // static zero-initialization, including stamps and reference flag


// A cut is indexed by its larger incident coordinate. Its edges are
// linked in strictly increasing arrival time. Independently count
// departures at each height, so volumes use no signed cancellation.
struct Row {
    int first,last,length,departures;
};
struct Catalog {
    Row rows[pitch];
    int next[cap+1];
    Row& at(int h) { return rows[h+half]; }
    const Row& at(int h) const { return rows[h+half]; }
    template<int A> void gather(int low,int high) {
        must(-half<low && low<=high && high<half,"bad range of levels");
        std::fill(rows+half+low,rows+half+high+1,Row{});
        const int* p=orbit.pos;
        for(int j=0;j<orbit.T;j+=24) {
            const int end=std::min(j+24,orbit.T);
            int x=coord(p[j],A);
            // In 24 steps the coordinate changes by at most 24.
            if(x+24<low || x-24>high) continue;
            for(int t=j+1;t<=end;t++) {
                int y=coord(p[t],A);
                if(x>=low && x<=high) ++at(x).departures;
                int line=std::max(x,y);
                x=y;
                if(line<low || line>high) continue;
                Row& r=at(line);
                if(r.last) next[r.last]=t;
                else r.first=t;
                next[t]=0;r.last=t;++r.length;
            }
        }
    }
};
Catalog catalog[2];

struct Slab {
    int axis,b;    // unsigned normal in {0,1}, increasing cut coordinate
    bool touches(int t) const {
        int before=coord(orbit.pos[t-1],axis)-b;
        int after=coord(orbit.pos[t],axis)-b;
        return unsigned(before)<4u || unsigned(after)<4u;
    }
    bool match() const {
        // A period must never return to the slab after T.
        if(orbit.lo[axis]<b+4 && b<=orbit.hi[axis]) return false;
        const auto& table=catalog[axis];
        auto& l=table.at(b);
        auto& r=table.at(b+4);
        if(l.length!=r.length) return false;
        int diff=4*step_value(axis);
        int i=l.first,k=r.first;
        // Both the departure and arrival must translate. Packed
        // differences are unambiguous since |u|<=4062 and pitch>8128.
        while(i && k) {
            if(orbit.pos[k]-orbit.pos[i]!=diff ||
               orbit.pos[k-1]-orbit.pos[i-1]!=diff) return false;
            i=table.next[i];k=table.next[k];
        }
        return !i && !k;
    }
    int volume() const {
        int n=0;
        for(int h=b;h<b+4;h++) n+=catalog[axis].at(h).departures;
        return n;
    }
    // This is D, the later insertion. Both cuts of C must be avoided
    // during the CLOSED time interval of each pair of D events.
    bool after(Slab c) const {
        must(axis!=c.axis,"two-stage seam order");
        const auto& x=catalog[c.axis];
        const auto& y=catalog[axis];
        int from[2]={x.at(c.b).first,x.at(c.b+4).first};
        for(int h:from)
            for(int t=h;t;t=x.next[t])
                if(touches(t)) return false;
        int i=y.at(b).first,k=y.at(b+4).first;
        while(i && k) {
            if(c.touches(i) || c.touches(k)) return false;
            int a=std::min(i,k),z=std::max(i,k);
            for(int& t:from) {
                while(t && t<a) t=x.next[t];
                if(t && t<=z) return false;
            }
            i=y.next[i];k=y.next[k];
        }
        return !i && !k;
    }
};
struct Span {
    int axis,start,stop;
    Span()=default;
    Span(Shift m,const Triple& cells):axis(std::abs(m.a)-1) {
        // The left side lies strictly below b. The right side starts
        // at b+4. For a negative shift the selected seeds are on the left.
        int left=m.a>0 ? 0 : -pitch;
        int right=m.a>0 ? pitch : 0;
        for(int i=0;i<3;i++) {
            int a=cells[i].height(axis+1);
            bool shifted=(m.mask>>i)&1;
            if(shifted==(m.a>0)) right=std::min(right,a);
            else left=std::max(left,a);
        }
        must(left>-pitch && right<pitch && left<right,"incorrect seed ordering");
        start=left+1;stop=right-4;
    }
    bool select(Slab& s,const Slab* earlier=nullptr) const {
        for(int b=start;b<=stop;b++) {
            Slab candidate{axis,b};
            if(candidate.match() && (!earlier || candidate.after(*earlier))) {
                s=candidate; return true;
            }
        }
        return false;
    }
};
struct Node {
    Region region;
    Vec live{0,1,2};    // local order of the original coordinates still free
    int d;
    Node(int n):d(n) { region.free_mask=(1<<n)-1; }
    Node face(int index) const {
        Node r=*this;
        r.region.free_mask &= ~(1<<live[index]);
        --r.d;
        r.live[index]=live[r.d];
        return r;
    }
};

// Return the index to split, or -1 when all chosen slabs pass.  The
// chosen search order is kept solely to synchronize the residual sets.
int cover(const Node& n,const Root& root,const Triple& seeds,Slab* selected) {
    Span allowed[3];
    int low[2]={pitch,pitch},high[2]={-pitch,-pitch};
    for(int j=0;j<n.d;j++) {
        auto& a=allowed[j];
        a=Span(root.m[n.live[j]],seeds);
        if(a.start>a.stop) return j;
        low[a.axis]=std::min(low[a.axis],a.start);
        high[a.axis]=std::max(high[a.axis],a.stop+4);
    }
    if(low[0]<=high[0]) catalog[0].gather<0>(low[0],high[0]);
    if(low[1]<=high[1]) catalog[1].gather<1>(low[1],high[1]);
    for(int j=0;j<n.d;j++) {
        if(!allowed[j].select(selected[j])) return j;
        allowed[j].start=selected[j].b;  // smaller cuts cannot become valid
    }
    if(low[0]>high[0] || low[1]>high[1]) return -1;
    int split=0;
    for(int j=0;j<n.d;j++) {
        if(n.region.h[n.live[j]]<n.region.h[n.live[split]]) split=j;
        bool solitary=true;
        for(int k=0;k<n.d;k++) if(k!=j && allowed[k].axis==allowed[j].axis)
            solitary=false;
        if(!solitary) continue;
        const Span& options=allowed[j];
        for(int b=options.start;b<=options.stop;b++) {
            Slab first_cut{options.axis,b};
            if(!first_cut.match()) continue;
            bool feasible=true;
            for(int k=0;k<n.d && feasible;k++)
                if(k!=j) feasible=allowed[k].select(selected[k],&first_cut);
            if(feasible) {
                selected[j]=first_cut;
                return -1;
            }
        }
    }
    return split;
}
void close(const Node& n,const Slab* chosen) {
    int load=0;
    total.key(n.d);
    for(int j=0;j<n.d;j++) {
        for(int k=0;k<j;k++) if(chosen[j].axis==chosen[k].axis)
            must(std::abs(chosen[j].b-chosen[k].b)>4,"parallel slabs are not separated");
        load+=chosen[j].volume();
        total.key(chosen[j].b);
    }
    must(load<=orbit.T && load<=1460,"time coefficient too large");
    total.max_cost=std::max(total.max_cost,load);
    total.key(orbit.T);
    ++total.closed[n.d];
}


// Compare the actual deferred orthants with the audited list after
// reconstructing the split. The latter never drives a split or closure.
struct Tree {
    Triple unshifted;
    const Root& source;
    const std::vector<Region>& expected;
    std::vector<unsigned char> consumed;

    Tree(const Parent& base,const Root& r,const std::vector<Region>& list)
      : unshifted{base.p,base.q,r.z},source(r),expected(list),consumed(list.size(),0) {}
    void transfer(const Node& n) {
        for(std::size_t i=0;i<expected.size();i++) {
            const Region& u=expected[i];
            if(u.free_mask!=n.region.free_mask || u.h!=n.region.h) continue;
            if(consumed[i]) reject("repeated deferral",&n.region);
            consumed[i]=1;
            ++total.sent;++total.deferred[n.d];
            return;
        }
        reject("deferral not in the verified input",&n.region);
    }
    void walk(Node n,bool already_built) {
        for(;;) {
            Triple seeds=displaced(unshifted,source,n.region.h);
            if(already_built) ++total.reuse;
            else {
                bool ok=orbit.build(seeds);
                total.steps+=orbit.T;
                if(!ok) {
                    ++total.stopped;
                    transfer(n);return;
                }
            }
            Slab chosen[3]{};
            int j=cover(n,source,seeds,chosen);
            if(j<0) {
                close(n,chosen);return;
            }
            int& level=n.region.h[n.live[j]];
            if(level==depth) {
                transfer(n);return;
            }
            ++total.frozen[n.d];
            // This partitions an orthant into its zero face and the
            // remainder starting one unit farther out. Only the face
            // itself has exactly the same starting board.
            if(n.d==1) ++total.closed[0];
            else walk(n.face(j),true);
            ++level;
            already_built=false;
        }
    }
    void run() {
        walk(Node(source.d),false);
        for(std::size_t i=0;i<expected.size();i++)
            if(!consumed[i]) reject("missing deferral",&expected[i]);
    }
};
}  // unnamed namespace

inline void parent(const Parent& p,const End& e,const std::vector<Root>& roots,
                   const std::map<int,std::vector<Region>>& pending) {
    root_number=-1;
    must((family==3 && dim==1) || (family==4 && dim==2),"wrong family");
    orbit.init();
    for(const auto& entry:pending) {
        root_number=entry.first;
        must(root_number>=0 && std::size_t(root_number)<roots.size() && !entry.second.empty(),
             "unknown root or empty deferral list");
    }
    const std::vector<Region> empty;
    for(std::size_t i=0;i<roots.size();i++) {
        root_number=int(i);
        const auto& r=roots[i];
        must(r.tick>e.tq && r.tick<e.n && r.d>=2 && r.d<=dim+1,"bad root data");
        for(int k=0;k<r.d;k++) {
            auto m=r.m[k];
            must(m.mask>0 && m.mask<8 && m.a>=-2 && m.a<=2 && m.a!=0,"unusable generator");
            for(int l=0;l<k;l++) must(!(m==r.m[l]),"duplicate generator");
        }
        auto it=pending.find(root_number);
        Tree t(p,r,it==pending.end()?empty:it->second);
        t.run();
        ++total.roots;
    }
}
inline void report(std::ostream& out) {
    const auto& x=total;
    out<<"roots "<<x.roots<<" points "<<x.closed[0]
       <<" strips "<<x.closed[1]+x.closed[2]+x.closed[3]
       <<" deferred "<<x.sent<<" base "<<x.max_time<<" rate "<<x.max_cost
       <<" steps "<<x.steps<<" sims "<<x.simulations<<" reuse "<<x.reuse
       <<" stopped "<<x.stopped;
    for(int k=0;k<4;k++) out<<" dim"<<k<<' '<<x.closed[k];
    for(int k=1;k<4;k++) out<<" split"<<k<<' '<<x.frozen[k]<<" sent"<<k<<' '<<x.deferred[k];
    out<<" hash "<<x.order_key;
}
}  // namespace highproof

