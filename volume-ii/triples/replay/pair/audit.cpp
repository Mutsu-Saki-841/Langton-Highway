// A second proof of the ordered two-site input. C++17, no project headers.
// Read only the three final packed inputs. Invert them in independently
// reconstructed contact charts. Do not read the original subdivision rules.
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstdlib>
#include <cstring>
#include <fstream>
#include <iostream>
#include <tuple>
#include <map>
#include <stdexcept>
#include <string>
#include <utility>
#include <vector>

namespace {
using I = std::int64_t;
using Exponent = std::array<int,2>;
constexpr int N[3] = {2274567,82675,506};
constexpr int cycle = 104, blankCut = 13097;
constexpr char shown[] =
    "1011000011011000011000011010000101111000010010000111"
    "1010000100001111010000101100111100110000110010110110";
static_assert(sizeof(shown)==cycle+1);
const char* part = "setup";
int parentID = -1, fileID = -1, rowID = -1;
void need(bool ok, const char* why) {
    if(!ok) throw std::runtime_error(why);
}
struct Point {
    // u=x+y, v=x-y. A unit on an axis adds four in its signed coordinate.
    int u=0, v=0;
    int height(int a) const {
        const int w = std::abs(a)==1 ? u : v;
        return a>0 ? w : -w;
    }
    Point moved(int a, int k) const {
        Point p=*this;
        (std::abs(a)==1?p.u:p.v) += (a>0?4:-4)*k;
        return p;
    }
    bool operator==(Point z) const {return u==z.u && v==z.v;}
    bool operator<(Point z) const {return u==z.u ? v<z.v : u<z.u;}
};
Point cart(int x,int y) {return {x+y,x-y};}
std::ostream& operator<<(std::ostream& f,Point p) {
    return f << '(' << (p.u+p.v)/2 << ',' << (p.u-p.v)/2 << ')';
}
using Sites=std::array<Point,2>;
int direction(Point x, Point y) {
    for(int a:{1,-1,2,-2}) if(x.moved(a,1)==y) return a;
    throw std::runtime_error("wrong full-period displacement");
}
struct Gap {int axis=0, mask=0, c=0;};
struct Plan {int dim=0; Sites seed{}; Gap gap[2]{};};
int side(Point p,Gap g) {
    int r=p.height(g.axis)-g.c;
    need(r<=-11 || r>=14,"point within forbidden cut margin");
    return r>=14;
}
void check_seeds(const Plan& t,int count) {
    if(count==2) need(!(t.seed[0]==t.seed[1]),"coincident seeds");
    for(int j=0;j<t.dim;j++) {
        auto g=t.gap[j];
        need(1<=std::abs(g.axis) && std::abs(g.axis)<=2 && g.c>=11 &&
             g.mask>0 && g.mask<(1<<count),"bad signed cut or mask");
        need(!side({},g),"origin not low");
        for(int i=0;i<count;i++)
            need(side(t.seed[i],g)==((g.mask>>i)&1),"seed on wrong cut side");
    }
    if(t.dim==2 && std::abs(t.gap[0].axis)==std::abs(t.gap[1].axis)) {
        auto a=t.gap[0], b=t.gap[1];
        if(a.axis==b.axis) {
            if(a.c>b.c) std::swap(a,b);
            need(a.c+25<=b.c && a.mask!=b.mask && (a.mask&b.mask)==b.mask,
                 "parallel cuts not separated by a seed");
        } else need(!(a.mask&b.mask),"opposite cuts share a seed");
    }
}

// Input records have explicit little-endian semantics, independent of the ABI.
class Input {
    int d;
    std::ifstream in;
public:
    Input(const char* path,int dimension):d(dimension),in(path,std::ios::binary) {
        fileID=d; rowID=-1;
        need(bool(in),"cannot open pair table");
        in.seekg(0,std::ios::end);
        need(in.tellg()==std::streamoff(20)*N[d],"unexpected table size");
        seek(0);
    }
    void seek(int n) {
        need(n>=0 && n<=N[d],"seek outside table");
        in.seekg(std::streamoff(20)*n);need(bool(in),"seek failed");
    }
    Plan read(int index) {
        fileID=d;rowID=index;
        need(index>=0 && index<N[d] && in.tellg()==std::streamoff(20)*index,
             "misaligned input cursor");
        char record[20];
        need(bool(in.read(record,20)),"short plan record");
        auto val=[&](int i){
            int a=static_cast<unsigned char>(record[2*i]);
            int b=static_cast<unsigned char>(record[2*i+1]);
            return a+256*(b<128?b:b-256);
        };
        Plan t; t.dim=d;
        for(int j=0;j<2;j++) {
            t.seed[j]=cart(val(2*j),val(2*j+1));
            auto& g=t.gap[j];g={val(4+3*j),val(5+3*j),val(6+3*j)};
            if(j>=d) need(!g.axis && !g.mask && !g.c,"nonzero unused fields");
        }
        check_seeds(t,2);
        return t;
    }
};

// Exact period and projection checks. A 32-bit suffix is only a prefilter.
unsigned char W[3*cycle];
std::uint32_t tag=0;
std::vector<unsigned char> legal(1<<21);
std::uint32_t append32(std::uint32_t previous,int bit) {
    return ((previous&0x7fffffffU)<<1)|std::uint32_t(bit);
}
void prepare() {
    for(int i=0;i<3*cycle;i++) W[i]=static_cast<unsigned char>(shown[i%cycle]-'0');
    for(int i=cycle-32;i<cycle;i++) tag=append32(tag,W[i]);
    const Point dirs[]={{1,-1},{1,1},{-1,1},{-1,-1}};
    std::vector<bool> used(1<<20);
    int pairs=0;
    for(int j=0;j<cycle;j++) {
        int key=0;
        for(int i=0;i<20;i++) key=2*key+W[j+i];
        need(!used[key],"ambiguous length-20 phase");
        used[key]=true;legal[2*key+W[j+20]]=1;
        pairs|=1<<(2*W[j]+W[j+1]);
        for(int initial=0;initial<4;initial++) {
            int dir=initial;
            Point v[cycle+1]{};
            for(int i=0;i<cycle;i++) {
                dir=(dir+(W[j+i]?3:1))%4;
                v[i+1]={v[i].u+dirs[dir].u,v[i].v+dirs[dir].v};
            }
            int a=direction({},v[cycle]);
            need(dir==initial,"period did not restore heading");
            int lo=0,hi=0;
            for(int i=0;i<cycle;i++) {
                const int f=v[i].height(a), r=v[i].height(3-std::abs(a));
                need(f>=-9 && (j || (0<=f && f<=10)),"period drawdown or profile");
                lo=std::min(lo,r);hi=std::max(hi,r);
            }
            need(hi-lo<=10,"transverse range");
        }
    }
    need(pairs==15,"missing length-two words");
}

// One physical simulator for the blank, the single-site chart origins and
// the optional full two-site bound. No old two-site trace is used.
constexpr int width=8192, radius=width/2, origin=radius*(width+1);
constexpr int move[4]={1-width,1+width,-1+width,-1-width};
constexpr int cap=3000000;
std::vector<unsigned char> ink(std::size_t(width)*width), bits(cap);
std::vector<int> path(cap+1), first;
Point at(int t) {
    const int z=path[t];
    return {z%width-radius,z/width-radius};
}
int address(Point p) {
    need(std::abs(p.u)<radius && std::abs(p.v)<radius,"seed outside grid");
    return origin+p.u+width*p.v;
}
struct End {
    int E, A, axis, maximum, stop;
    std::array<int,2> visits;
};
I logical_steps=0;
End simulate(const Sites& seed,int count) {
    first.clear();
    for(int i=0;i<count;i++) {
        int z=address(seed[i]);
        need(!ink[z],"collision or stale seed"); ink[z]=1;
    }
    int t=0,z=origin,h=0,touched=0;
    std::array<int,2> when{-1,-1};
    std::uint32_t last=0;
    int E=-1,A=-1,a=0,peak=0,previous=-1;
    auto step=[&]() {
        if(!(t&31)) {
            // Both coordinates change by exactly one per step.
            need(std::abs(z%width-radius)<=radius-33 &&
                 std::abs(z/width-radius)<=radius-33,"path outside grid");
        }
        path[t]=z;
        const int old=ink[z], b=old&1;
        if(count<2 && old<2) first.push_back(t);
        if(old==1) {
            need(touched<count && z==address(seed[touched]),"wrong first contact order");
            when[touched++]=t;
        }
        ink[z]=static_cast<unsigned char>(2+(b^1));
        bits[t++]=static_cast<unsigned char>(b);
        h=(h+(b?3:1))&3;
        z+=move[h];last=append32(last,b);
    };
    bool accepted=false;
    while(t<cap) {
        step();
        if(last!=tag || t<3*cycle || touched!=count ||
           std::memcmp(bits.data()+t-3*cycle,W,3*cycle)!=0) continue;
        path[t]=z;
        // Recover the earliest compatible tail by an exact backward comparison.
        const int axis=direction(at(t-cycle),at(t));
        if(previous<0 || previous+cycle!=t) {
            a=axis;
            E=t-3*cycle;
            while(E && bits[E-1]==bits[E-1+cycle]) --E;
            A=E+(t-E)%cycle;
            peak=0;
            for(int j=0;j<count;j++) peak=std::max(peak,seed[j].height(a));
            for(int j=0;j<A;j++) peak=std::max(peak,at(j).height(a));
        } else need(a==axis,"inconsistent adjacent periods");
        previous=t;
        if(at(t-cycle).height(a)>peak) {accepted=true;break;}
    }
    need(accepted && E>=0 && A>=E && A+3*cycle<=t,"no clean period by step guard");
    int cut=t;
    if(count<2) {
        // Choose the time cut in the article by direct strict inequalities.
        cut=count ? A+7*cycle : blankCut;
        if(count) while(at(A).height(a)+4*((cut-A)/cycle)<=peak+20) cut+=cycle;
        need(cut>=A+7*cycle && (cut-A)%cycle==0 && cut+cycle<=cap,
             "bad time cut");
        while(t<cut+cycle) {
            step();
            need(bits[t-1]==W[(t-1-A)%cycle],"continuation at time cut");
        }
        path[t]=z;
        need(at(cut).height(a)>peak+20 && (!count || cut>when[0]),"unclean time cut");
        if(!count) need(E==9977 && A==9977 && a==-1,"wrong blank orbit");
    }
    logical_steps+=t;
    for(int i=0;i<t;i++) ink[path[i]]=0;
    return {E,A,a,peak,cut,when};
}

int crossings(const Plan& plan,const End& e) {
    if(!plan.dim) return 0;
    // All starts at or after E are legal. An illegal start i marks time i+2.
    int side0[2]={},changes=0,latest=-1;
    int code=0;
    for(int i=0;i<20;i++) code=2*code+bits[i];
    for(int i=0;i<e.E;i++) {
        code=((code&0xfffff)<<1)+bits[i+20];
        if(legal[code]) continue;
        latest=i;
        const Point p=at(i+2);
        for(int j=0;j<plan.dim;j++) {
            int next=side(p,plan.gap[j]);
            changes+=next!=side0[j];side0[j]=next;
        }
    }
    need(latest==e.E-1,"last bad start did not encode entry time");
    return changes;
}

// Every first visit in the cut period starts an infinite family. Earlier
// visits have one representative each. The map is inverted by the transverse
// coordinate and the residue of signed forward height modulo four.
struct SiteBase {Point place;int tick;bool ray;};
struct Index {
    int axis;
    std::vector<SiteBase> base;
    std::map<Point,int> finite;
    std::map<std::pair<int,int>,int> tail;
    std::pair<int,int> line(Point p) const {
        int h=p.height(axis);
        return {p.height(3-std::abs(axis)),(h%4+4)%4};
    }
    Index(const End& e,int after):axis(e.axis) {
        constexpr int offsets[]={13,14,15,27,28,29,32,38,45,46,47,55,
                                 56,57,60,61,62,70,71,72,75,89};
        int nr=0;
        for(int t:first) if(t>after && t<e.stop+cycle) {
            int j=int(base.size());Point p=at(t);
            bool ray=t>=e.stop;
            if(ray) {
                need(nr<22 && t-e.stop==offsets[nr],"first-visit offsets");
                need(tail.emplace(line(p),j).second,"duplicate ray coset");
                need(p.height(axis)>e.maximum+20,"ray too close to old footprint");
                ++nr;
            } else need(finite.emplace(p,j).second,"duplicate finite site");
            base.push_back({p,t,ray});
        }
        need(nr==22,"missing first-visit ray");
        for(auto x:finite) {
            auto it=tail.find(line(x.first));
            need(it==tail.end() ||
                 x.first.height(axis)<base[it->second].place.height(axis),
                 "finite site on forward ray");
        }
    }
    std::pair<int,int> find(Point p) const {
        auto s=finite.find(p);
        if(s!=finite.end()) return {s->second,0};
        auto r=tail.find(line(p));
        need(r!=tail.end(),"coordinate outside first-visit support");
        Point b=base[r->second].place;
        int n=(p.height(axis)-b.height(axis))/4;
        need(n>=0 && b.moved(axis,n)==p,"coordinate behind first-visit ray");
        return {r->second,n};
    }
};

// A plan represents a Cartesian product of singletons and upper rays, in
// the coordinates of one original chart. Mixed first differences are finitely
// supported. Their exact sum must be one delta at the origin of each chart.
struct Difference {
    std::map<Exponent,I> coeff;
    void add(Exponent start,int dim,int live) {
        need(0<=dim && dim<=2 && 0<=live && live<(1<<dim),"bad support");
        for(int s=0;s<(1<<dim);s++) if(!(s&live)) {
            Exponent point=start;
            int sign=1;
            for(int j=0;j<dim;j++) if((s>>j)&1) {++point[j];sign=-sign;}
            auto pos=coeff.try_emplace(point,0).first;
            pos->second+=sign;
            if(!pos->second) coeff.erase(pos);
        }
    }
    bool full() const {
        return coeff.size()==1 && coeff.begin()->first==Exponent{0,0} &&
               coeff.begin()->second==1;
    }
};
void check_difference_rule() {
    Difference d;
    // Split N^2 at x=1, and split the right part at y=1.
    d.add({0,0},2,2);d.add({1,0},2,1);
    need(!d.full(),"undetected missing quadrant");
    d.add({1,1},2,3);
    need(d.full(),"valid partition rejected");
    d.add({4,5},2,0);
    need(!d.full(),"undetected duplicate point");
}
struct Tile {
    int dim=0;
    std::array<std::pair<int,int>,2> motion{};
    void axis(int a,int m) {
        need(dim<2,"third parameter in a pair chart");
        motion[dim++]={a,m};
    }
    void check(const Plan& row,Point p,Point q,Exponent h,Difference& sum) const {
        Sites base{p,q};
        for(int j=0;j<dim;j++) {
            need(h[j]>=0,"negative chart parameter");
            auto [a,m]=motion[j];
            for(int k=0;k<2;k++) if((m>>k)&1) base[k]=base[k].moved(a,h[j]);
        }
        need(row.seed==base,"wrong inverse coordinate");
        int live=0;
        for(int j=0;j<row.dim;j++) {
            const auto& g=row.gap[j];
            int i=0;
            while(i<dim && motion[i]!=std::make_pair(g.axis,g.mask)) ++i;
            need(i<dim && !(live&(1<<i)),"unknown or repeated chart direction");
            live|=1<<i;
        }
        sum.add(h,dim,live);
    }
};
struct TableCursor {
    Input& data;
    const Index& blank;
    int d, pos=0, owner=-1, distance=-1;
    Plan record{};
    TableCursor(Input& input,const Index& idx,int which):data(input),blank(idx),d(which) {}
    void next() {
        if(pos==N[d]) {owner=-1;return;}
        record=data.read(pos++);
        std::tie(owner,distance)=blank.find(record.seed[0]);
    }
    // Binary search is used only in SAMPLE mode. The full proof streams
    // every record and rejects any out-of-order group or leftover record.
    void sample_start(int wanted) {
        int l=0,r=N[d];
        while(l<r) {
            int m=l+(r-l)/2;
            data.seek(m);
            if(blank.find(data.read(m).seed[0]).first<wanted) l=m+1;
            else r=m;
        }
        pos=l;data.seek(pos);next();
    }
};
struct Cover {
    I classes[3]{}, accepted[3]{}, codes[7]{};
    int maxE=0,maxCut=0,maxCross=0;
    void audit(const SiteBase& p,TableCursor* cursor) {
        fileID=rowID=-1;
        Plan one;
        one.seed[0]=p.place;
        if(p.ray) {
            one.dim=1;
            // These are candidate margins, never accepted without a check.
            one.gap[0]={-1,1,p.place==cart(-77,-58)?36:32};
        }
        check_seeds(one,1);
        End e=simulate(one.seed,1);
        need(e.visits[0]==p.tick,"single-site time not the blank first visit");
        int a=crossings(one,e);
        need(a<=2 && e.E<=106258 && e.stop<=107090,"single-site bound exceeded");
        maxE=std::max(maxE,e.E);maxCut=std::max(maxCut,e.stop);
        maxCross=std::max(maxCross,a);
        Index later(e,p.tick);
        std::vector<Tile> chart(later.base.size());
        std::vector<Difference> sum(later.base.size());
        const int c=one.gap[0].c;
        for(std::size_t j=0;j<later.base.size();j++) {
            SiteBase q=later.base[j];
            Tile& tile=chart[j];
            if(!p.ray) ++codes[int(q.ray)];
            else {
                const int h=q.place.height(-1);
                if(h<c) {
                    tile.axis(-1,1); ++codes[q.ray?5:2];
                    if(q.ray) need(e.axis!=-1,"a low ray can enter the movable band");
                } else if(h>=c+4) {
                    tile.axis(-1,3); ++codes[q.ray?6:3];
                    if(q.ray) need(e.axis!=1,"a high ray can enter the movable band");
                } else {
                    need(!q.ray,"a second-site ray starts in the movable band");
                    tile.axis(-1,1);tile.axis(-1,3); ++codes[4];
                }
            }
            if(q.ray) tile.axis(e.axis,2);
            ++classes[tile.dim];
        }
        for(int d=0;d<3;d++) {
            auto& stream=cursor[d];
            while(stream.owner==parentID) {
                fileID=d;rowID=stream.pos-1;
                const Plan& row=stream.record;
                int n=stream.distance;
                need(p.ray || !n,"fixed parent moved");
                // Fold the second site back before looking up its first visit.
                const Point actual=row.seed[1];
                int j=0;
                if(p.ray && actual.height(-1)>=c)
                    j=std::min(n,(actual.height(-1)-c)/4);
                const Point folded=actual.moved(-1,-j);
                auto [ix,k]=later.find(folded);
                const SiteBase& q=later.base[ix];
                Exponent h{0,0};
                int r=0;
                if(p.ray) {
                    int level=q.place.height(-1);
                    if(c<=level && level<c+4) {h[r++]=n-j;h[r++]=j;}
                    else {
                        need(j==(level<c?0:n),"exterior site copied by wrong amount");
                        h[r++]=n;
                    }
                }
                if(q.ray) {need(r<2,"too many coordinates");h[r++]=k;}
                need(r==chart[ix].dim,"wrong recovered chart dimension");
                chart[ix].check(row,p.place,q.place,h,sum[ix]);
                ++accepted[d];
                stream.next();
            }
            need(stream.owner<0 || stream.owner>parentID,"plans not grouped by first site");
        }
        for(std::size_t i=0;i<sum.size();i++) if(!sum[i].full()) {
            std::cerr<<"unbalanced chart P="<<p.place<<" Q="<<later.base[i].place
                     <<" dimension="<<chart[i].dim<<'\n';
            throw std::runtime_error("missing or overlapping parameter cells");
        }
    }
};
void cover(Input& d0,Input& d1,Input& d2,bool sample) {
    part="ordered cover"; parentID=fileID=rowID=-1;
    logical_steps=0;
    End w=simulate({},0);
    Index blank(w,-1);
    need(blank.base.size()==2058 && blank.finite.size()==2036,"blank inventory");
    TableCursor inputs[]={{d0,blank,0},{d1,blank,1},{d2,blank,2}};
    Cover r;
    if(!sample) for(auto& u:inputs) {u.data.seek(0);u.next();}
    int done=0;
    for(int i=0;i<2058;i++) {
        if(sample && i!=0 && i!=2055 && i!=2057) continue;
        parentID=i;
        if(sample) for(auto& u:inputs) u.sample_start(i);
        r.audit(blank.base[i],inputs);
        ++done;
    }
    if(!sample) {
        constexpr I counts[]={1883320,44792,1130,24897,22,22,462};
        for(int i=0;i<7;i++) need(r.codes[i]==counts[i],"class total mismatch");
        for(int d=0;d<3;d++) {
            need(inputs[d].pos==N[d] && inputs[d].owner<0 &&
                 r.accepted[d]==N[d],"table not exhausted");
        }
        need(r.classes[0]==1883320 && r.classes[1]==70819 &&
             r.classes[2]==506,"dimension total mismatch");
    }
    std::cout<<(sample?"SAMPLE ":"")<<"blank E="<<w.E<<" fixed=2036 rays=22"
             <<" one-site origins="<<done<<" largest E="<<r.maxE
             <<" largest U="<<r.maxCut<<" finite crossings="<<r.maxCross<<'\n';
    std::cout<<"chart types:";for(I n:r.codes) std::cout<<' '<<n;
    std::cout<<"\noriginal dimensions:";for(I n:r.classes) std::cout<<' '<<n;
    std::cout<<"\ncovered input rows:";for(I n:r.accepted) std::cout<<' '<<n;
    std::cout<<"\nblank and one-site steps "<<logical_steps<<'\n'<<std::flush;
}

void replay(Input& data,int d,bool sample) {
    part="base bounds";parentID=-1;fileID=d;rowID=-1;
    logical_steps=0;
    int maxE=-1,maxC=-1,indexE=-1,indexC=-1;
    I freq[6]{};
    const int limit=sample?4:N[d];
    data.seek(0);
    for(int j=0;j<limit;j++) {
        int i=sample ? int(I(j)*(N[d]-1)/(limit-1)) : j;
        if(sample) data.seek(i);
        auto row=data.read(i);
        const End t=simulate(row.seed,2);
        need(t.visits[0]>=0 && t.visits[0]<t.visits[1],"pair contacts");
        int k=crossings(row,t);
        if(t.E>267793 || k>5) {
            std::cerr<<"P="<<row.seed[0]<<" Q="<<row.seed[1]
                     <<" E="<<t.E<<" crossings="<<k<<'\n';
            throw std::runtime_error("pair bound exceeded");
        }
        ++freq[k];
        if(t.E>maxE) {maxE=t.E;indexE=i;}
        if(k>maxC) {maxC=k;indexC=i;}
        if((j+1)%100000==0)
            std::cerr<<"d"<<d<<' '<<j+1<<'/'<<limit<<" complete\n";
    }
    std::cout<<(sample?"SAMPLE ":"")<<"d"<<d<<" rows="<<limit
             <<" steps="<<logical_steps<<" max E="<<maxE<<" at "<<indexE
             <<" max finite crossings="<<maxC<<" at "<<indexC<<"\n"
             <<"counts by crossing sum [0..5]:";
    for(I v:freq) std::cout<<' '<<v;
    std::cout<<'\n'<<std::flush;
}
}

int main(int argc,char** argv) {
    try {
        need(argc==5,"usage: audit sample|cover|bounds|all d0.bin d1.bin d2.bin");
        std::string mode=argv[1];
        bool sample=mode=="sample";
        need(sample || mode=="cover" || mode=="bounds" || mode=="all","unknown mode");
        prepare();
        check_difference_rule();
        Input d0(argv[2],0),d1(argv[3],1),d2(argv[4],2);
        if(mode!="bounds") cover(d0,d1,d2,sample);
        if(mode!="cover") {
            replay(d0,0,sample);replay(d1,1,sample);replay(d2,2,sample);
        }
        std::cout<<"OK "<<mode<<'\n';
        if(sample) std::cout<<"SAMPLE ONLY. No claim of exhaustive verification.\n";
        return 0;
    } catch(const std::exception& ex) {
        std::cerr<<"REJECT: "<<part<<" parent="<<parentID<<" table="<<fileID
                 <<" row="<<rowID<<" "<<ex.what()<<'\n';
        return 1;
    }
}
