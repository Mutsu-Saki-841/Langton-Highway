// C++17 checker for the 1780 / 2324 cascade and an arbitrary number of
// intervening eighteen-period standard crossings. Adapted from our wave-cross verifier.
//
// cascadecheck INPUT WAVE [JOBS] [--contract]     INPUT may be "-" for stdin.
// Input:  x1 y1 x2 y2 x3 y3 E angle cut m (s t P)^m
// Output: id E phase R A B C g new_cut N5 ... N66 count lengths...
#include <algorithm>
#include <array>
#include <atomic>
#include <charconv>
#include <cstdint>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <limits>
#include <map>
#include <queue>
#include <set>
#include <sstream>
#include <stdexcept>
#include <string>
#include <thread>
#include <unordered_map>
#include <utility>
#include <vector>

namespace waves {
using namespace std;
constexpr int WLEN=104, BLOCK=1872, WAVE=1780, UPPER=5340, SECOND=2324;
constexpr int WIDTH=72, MAXE=10000000;
const string W="1011000011011000011000011010000101111000010010000111"
               "1010000100001111010000101100111100110000110010110110";
constexpr int DX[]={-1,-1,1,1};
constexpr int DY[]={-1,1,1,-1};
[[noreturn]] void fail(const string& why){throw runtime_error(why);}
inline void check(bool ok,const char*why){if(!ok) fail(why);}

// Reverse trie of standard 20-words, completed by suffix links. When
// scanning from right to left this yields the longest legal prefix up to
// length 20, and for a length-20 hit gives its unique forward phase.
struct Grammar {
    struct Node {int next[2]{},depth=0,fallback=0,phase=-1;};
    vector<Node> trie;
    string V,W2,V2,C,C2;
    array<int,67> rate{};
    // Obtain the second periodic word by a direct Cartesian walk from
    // its defining three black cells, independently of the candidate bank.
    static string second() {
        set<pair<int,int>> ink={{-326,-303},{-317,-307},{-293,-334}};
        int x=0,y=0,dx=0,dy=1;
        string word;
        for(int t=0;t<158111+SECOND;t++) {
            bool black=ink.erase({x,y})!=0;
            if(!black)ink.emplace(x,y);
            if(t>=158111)word+=char('0'+black);
            int u=dx;
            dx=black?-dy:dy;
            dy=black?u:-u;
            x+=dx;y+=dy;
        }
        return word;
    }
    explicit Grammar(const string& path) {
        ifstream f(path);
        string extra;
        check(bool(f>>V) && !(f>>extra) && f.eof(),"cannot read a single wave word");
        check(W.size()==WLEN && V.size()==WAVE,"period size");
        uint64_t hash=14695981039346656037ULL;
        for(unsigned char c:V) {
            check(c=='0'||c=='1',"nonbinary wave");
            hash=(hash^c)*1099511628211ULL;
        }
        check(hash==0xe6c9c61a0f1a217dULL,"unexpected wave");
        W2=W+W;V2=V+V;C=second();C2=C+C;
        hash=14695981039346656037ULL;
        for(unsigned char c:C) hash=(hash^c)*1099511628211ULL;
        check(hash==0xdb8560b0d97682b9ULL && C2.find(C,1)==SECOND,"wrong second wave");
        check(V2.find(V,1)==WAVE && W2.find(W,1)==WLEN,"nonprimitive period");
        trie.emplace_back();
        for(int phase=0;phase<WLEN;phase++) {
            int state=0;
            for(int j=19;j>=0;j--) {
                int letter=W2[phase+j]-'0';
                if(!trie[state].next[letter]) {
                    trie[state].next[letter]=int(trie.size());
                    trie.emplace_back();
                    trie.back().depth=20-j;
                }
                state=trie[state].next[letter];
            }
            check(trie[state].phase<0,"ambiguous phase");
            trie[state].phase=phase;
        }
        queue<int> work;
        for(int v:trie[0].next) if(v)work.push(v);
        while(!work.empty()) {
            int a=work.front();work.pop();
            for(int c=0;c<2;c++) {
                int &u=trie[a].next[c];
                int fallback=trie[trie[a].fallback].next[c];
                if(!u)u=fallback;
                else {trie[u].fallback=fallback;work.push(u);}
            }
        }
        for(int r=5;r<=66;r++) {
            for(int i=0;i<WAVE;i++)
                rate[r]+=3*int(W2.find(V2.data()+i,0,size_t(r))==string::npos);
            for(int i=0;i<SECOND;i++)
                rate[r]+=W2.find(C2.data()+i,0,size_t(r))==string::npos;
        }
        check(rate[5]==159 && rate[6]==729 && rate[46]==7626 &&
              rate[65]==7663 && rate[66]==UPPER+SECOND,"cascade increments");
    }
};

struct Point {
    int h,z;
    bool operator==(Point p)const{return h==p.h && z==p.z;}
    Point operator-(Point p)const{return {h-p.h,z-p.z};}
};

// h is the specified height. z uses its clockwise quarter turn.
// A white read sends a velocity (dh,dz) to (-dz,dh).
struct Board {
    using Block=array<uint64_t,64>;
    unordered_map<uint64_t,Block> ink;
    uint64_t last=~uint64_t(0);
    Block* current=nullptr;
    static uint64_t key(Point p) {
        return (uint64_t(uint32_t(p.h)>>6)<<32) | (uint32_t(p.z)>>6);
    }
    bool flip(Point p) {
        uint64_t k=key(p);
        if(k!=last) {last=k; current=&ink[k];}
        auto& word=(*current)[uint32_t(p.z)&63];
        uint64_t mask=uint64_t(1)<<(uint32_t(p.h)&63);
        bool was=(word&mask)!=0;
        word^=mask;
        return was;
    }
    bool read(Point p)const {
        auto it=ink.find(key(p));
        return it!=ink.end() && (((it->second[uint32_t(p.z)&63])>>(uint32_t(p.h)&63))&1);
    }
};

struct Span {int s,t,period;};
struct Seed {
    array<Point,3> sites;
    int E,angle,cut,A=numeric_limits<int>::min(),B=numeric_limits<int>::min(),C=0;
    vector<Span> spans;
    explicit Seed(const string& raw) {
        istringstream in(raw);
        auto next=[&](){
            string token;
            check(bool(in>>token),"missing integer");
            int value;
            const char* stop=token.data()+token.size();
            auto converted=from_chars(token.data(),stop,value);
            check(converted.ec==errc{} && converted.ptr==stop,"invalid integer");
            return value;
        };
        int x[3],y[3],m;
        for(int j=0;j<3;j++) {x[j]=next();y[j]=next();}
        E=next();angle=next();cut=next();m=next();
        check(E>=2*(UPPER+SECOND) && E<=MAXE,"E outside checker capacity");
        check(angle>=0 && angle<4 && cut>=1 && cut<=E,"bad angle or cut");
        check(m>=2 && m<=E/(2*BLOCK),"impossible crossing count");
        int a=DX[angle],b=DY[angle],high=0;
        for(int i=0;i<3;i++) {
            check(x[i]>=-E-BLOCK && x[i]<=E+BLOCK && y[i]>=-E-BLOCK && y[i]<=E+BLOCK,
                  "site out of reach");
            sites[i]={a*x[i]+b*y[i],b*x[i]-a*y[i]};
            for(int j=0;j<i;j++)check(!(sites[j]==sites[i]),"duplicate sites");
            if(sites[i].h>=cut+WIDTH) {
                high++;
                A=max({A,a*x[i],b*y[i]});
                B=max({B,-a*x[i],-b*y[i]});
            } else {
                check(sites[i].h<cut,"site in repeated slab");
                C=max({C,abs(x[i]),abs(y[i])});
            }
        }
        check(high>0,"no moving site");
        int prev=0,waves=0;
        for(int i=0;i<m;i++) {
            Span s{next(),next(),next()};
            if(s.period==UPPER) {check(waves==0,"first wave order");waves++;}
            else if(s.period==SECOND) {check(waves==1,"second wave order");waves++;}
            else check(s.period==BLOCK,"unsupported period");
            check(prev<=s.s && s.s<s.t && s.t<=E && s.t-s.s>=2*s.period,
                  "invalid span bounds");
            prev=s.t;
            spans.push_back(s);
        }
        string junk;
        check(!(in>>junk)&&in.eof(),"trailing fields");
        check(waves==2,"need both waves");
    }
};

struct Trace {
    string read;
    vector<Point> pos;
    Board board;
    int phase=-1;
    bool returning=false;
    int lowMax=0,highMin=numeric_limits<int>::max();

    void run(const Seed& s,const Grammar& lang) {
        int L=s.E+BLOCK;
        read.resize(L);pos.resize(L+1);
        for(auto p:s.sites) board.flip(p);
        Point p{0,0};
        int a=DY[s.angle],b=-DX[s.angle];
        for(int t=0;t<L;t++) {
            pos[t]=p;
            bool before=board.flip(p);
            read[t]=char('0'+before);
            int d=a;
            a=before?b:-b;
            b=before?-d:d;
            p.h+=a;p.z+=b;
        }
        pos[L]=p;
        for(auto site:s.sites)
            check(find(pos.begin(),pos.begin()+L,site)!=pos.begin()+L,"unvisited initial site");
        phase=rotation(lang.W2,s.E,WLEN);
        for(int t=0;t<BLOCK;t++)
            check(read[s.E+t]==W[(phase+t)%WLEN],"wrong permanent tail");
        check(read[s.E-1]!=W[(phase+WLEN-1)%WLEN],"E is not earliest");
        permanent(s);
        spans(s,lang);
    }

    int rotation(const string& cycle2,int s,int period)const {
        auto k=cycle2.find(read.data()+s,0,size_t(period));
        check(k<size_t(period),"not a cyclic rotation");
        return int(k);
    }

    // Let P be the final measured W footprint, d its displacement and C
    // the board AFTER the period. Recover the board BEFORE as C xor parity(P).
    // Compare C(p+d) with this old colour for all p in P + N d. On each
    // one-dimensional ray only a finite interval can have a nonzero colour.
    void permanent(const Seed& s) {
        int finish=s.E+BLOCK,begin=finish-WLEN;
        Point d=pos[finish]-pos[begin];
        check(abs(d.h)+abs(d.z)==4 && (!d.h || !d.z),"wrong terminal drift");
        // The last period has the same headings as the one just before it.
        check(pos[begin]-pos[begin-WLEN]==d &&
              pos[begin+1]-pos[begin]==pos[begin+1-WLEN]-pos[begin-WLEN],
              "wrong terminal heading");
        int side=(s.spans.size()%2)?1:-1;
        returning=side*d.h<0;
        int sign=(d.h+d.z)/4;
        auto f=[&](Point p){return sign*(d.h?p.h:p.z);};
        auto g=[&](Point p){return d.h?p.z:p.h;};
        auto lift=[&](int x,int y)->Point{return d.h?Point{sign*x,y}:Point{y,sign*x};};
        int hi=0;
        for(Point p:s.sites) hi=max(hi,f(p));
        for(int t=0;t<finish;t++) hi=max(hi,f(pos[t]));
        struct Lane {int lo=numeric_limits<int>::max(); vector<int> visits;};
        map<pair<int,int>,Lane> lanes;
        for(int t=begin;t<finish;t++) {
            int x=f(pos[t]),y=g(pos[t]);
            auto& v=lanes[{y,int(uint32_t(x)&3)}];
            v.lo=min(v.lo,x);
            v.visits.push_back(x);
        }
        check(lanes.size()==22,"wrong terminal lane count");
        for(auto& pair:lanes) {
            int y=pair.first.first;
            Lane& v=pair.second;
            vector<int> parity(((*max_element(v.visits.begin(),v.visits.end()))-v.lo)/4+1);
            for(int x:v.visits) parity[(x-v.lo)/4]^=1;
            bool now=board.read(lift(v.lo,y));
            for(int x=v.lo,j=0;x<=hi;x+=4,j++) {
                bool next=board.read(lift(x+4,y));
                bool toggled=j<int(parity.size())&&parity[j];
                check((now^toggled)==next,"infinite tail collides with earlier ink");
                now=next;
            }
        }
    }

    void spans(const Seed& s,const Grammar& lang) {
        for(Point p:s.sites) {
            if(p.h<s.cut)lowMax=max(lowMax,p.h);
            else highMin=min(highMin,p.h);
        }
        auto exterior=[&](int first,int stop,bool high) {
            for(int t=first;t<stop;t++) {
                int h=pos[t].h;
                if(high?h<s.cut+WIDTH:h>=s.cut) fail("wrong side at time "+to_string(t));
                if(high)highMin=min(highMin,h);
                else lowMax=max(lowMax,h);
            }
        };
        int last=0;
        bool high=false;
        for(auto b:s.spans) {
            exterior(last,b.s+b.period,high);
            exterior(b.t-b.period,b.t,!high);
            check(pos[b.s+b.period]-pos[b.s]==Point{high?-WIDTH:WIDTH,0},
                  "period displacement does not agree with side");
            check(pos[b.s+1+b.period]-pos[b.s+b.period]==pos[b.s+1]-pos[b.s],
                  "period does not restore heading");
            if(b.period!=BLOCK) {
                const string& base=b.period==UPPER?lang.V:lang.C;
                int k=rotation(b.period==UPPER?lang.V2:lang.C2,b.s,int(base.size()));
                for(int j=b.s;j<b.t;j++) {
                    check(read[j]==base[k],"wave mismatch");
                    if(++k==int(base.size()))k=0;
                }
            }
            // For W a stricter exact-maximal-match check is made in profile().
            high=!high;
            last=b.t;
        }
        exterior(last,s.E+BLOCK,high);
    }

    // Move the high end back as far as the same strict two-end tests
    // allow. A separate ordinary run can check the shortened rows afresh.
    int slack(const Seed& s)const {
        int q=(highMin-lowMax-1)/WIDTH-1;
        for(Span b:s.spans)q=min(q,(b.t-b.s)/b.period-2);
        check(q>=0,"negative contraction capacity");
        return q;
    }
    string contract(const Seed& s)const {
        int q=slack(s);
        int dx=DX[s.angle],dy=DY[s.angle];
        ostringstream out;
        for(Point p:s.sites) {
            int h=p.h-(p.h>=s.cut+WIDTH?WIDTH*q:0);
            out<<(dx*h+dy*p.z)/2<<' '<<(dy*h-dx*p.z)/2<<' ';
        }
        int adjusted=s.E-q*(UPPER+SECOND+BLOCK*(int(s.spans.size())-2));
        out<<adjusted<<' '<<s.angle<<' '<<(lowMax+1)<<' '<<s.spans.size();
        int delay=0;
        for(Span b:s.spans) {
            out<<' '<<b.s-delay;
            delay+=q*b.period;
            out<<' '<<b.t-delay<<' '<<b.period;
        }
        return out.str();
    }
};

struct Result {
    string out;
    int crosses=0,early=0;
    bool back=false;
};

Result profile(size_t id,const Seed& s,const Grammar& g,const Trace& T) {
    array<int,21> capped{};
    vector<int> longlist;
    array<int,67> counts{};
    array<int64_t,67> frequency{};
    int64_t excess=0;
    int k=int(s.spans.size())-1;
    auto skip=[&](){while(k>=0 && s.spans[k].period!=BLOCK)--k;};
    skip();
    auto match=[&](int a,int b) {
        int len=b-a;
        check(len>=20,"internal short run");
        bool appointed=false;
        if(k>=0) {
            Span w=s.spans[k];
            check(a>=w.s,"appointed W interval not found");
            if(a==w.s) {
                check(b==w.t,"wrong end of appointed W match");
                appointed=true;--k;skip();
            }
        }
        if(len>=66 && !appointed)longlist.push_back(len);
        frequency[min(66,len)]++;
        excess+=max(0,len-66);
    };

    int state=0,end=-1,prev=-1;
    for(int t=s.E+18;t>=0;t--) {
        state=g.trie[state].next[T.read[t]-'0'];
        if(t>=s.E)continue;
        const auto& u=g.trie[state];
        capped[u.depth]++;
        if(u.phase<0 || (u.phase+1)%WLEN!=prev) {
            if(end>=0)match(t+1,end);
            end=-1;
        }
        if(u.phase>=0 && end<0)end=t+20;
        prev=u.phase;
    }
    if(end>=0)match(0,end);
    check(k==-1,"missing appointed W match");
    int bad=0;
    for(int r=1;r<20;r++) {
        bad+=capped[r-1];counts[r]=bad;
    }
    int64_t hits=excess,live=0;
    for(int r=66;r>=20;r--) {
        live+=frequency[r];
        hits+=live;
        check(hits>=0 && hits<=s.E,"invalid count");
        counts[r]=int(s.E-hits);
    }
    check(s.E-counts[20]==capped[20] && counts[4]==0,"twenty- or four-letter check");
    check(is_sorted(counts.begin()+4,counts.end()),"nonmonotone counts");
    sort(longlist.begin(),longlist.end());
    int64_t test=s.E;
    for(int n:longlist)test-=n-65;
    for(auto w:s.spans)if(w.period==BLOCK)test-=w.t-w.s-65;
    check(test==counts[66],"66-letter consistency");
    ostringstream out;
    out<<id<<' '<<s.E<<' '<<T.phase<<' '<<max({s.A,s.B,s.C})<<' '<<s.A<<' '<<s.B<<' '<<s.C;
    out<<' '<<T.slack(s)<<' '<<(T.lowMax+1);
    for(int r=5;r<=66;r++)out<<' '<<counts[r];
    out<<' '<<longlist.size();
    for(int n:longlist)out<<' '<<n;
    return {out.str(),int(s.spans.size()),s.E,T.returning};
}

int run(int argc,char**argv) {
    bool contract=argc>=4 && string(argv[argc-1])=="--contract";
    if(contract)--argc;
    check(argc==3 || argc==4,"usage: cascadecheck INPUT WAVE [JOBS] [--contract]");
    int jobs=1;
    if(argc==4) {
        string s=argv[3];size_t n=0;
        jobs=stoi(s,&n);
        check(n==s.size() && jobs>=1 && jobs<=64,"invalid jobs");
    }
    const Grammar lang(argv[2]);
    vector<string> rows;
    ifstream file;
    if(string(argv[1])!="-")file.open(argv[1]);
    istream& in=string(argv[1])=="-"?cin:file;
    check(bool(in),"cannot open input");
    string raw;
    while(getline(in,raw))rows.push_back(raw);
    check(in.eof() && !rows.empty(),"empty input or read failure");
    vector<Result> result(rows.size());
    vector<string> errors(rows.size());
    atomic<size_t> index{0};
    auto worker=[&](){
        for(;;) {
            size_t id=index.fetch_add(1);
            if(id>=rows.size())break;
            try {
                Seed seed(rows[id]);
                Trace t;
                t.run(seed,lang);
                result[id]=profile(id,seed,lang,t);
                if(contract)result[id].out=t.contract(seed);
            } catch(const exception& e) {
                errors[id]=e.what();
            }
        }
    };
    vector<thread> workers;
    for(int j=1;j<jobs;j++)workers.emplace_back(worker);
    worker();
    for(auto& t:workers)t.join();
    for(size_t i=0;i<errors.size();i++)
        if(!errors[i].empty())fail("row "+to_string(i)+": "+errors[i]);
    int64_t total=0;
    map<int,int> distribution;
    size_t back=0,firstBack=result.size();
    for(auto& r:result) {
        if(r.back && firstBack==result.size())firstBack=size_t(&r-result.data());
        total+=r.early;distribution[r.crosses]++;back+=r.back;
        cout<<r.out<<'\n';
    }
    cout.flush();check(bool(cout),"write error");
    cerr<<"verified "<<rows.size()<<" roots, total E "<<total<<", returning tails "<<back;
    if(back)cerr<<" (first id "<<firstBack<<")";
    cerr<<", m/count";
    for(auto [n,f]:distribution)cerr<<' '<<n<<'/'<<f;
    cerr<<'\n';
    return 0;
}
}
int main(int argc,char**argv)try {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);
    return waves::run(argc,argv);
} catch(const std::exception& e) {
    std::cerr<<"cascadecheck: "<<e.what()<<'\n';
    return 1;
}
