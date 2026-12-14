// Independent pointwise audit of the reduced budget certificate.
// Uses the full-from-zero trajectory and first viable cut search in the
// ORIGINAL census program. No code imported from audit/check.cpp, budget.cpp,
// combine.py or the published frontier generator.
#ifdef _WIN32
#define NOMINMAX
#include <windows.h>
#undef near
#undef far
#endif
#define main archived_census_main
#include "../../census.cpp"
#undef main
#include <charconv>
#include <filesystem>
namespace fs=std::filesystem;
namespace cross {
using namespace ant;
using Six=array<int,6>;
using Tally=array<int64_t,3>; // isolated, zero-growth ray, positive ray
using Root=array<int,19>;
constexpr int countBudget=10000; // strict guard. Observed maximum finite N5=8630.
struct Target {
    int e,k,delay;
    Six costs,gains;
    bool seen=false;
};
struct Bounds {
    array<int,5> max{};
    bool initialized=false;
    void offer(const Six& x){
        initialized=true;
        for(int i=0;i<5;++i)max[i]=std::max(max[i],x[i+1]);
    }
};
template<size_t N,typename Callback>
static void records(fs::path file,Callback callback) {
    ifstream f(file);
    string line;
    if(!f)throw runtime_error("missing input "+file.string());
    while(getline(f,line)) {
        if(!line.empty()&&line.back()=='\r')line.pop_back();
        const char* p=line.data();
        const char* q=p+line.size();
        array<int,N> row;
        for(size_t j=0;j<N;++j) {
            auto r=from_chars(p,q,row[j]);
            check(r.ec==errc(),"invalid field");
            p=r.ptr;
            if(j+1<N){check(p<q && *p==',',"missing comma");++p;}
        }
        check(p==q,"trailing data");
        callback(row);
    }
    check(f.eof(),"input error");
}
struct Inputs {
    vector<vector<Root>> roots;
    vector<map<Point,Target>> expected;
    vector<Bounds> caps[2];
    explicit Inputs(fs::path path):roots(65536),expected(65536) {
        for(auto& c:caps)c.resize(countBudget);
        int n=0;
        records<19>(path/"roots.csv",[&](const auto& a){
            check(a[0]>0&&a[0]<65536 && accept(a[0],"4x4"),"invalid root mask");
            roots[a[0]].push_back(a);++n;
        });
        check(n==1832969,"wrong number of ray roots");
        for(auto& v:roots) {
            sort(v.begin(),v.end());
            for(size_t j=1;j<v.size();++j)
                check(v[j][1]!=v[j-1][1] || v[j][2]!=v[j-1][2],"duplicate root identity");
        }
        records<18>(path/"finalists.csv",[&](const auto& row){
            int m=row[0],k=row[10];
            check(m>0 && m<65536 && accept(m,"4x4"),"invalid finalist mask");
            check(k==0||k==1||k==10,"invalid stride");
            Target target{row[3],k,row[11]};
            copy_n(row.begin()+4,6,target.costs.begin());
            copy_n(row.begin()+12,6,target.gains.begin());
            check(unsigned(target.costs[0])<countBudget,"invalid budget");
            check(expected[m].emplace(Point{row[1],row[2]},target).second,"duplicate finalist");
            if(target.gains[5]==0)caps[int(k!=0)][target.costs[0]].offer(target.costs);
        });
    }
};
// Separate exact-N5 onset co-winners for singletons and for ray bases.
// At an at-most budget the onset is unbounded from N5=199 onward.
struct OnsetBin {
    using Identity=array<int,3>;
    int best=-1;
    vector<Identity> co;
    void offer(int e,Identity id){
        if(e<best)return;
        if(e>best){best=e;co.clear();}
        co.push_back(id);
    }
};
// The target X_b is a singleton before its first positive-strip base
// at b=285. Keep a second cap at the same exact cost after removing X_b.
// This certifies runner-up uniqueness even where a winner was discarded
// by the primary exact-cost reduction.
struct Alternate {
    using Identity=OnsetBin::Identity;
    int best=-1,multiplicity=0;
    Identity first{};
    void offer(int v,Identity z,int n=1){
        if(!n || v<best)return;
        if(v>best){best=v;first=z;multiplicity=0;}
        multiplicity+=n;
        first=min(first,z);
    }
};
struct ResultLog {
    int masks=0;
    int64_t steps=0,matched=0;
    Tally count{};
    vector<Tally> hist;
    vector<OnsetBin> onset[2];
    array<array<Alternate,5>,285> alternate{};
    ResultLog():hist(countBudget){for(auto& v:onset)v.resize(countBudget);}
    void visit(Inputs& in,int m,Point b,const Result& x,Cut c={},Six inc={}) {
        int q=c.c?(c.extra?2:1):0;
        int cost=x.costs[0];
        if(unsigned(cost)>=countBudget)throw runtime_error("budget guard");
        steps+=x.S+P;
        ++count[q];++hist[cost][q];
        if(q && cost<199)throw runtime_error("early ray");
        onset[int(q!=0)][cost].offer(x.E,{m,b.x,b.y});
        if(!q && cost<285 && !(m==0x453A && b.x==425-2*cost && b.y==454-2*cost))
            for(int j=0;j<5;++j)alternate[cost][j].offer(x.costs[j+1],{m,b.x,b.y});
        bool must=q==2;
        if(!must) {
            const auto& rec=in.caps[q][cost];
            if(!rec.initialized)throw runtime_error("unrepresented N5 bin");
            for(int j=0;j<5;++j) {
                if(x.costs[j+1]>rec.max[j])throw runtime_error("fixed-budget cap exceeded");
                must|=x.costs[j+1]==rec.max[j];
            }
        }
        if(!must)return;
        auto it=in.expected[m].find(b);
        check(it!=in.expected[m].end(),"missing co-winner");
        auto& w=it->second;
        check(!w.seen && w.e==x.E && w.costs==x.costs && w.k==c.strideV &&
              w.delay==c.delay && w.gains==inc,"finalist mismatch");
        w.seen=true;
        ++matched;
    }
    void merge(const ResultLog& other) {
        masks+=other.masks;steps+=other.steps;matched+=other.matched;
        for(int j=0;j<3;++j) {
            count[j]+=other.count[j];
            for(int b=0;b<countBudget;++b)hist[b][j]+=other.hist[b][j];
        }
        for(int q=0;q<2;++q)for(int b=0;b<countBudget;++b)
            for(auto id:other.onset[q][b].co)onset[q][b].offer(other.onset[q][b].best,id);
        for(int b=0;b<285;++b)for(int j=0;j<5;++j) {
            const auto& a=other.alternate[b][j];
            alternate[b][j].offer(a.best,a.first,a.multiplicity);
        }
    }
    void dump(fs::path path)const {
        auto temp=path;temp+=".partial";
        ofstream f(temp,ios::binary);
        check(bool(f),"review file");
        for(int b=0;b<countBudget;++b) {
            auto h=hist[b];
            if(h!=Tally{})f<<"H,"<<b<<','<<h[0]<<','<<h[1]<<','<<h[2]<<'\n';
        }
        for(int q=0;q<2;++q)for(int b=0;b<countBudget;++b) {
            auto v=onset[q][b].co;
            sort(v.begin(),v.end());
            for(auto p:v)
                f<<(q?"A,":"E,")<<b<<','<<onset[q][b].best<<','<<p[0]<<','<<p[1]<<','<<p[2]<<'\n';
        }
        for(int b=0;b<285;++b)for(int j=0;j<5;++j) {
            auto a=alternate[b][j];
            if(a.multiplicity)
                f<<"Y,"<<b<<','<<j+6<<','<<a.best<<','<<a.multiplicity<<','
                 <<a.first[0]<<','<<a.first[1]<<','<<a.first[2]<<'\n';
        }
        f<<"T,"<<masks<<','<<count[0]<<','<<count[1]<<','<<count[2]<<','<<steps<<','<<matched<<'\n';
        f.close();check(!f.fail(),"review log write failure");
        fs::rename(temp,path);
    }
};
static Six band(const Engine& e,const Result& x,Cut c) {
    int h=0,d=0;
    uint32_t z=0;
    Six inc{};
    for(int j=0;j<x.E+9;++j) {
        int bit=e.bits[j];
        z=(z<<1)+bit;
        if(c.c<=h && h<c.c+4*c.strideV) {
            int k=j>=9 ? 1024+(z&1023) : (1<<(j+1))+z;
            const auto& a=st.charge[k];
            for(int l=0;l<6;++l)inc[l]+=((l<3?a.lo:a.hi)>>(20*(l%3)))&1u;
        }
        d=turn(d,bit);
        h+=step[d].h();
    }
    check(inc.back()==c.extra,"strip N10");
    if(!c.extra)check(inc==Six{},"nonzero short increment on ordinary strip");
    return inc;
}
static void verifyMask(Inputs& in,int m,const Catalogue& catalog,Engine& engine,ResultLog& log) {
    const Patch a(m);
    Point b;
    try {
        ++log.masks;
        vector<Root> observed;
        for(Point start:catalog.frontier(a)) {
            int k=m==0x4238 && start.x-start.y==-29 && start.x%2==0 ? 10:1;
            for(int j=0;j<k;++j) {
                for(b=start+v*j;;b=b+v*k) {
                    auto state=engine.run(a,b);
                    auto c=engine.pump(state,b.h()-a.height,k);
                    if(c.c) {
                        auto z=state.costs;
                        observed.push_back({m,b.x,b.y,state.E,state.S,state.defects,state.delta.x,
                            state.delta.y,c.c,c.delay,c.extra,c.cross,c.all,k,z[0],z[1],z[2],z[3],z[4]});
                        log.visit(in,m,b,state,c,band(engine,state,c));
                        break;
                    }
                    check(b.h()-a.height<1024,"no cut found");
                    log.visit(in,m,b,state);
                }
            }
        }
        sort(observed.begin(),observed.end());
        check(observed==in.roots[m],"sidecar root mismatch");
        for(Point p:catalog.direct(a)) {
            b=p;
            log.visit(in,m,b,engine.run(a,b));
        }
        for(const auto& w:in.expected[m])check(w.second.seen,"spurious co-winner");
    }catch(const exception& e) {
        throw runtime_error("mask "+to_string(m)+" ("+to_string(b.x)+","+to_string(b.y)+"): "+e.what());
    }
}
static void run(const string& name,int threads,fs::path path,Inputs& in,const Catalogue& catalog) {
    bool smoke=name=="bench";
    int q=smoke?0:stoi(name.substr(1));
    check(smoke || (q>=0 && q<=15 && name==string(q<10?"n0":"n")+to_string(q)),"bad chunk");
    vector<int> masks;
    for(int i=q*4096;i<(q+1)*4096;++i)if(accept(i,"4x4")) {
        masks.push_back(i);
        if(smoke && masks.size()==25)break;
    }
    fs::path out=path/(name+".csv");
    check(!fs::exists(out),"review unit already present");
    const auto start=chrono::steady_clock::now();
    cout<<"BEGIN review "<<name<<" masks="<<masks.size()<<" threads="<<threads<<endl;
    vector<ResultLog> partial(threads);
    vector<thread> jobs;
    vector<string> errors(threads);
    atomic<size_t> next{0};
    atomic<bool> stop{false};
    for(int i=0;i<threads;++i)jobs.emplace_back([&,i](){
        try {
            Engine engine;
            while(!stop) {
                size_t j=next.fetch_add(1);
                if(j>=masks.size())break;
                verifyMask(in,masks[j],catalog,engine,partial[i]);
            }
        }catch(const exception& e){errors[i]=e.what();stop=true;}
    });
    for(auto& w:jobs)w.join();
    for(auto& s:errors)if(!s.empty())throw runtime_error(s);
    ResultLog total;
    for(const auto& part:partial)total.merge(part);
    check(total.masks==int(masks.size()),"mask count");
    total.dump(out);
    double elapsed=chrono::duration<double>(chrono::steady_clock::now()-start).count();
    cout<<"PASS review "<<name<<" steps="<<total.steps<<" finalist_hits="<<total.matched
        <<" seconds="<<elapsed<<" rate="<<total.steps/elapsed<<endl;
}
}
int main(int argc,char**argv) {
    try {
        ant::check(argc>=4,"usage: review THREADS DIR {bench|n00..n15|all} ...");
        int n=stoi(argv[1]);ant::check(n>0 && n<=64,"threads");
#ifdef _WIN32
        ant::check(SetPriorityClass(GetCurrentProcess(),BELOW_NORMAL_PRIORITY_CLASS)!=0,"priority");
#endif
        fs::path path(argv[2]);
        cross::Inputs in(path);
        ant::Catalogue catalog(256);
        for(int i=3;i<argc;++i) {
            string key=argv[i];
            if(key=="all") {
                for(int j=0;j<16;++j) {
                    string name=string(j<10?"n0":"n")+to_string(j);
                    if(!fs::exists(path/(name+".csv")))cross::run(name,n,path,in,catalog);
                }
            }else cross::run(key,n,path,in,catalog);
        }
        return 0;
    }catch(const exception& e) {
        cerr<<"FAIL "<<e.what()<<endl;
        return 1;
    }
}
