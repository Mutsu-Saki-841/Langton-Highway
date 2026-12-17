// Independent verification of the third contact in triples/all.
// Build as a standalone C++17 program. Protocol and proof in CONTACT_CHECK.md.
// No tables, motion routines or proof code from the generators are included.
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstdlib>
#include <exception>
#include <iostream>
#include <map>
#include <numeric>
#include <sstream>
#include <stdexcept>
#include <string>
#include <tuple>
#include <utility>
#include <vector>

namespace {
using I = std::int64_t;
constexpr int period=104, radius=4096, span=2*radius+1;
constexpr int sizes[]={2274567,82675,506};
constexpr int parts[]={1024,768,768,1024,46};
constexpr int dimensions[]={0,0,1,1,2};
int group=-1,dim=-1,family=-1,serial=-1;
inline void check(bool ok,const char *why) {
    if(!ok) throw std::runtime_error(why);
}
int get() {
    I n=0;
    check(bool(std::cin>>n) && -8000000<=n && n<=8000000,"missing or malformed integer");
    return int(n);
}

// Coordinates (u,v)=(x+y,x-y). No flattening for movement or translation.
struct Site {
    int u=0,v=0;
    bool operator==(Site b) const { return u==b.u && v==b.v; }
    int height(int a) const {
        int x=std::abs(a)==1 ? u : v;
        return a>0 ? x : -x;
    }
    void shift(int a,int k) {
        (std::abs(a)==1 ? u : v)+=(a>0 ? 4 : -4)*k;
    }
};
Site cart(int x,int y) {
    check(std::abs(x)<=radius && std::abs(y)<=radius,"seed outside Cartesian guard");
    return {x+y,x-y};
}
using Triple=std::array<Site,3>;
struct Direction {
    int du=1,dv=-1; // north
    inline void advance(Site& p,int black) {
        int a=du,b=dv;
        du=black ? b : -b;
        dv=black ? -a : a;
        p.u+=du; p.v+=dv;
    }
};
int orientation(Site from,Site to) {
    int a=to.u-from.u,b=to.v-from.v;
    check(std::abs(a)+std::abs(b)==4 && a*b==0,"period is not a diagonal translation");
    return a ? a/4 : b/2;
}

// Bit 0 is the current colour. Bit 1 records a previous read. An initial
// black site is therefore distinguishable from a black site written en route.
struct Read { Site p; int tick; };
std::vector<unsigned char> grid(std::size_t(span)*span);
std::vector<Read> first;
inline unsigned char& cell(Site p) {
    if(unsigned(p.u+radius)>=unsigned(span) || unsigned(p.v+radius)>=unsigned(span))
        throw std::runtime_error("diagonal grid exhausted");
    return grid[(p.v+radius)*span+(p.u+radius)];
}
void clear_board() {
    // Called only after all initial black sites have been read.
    for(const auto& r:first) cell(r.p)=0;
    first.clear();
}
inline int visit(Site p,int tick) {
    auto& c=cell(p);
    int before=c;
    if(before<2) first.push_back({p,tick});
    c=static_cast<unsigned char>(3-(before&1));
    return before;
}

int word[period],failure[period];
unsigned char legal[1<<21];
void derive_word() {
    Site z;
    Direction d;
    for(int t=0;t<9977+17*period;t++) {
        int b=visit(z,t)&1;
        if(9977<=t && t<9977+period) word[t-9977]=b;
        if(t>=9977+period) check(word[(t-9977)%period]==b,"white reference");
        d.advance(z,b);
    }
    clear_board();
    for(int j=1;j<period;j++) {
        int h=failure[j-1];
        while(h && word[h]!=word[j]) h=failure[h-1];
        failure[j]=h+(word[h]==word[j]);
    }
    // Compute the period profile
    // directly in each possible incoming orientation.
    for(int initial:{-1,1}) for(int side:{-1,1}) {
        Site a;
        Direction e{initial,side};
        Site pos[period];
        for(int t=0;t<period;t++) {
            pos[t]=a; e.advance(a,word[t]);
        }
        check(e.du==initial && e.dv==side,"period heading");
        int ax=orientation({},a),lo=0,hi=0;
        for(Site p:pos) {
            lo=std::min(lo,p.height(ax));hi=std::max(hi,p.height(ax));
        }
        check(lo==0 && hi==10,"wrong phase-zero height range");
    }
    for(int j=0;j<period;j++) {
        int value=0;
        for(int t=0;t<21;t++) value=value*2+word[(j+t)%period];
        check(!legal[value],"nonunique phase");
        legal[value]=1;
    }
}
struct Shift {
    int a=0,mask=0;
    bool operator==(Shift b) const { return a==b.a && mask==b.mask; }
};
struct Parent {
    Site p,q;
    Shift move[2];
    int line[2]{};
    void margins(Site z) const {
        for(int j=0;j<dim;j++) {
            int s=z.height(move[j].a)-line[j];
            check(s<=-11 || s>=14,"unsafe 21-window mark or parent seed");
        }
    }
};
Parent parse_parent() {
    int v[10];
    for(int& x:v) x=get();
    Parent s;
    s.p=cart(v[0],v[1]);s.q=cart(v[2],v[3]);
    check(!(s.p==s.q),"equal parent sites");
    for(int j=0;j<2;j++) {
        int a=v[4+3*j],m=v[5+3*j],c=v[6+3*j];
        if(j>=dim) { check(!a && !m && !c,"unused slot");continue; }
        check(1<=std::abs(a) && std::abs(a)<=2 && 1<=m && m<=3 && c>=11,"parent axis");
        int high=(s.p.height(a)>=c+14) + 2*(s.q.height(a)>=c+14);
        check(high==m,"wrong parent mask");
        s.move[j]={a,m};s.line[j]=c;
    }
    s.margins({});s.margins(s.p);s.margins(s.q);
    if(dim==2) check(!(s.move[0]==s.move[1]),"duplicate direction");
    return s;
}
struct End {
    int tp=-1,tq=-1,n=0,B=0,axis=0;
};
End pair_trace(const Parent& s) {
    // KMP finds complete zero-phase words, including overlaps. Heights
    // before the run can be recovered from the list of first visits alone.
    End e;
    cell(s.p)=1;cell(s.q)=1;
    Site z,ring[period]{};
    Direction d;
    int matched=0,previous=-1,count=0,ceiling=0,ax=0,stop=-1,window=0;
    for(int t=0;;t++) {
        check(t<3000000,"pair step guard");
        int r=visit(z,t),b=r&1;
        if(r==1) {
            if(z==s.p) { check(e.tq<0,"Q before P");e.tp=t; }
            else { check(e.tp>=0 && z==s.q,"wrong pair order");e.tq=t; }
        }
        int n=t+1;
        ring[t%period]=z;
        if(dim) {
            window=(window&((1<<20)-1))*2+b;
            if(t>=20 && !legal[window]) s.margins(ring[(t-18)%period]);
        }
        d.advance(z,b);
        if(stop>=0) {
            check(b==word[t-(stop-period)],"extra 104 letters");
            if(n==stop) { e.n=n;break; }
            continue;
        }
        while(matched && b!=word[matched]) matched=failure[matched-1];
        if(word[matched]==b) ++matched;
        if(matched!=period) continue;
        matched=failure[period-1];
        if(e.tq<0) continue;
        Site start=ring[n%period];
        int a=orientation(start,z);
        if(previous==n-period) {
            check(a==ax,"drift changed");++count;
        } else {
            count=1;ax=a;
            ceiling=std::max({0,s.p.height(a),s.q.height(a)});
            for(const auto& old:first) {
                if(old.tick>=n-period) break;
                ceiling=std::max(ceiling,old.p.height(a));
            }
        }
        previous=n;
        if(count>=3 && start.height(a)>ceiling) {
            e.axis=a;e.B=z.height(a);stop=n+period;
        }
    }
    check(0<=e.tp && e.tp<e.tq && e.tq<e.n && e.B>0,"uncertain parent");
    return e;
}

struct Root {
    Site z;int tick;
    int d=0;
    std::array<Shift,3> m{};
    void push(Shift s) { check(d<3,"fourth free displacement");m[d++]=s; }
};
struct Counts { I rows=0,pre=0,outside=0,slab=0,far=0; };
Counts stats[5][1024];
struct Classes {
    std::vector<Root> root[5];
    Counts n;
    void partition(const Parent& s,const End& e,bool save) {
        n={1,e.n,0,0,0};
        for(auto& r:root) r.clear();
        std::array<Read,22> far{};
        int nf=0;
        for(const Read& v:first) if(v.tick>e.tq) {
            int h=v.p.height(e.axis);
            if(h<e.B) add(s,e,v,false,save);
            else if(h<e.B+4) {
                check(nf<22,"far overflow");far[nf++]=v;
            }
        }
        check(nf==22,"far deficit");
        for(const Read& v:far) add(s,e,v,true,save);
        for(int f=0;f<5;f++) if(dimensions[f]==dim) {
            auto& a=stats[f][group%parts[f]];
            a.rows+=n.rows;a.pre+=n.pre;
            a.outside+=n.outside;a.slab+=n.slab;a.far+=n.far;
        }
    }
    void add(const Parent& s,const End& e,Read v,bool far,bool save) {
        int hit=-1;
        for(int j=0;j<dim;j++) {
            int delta=v.p.height(s.move[j].a)-s.line[j];
            if(delta>=0 && delta<4) {
                check(hit<0 && !far,"ambiguous split or a far point in a strip");hit=j;
            }
        }
        if(far) ++n.far;
        else if(hit>=0) ++n.slab;
        else ++n.outside;
        if(!save) return;
        int f=dim==0 ? int(far) : dim==1 ? (far||hit>=0 ? 3 : 2) : 4;
        Root r{v.p,v.tick};
        for(int j=0;j<dim;j++) {
            Shift m=s.move[j];
            if(j==hit) r.push({m.a,m.mask+4});
            if(v.p.height(m.a)>=s.line[j]+4) m.mask+=4;
            r.push(m);
        }
        if(far) r.push({e.axis,4});
        check((f==0&&r.d==0) || ((f==1||f==2)&&r.d==1) || (f>=3&&r.d>=2),"dimension");
        root[f].push_back(r);
    }
    const Root& select(int id) const {
        const auto& a=root[family];
        if(family==0) {
            auto p=std::lower_bound(a.begin(),a.end(),id,
                [](const Root& r,int t){return r.tick<t;});
            check(p!=a.end() && p->tick==id,"not a near contact time");return *p;
        }
        check(id>=0 && id<int(a.size()),"bad root index");
        return a[id];
    }
} classes;

// Six integer coordinates and at most three columns. Recover the original
// parameters even for coordinates subsequently frozen by face recursion.
using Vec=std::array<int,3>;
using Matrix=std::array<Vec,3>;
I determinant(const Matrix& m,int d) {
    if(d==1) return m[0][0];
    if(d==2) return I(m[0][0])*m[1][1]-I(m[0][1])*m[1][0];
    I v=0;
    for(int j=0;j<3;j++) {
        int a=(j+1)%3,b=(j+2)%3;
        v+=I(m[0][j])*(I(m[1][a])*m[2][b]-I(m[1][b])*m[2][a]);
    }
    return v;
}
Triple displaced(Triple origin,const Root& r,const Vec& h) {
    for(int i=0;i<r.d;i++) for(int j=0;j<3;j++) if((r.m[i].mask>>j)&1)
        origin[j].shift(r.m[i].a,h[i]);
    return origin;
}
Vec solve(const Triple& origin,const Triple& actual,const Root& r) {
    Vec a[6]{};
    int b[6];
    for(int i=0;i<3;i++) {
        b[2*i]=actual[i].u-origin[i].u;b[2*i+1]=actual[i].v-origin[i].v;
        for(int j=0;j<r.d;j++) if((r.m[j].mask>>i)&1) {
            int axis=r.m[j].a;
            a[2*i+std::abs(axis)-1][j]=axis>0 ? 4 : -4;
        }
    }
    for(int subset=1;subset<64;subset++) {
        Matrix m{};Vec values{},h{};int n=0;
        for(int i=0;i<6;i++) if((subset>>i)&1) {
            if(n<r.d) { m[n]=a[i];values[n]=b[i]; }
            ++n;
        }
        if(n!=r.d) continue;
        I den=determinant(m,r.d);
        if(!den) continue;
        for(int j=0;j<r.d;j++) {
            Matrix u=m;
            for(int i=0;i<r.d;i++) u[i][j]=values[i];
            I num=determinant(u,r.d);
            check(num%den==0 && num/den>=0 && num/den<=64,"nonintegral or out-of-range step");
            h[j]=int(num/den);
        }
        check(displaced(origin,r,h)==actual,"inconsistent seed coordinates");
        return h;
    }
    throw std::runtime_error("dependent original directions");
}

// Enumerate just the at-most-six orders of deleting frozen dimensions.
// A deleted direction must have count <64 when removed.
struct Region { Vec h{}; int free_mask=0; };
bool reachable(const Root& r,const Region& u,Vec indices,int n,
               const std::vector<Shift>& active) {
    if(n==int(active.size())) {
        for(int j=0;j<n;j++) if(!(r.m[indices[j]]==active[j])) return false;
        return true;
    }
    for(int j=0;j<n;j++) if(!(u.free_mask>>indices[j]&1)) {
        auto q=indices;q[j]=q[n-1];
        if(reachable(r,u,q,n-1,active)) return true;
    }
    return false;
}
bool overlap(const Region& a,const Region& b,int d) {
    for(int i=0;i<d;i++) {
        if(!(a.free_mask>>i&1) && a.h[i]<b.h[i]) return false;
        if(!(b.free_mask>>i&1) && b.h[i]<a.h[i]) return false;
    }
    return true;
}
I contact_steps=0;
int max_contact=-1;
void contact(const Triple& seed,const End& e,const Root& r,const Region& u) {
    for(Site a:seed) {
        check(cell(a)==0,"collision or uncleared board");cell(a)=1;
    }
    int when[3]={e.tp,e.tq,r.tick};
    int i=0;
    Direction d;
    Site p;
    for(int tick=0;;tick++) {
        check(tick<100000000,"third-contact step guard");
        int before=visit(p,tick);
        if(before==1) {
            check(p==seed[i],"current first-visit order is not P,Q,Z");
            int delta=tick-when[i];
            check(delta>=0 && delta%period==0,"contact clock not extended by whole periods");
            bool no_shift=u.h==Vec{};
            if(no_shift || family==1)
                check(delta==((i==2 && family==1)?period*u.h[0]:0),"fixed-parent clock mismatch");
            ++i;
            if(i==3) {
                contact_steps+=I(tick)+1;
                max_contact=std::max(max_contact,tick);
                break;
            }
        }
        d.advance(p,before&1);
    }
    clear_board();
}
Triple sites(const std::vector<int>& a,int k) {
    return {cart(a[k],a[k+1]),cart(a[k+2],a[k+3]),cart(a[k+4],a[k+5])};
}
std::map<std::pair<int,int>,std::vector<Region>> prior;
std::vector<std::string> handoff;
void review(const Parent& p,const End& e) {
    family=get();serial=get();
    check(0<=family && family<5 && dimensions[family]==dim && serial>=0,"family or serial");
    int size=get();
    check(size>=9 && size<=16,"length of U");
    std::vector<int> a(size);
    for(int& x:a) x=get();
    check(a[0]==group,"wrong U parent");
    int id=a[1];
    const Root& r=classes.select(id);
    Triple original={p.p,p.q,r.z},actual=original;
    Region u;
    std::vector<Shift> active;
    if(family==0) {
        check(size==9 && sites(a,2)==original && 0<=a[8] && a[8]<=800000,"wrong fixed point");
    } else if(family<=2) {
        check(size==12 && sites(a,5)==original,"wrong unshifted ray");
        check(a[2]>=0 && a[2]<=64 && (a[11]==0 || (a[11]==1 && a[2]==64)),"wrong degree or flag");
        check(Shift{a[3],a[4]}==r.m[0],"wrong ray axis or mask");
        u.h[0]=a[2];u.free_mask=1;active.push_back(r.m[0]);
        actual=displaced(original,r,u.h);
    } else {
        int why=a[2],d=a[3];
        check((why==1 || why==2) && 1<=d && d<=r.d && size==10+2*d,"wrong surface dimension");
        actual=sites(a,4);
        u.h=solve(original,actual,r);
        for(int j=0;j<d;j++) {
            Shift s{a[10+2*j],a[11+2*j]};
            auto t=std::find(r.m.begin(),r.m.begin()+r.d,s);
            check(t!=r.m.begin()+r.d,"unknown shift");
            int b=1<<int(t-r.m.begin());
            check(!(u.free_mask&b),"duplicate surviving shift");
            u.free_mask|=b;active.push_back(s);
        }
        check(reachable(r,u,{0,1,2},r.d,active),"unreachable frozen order");
        int max_live=0;
        for(int j=0;j<r.d;j++) {
            if(u.free_mask>>j&1) max_live=std::max(max_live,u.h[j]);
            else check(u.h[j]<64,"cannot freeze degree 64");
        }
        check(why!=2 || max_live==64,"no saturated active direction");
        check(why!=1 || d==r.d || max_live>0,"simulation failed on a reused face");
    }
    auto& older=prior[{family,id}];
    for(const Region& v:older) check(!overlap(v,u,r.d),"overlapping deferred regions");
    older.push_back(u);
    contact(actual,e,r,u);
    // Emit the *verified* tuple, not the raw U, for the Python side to bind
    // to the header of the residual proof file. Never trust stdout ordering.
    std::ostringstream out;
    out<<"H "<<family<<' '<<group%parts[family]<<' '<<serial<<' '<<active.size();
    for(Site x:actual) {
        check((x.u-x.v)%2==0,"nonlattice site");
        out<<' '<<(x.u+x.v)/2<<' '<<(x.u-x.v)/2;
    }
    for(Shift s:active) out<<' '<<s.a<<' '<<s.mask<<" 1";
    handoff.push_back(out.str());
}

void run() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);
    std::string tag;
    check(bool(std::cin>>tag) && tag=="CONTACT1","expected CONTACT1");
    int full=get();
    check(full==0 || full==1,"mode");
    derive_word();
    I pair_steps=0;
    int rows=0,last_d=-1,last_g=-1;
    for(;;) {
        dim=get();
        if(dim==-1) break;
        group=get();family=serial=-1;
        check(0<=dim && dim<3 && 0<=group && group<sizes[dim],"parent out of bounds");
        check(dim>last_d || (dim==last_d && group>last_g),"groups not strictly increasing");
        last_d=dim;last_g=group;
        int requests=get();
        check(requests>=0 && (requests>0 || full),"missing U group");
        Parent p=parse_parent();
        End e=pair_trace(p);
        classes.partition(p,e,requests!=0);
        clear_board();
        pair_steps+=e.n;++rows;
        prior.clear();
        for(int j=0;j<requests;j++) review(p,e);
    }
    check(!(std::cin>>tag) && std::cin.eof(),"trailing bytes");
    for(const auto& s:handoff) std::cout<<s<<'\n';
    if(full) for(int f=0;f<5;f++) for(int j=0;j<parts[f];j++) {
        const auto& a=stats[f][j];
        if(a.rows) std::cout<<"A "<<f<<' '<<j<<' '<<a.rows<<' '<<a.pre<<' '
                             <<a.outside<<' '<<a.slab<<' '<<a.far<<'\n';
    }
    std::cout<<"OK "<<rows<<' '<<pair_steps<<' '<<handoff.size()
             <<' '<<contact_steps<<' '<<max_contact<<'\n';
    std::cout.flush();check(bool(std::cout),"stdout error");
}
}
int main() {
    try { run(); return 0; }
    catch(const std::exception& e) {
        std::cerr<<"Rejected d="<<dim<<" group="<<group<<" family="<<family
                 <<" U#="<<serial<<" ("<<e.what()<<")\n";
        return 1;
    }
}
