// Replay every high-cost active representative, including the isolated
// points discarded by the per-window reduction. The quick verification
// mode accepts the identities from the distributed CSV, verifies each
// one directly, and needs no per-mask maximum supplied by a first pass.
// Compare the resulting histograms with counts.csv.gz using high.py.
#ifdef _WIN32
#define NOMINMAX
#include <windows.h>
#undef near
#undef far
#endif
#define main archived_high_census
#include "../../census.cpp"
#undef main
#include <filesystem>
namespace fs=std::filesystem;
namespace high {
using namespace ant;
constexpr int floor5=3795;
constexpr const char *header="mask,x,y,E,N5,N6,N7,N8,N9,N10,ordinary_delay";
using Line=array<int,11>;
struct Job {
    bool whole=false,rays=false;
    set<Point> wanted;
    map<Point,Line> observed,expected;
    int64_t steps=0,nears=0,fars=0;
    void add(int m,Point b,const Result& a,int delay=0) {
        if(a.costs[0]<floor5)return;
        Line w{m,b.x,b.y,a.E};
        copy(a.costs.begin(),a.costs.end(),w.begin()+4);
        w[10]=delay;
        check(observed.emplace(b,w).second,"duplicate high identity");
    }
    void run(int m,const Catalogue& catalog,Engine& eng){
        const Patch patch(m);
        if(whole||!wanted.empty()){
            for(Point b:catalog.direct(patch)) {
                if(!whole&&!wanted.count(b))continue;
                auto a=eng.run(patch,b);
                ++nears;steps+=a.S+P;
                add(m,b,a);
            }
        }
        if(!rays)return;
        for(Point start:catalog.frontier(patch)){
            int k=m==0x4238 && start.x-start.y==-29 && start.x%2==0 ? 10:1;
            for(int t=0;t<k;++t) {
                for(Point b=start+v*t;;b=b+v*k) {
                    auto a=eng.run(patch,b);
                    ++fars;steps+=a.S+P;
                    auto cut=eng.pump(a,b.h()-patch.height,k);
                    if(cut.c){
                        if(!cut.extra){
                            check(k==1&&cut.delay>0&&cut.delay%104==0,"ordinary root");
                            add(m,b,a,cut.delay);
                        }
                        break;
                    }
                    check(b.h()-patch.height<1024,"no certified cut");
                    add(m,b,a);
                }
            }
        }
    }
};
static vector<int> parse(string line) {
    replace(line.begin(),line.end(),',',' ');
    istringstream in(line);
    vector<int> ans;
    int v;
    while(in>>v)ans.push_back(v);
    check(in.eof(),"column syntax");
    return ans;
}
static void screen(fs::path dir,vector<Job>& jobs){
    for(int i=-1;i<16;++i) {
        string unit=i<0?"r4x4":string(i<10?"n0":"n")+to_string(i);
        ifstream f(dir/(unit+".csv"));
        check(bool(f),"missing first-pass unit");
        set<int> masks;
        string line;
        bool end=false;
        while(getline(f,line)){
            check(!end&&!line.empty(),"invalid first-pass unit");
            if(line[0]=='T')end=true;
            if(line[0]!='M')continue;
            auto a=parse(line.substr(2));
            check(a.size()==25,"mask summary columns");
            int m=a[0];
            check(m>0 && m<65536 && accept(m,"4x4") && (i<0||m/4096==i)
                  && masks.insert(m).second,"mask identity");
            if(a[7]>=floor5){
                if(i<0)jobs[m].rays=true;
                else jobs[m].whole=true;
            }
        }
        check(f.eof()&&end&&masks.size()==size_t(i<0?57856:(i%2?3840:3392)),
              "incomplete mask summaries");
    }
}
static void load(fs::path path,vector<Job>& jobs){
    ifstream f(path);
    string s;
    check(bool(f)&&bool(getline(f,s)),"missing high table");
    if(!s.empty()&&s.back()=='\r')s.pop_back();
    check(s==header,"high table header");
    while(getline(f,s)){
        auto a=parse(s);
        check(a.size()==11,"high table width");
        Line z{};
        copy(a.begin(),a.end(),z.begin());
        int m=z[0];
        check(m>0&&m<65536&&accept(m,"4x4")&&z[4]>=floor5,"high given identity");
        check(abs(int64_t(z[1]))<1024&&abs(int64_t(z[2]))<1024,"invalid coordinates");
        Point b{z[1],z[2]};
        if(b.h()-Patch(m).height<256)jobs[m].wanted.insert(b);
        else jobs[m].rays=true;
        check(jobs[m].expected.emplace(b,z).second,"duplicate given anchor");
    }
    check(f.eof(),"high table read");
}
static void run(int threads,bool scan,fs::path path,fs::path dest){
    auto start=chrono::steady_clock::now();
    vector<Job> jobs(65536);
    if(scan)screen(path,jobs);
    else load(path,jobs);
    vector<int> masks;
    int near_count=0,ray_count=0;
    for(int m=1;m<65536;++m) {
        if(jobs[m].whole||!jobs[m].wanted.empty()||jobs[m].rays)masks.push_back(m);
        near_count+=jobs[m].whole||!jobs[m].wanted.empty();
        ray_count+=jobs[m].rays;
    }
    cout<<"BEGIN high scan="<<scan<<" near_masks="<<near_count<<" ray_masks="<<ray_count
        <<" threads="<<threads<<endl;
    Catalogue cat(256);
    atomic<int> next{0};
    atomic<bool> stop{false};
    vector<string> errors(threads);
    vector<thread> pool;
    for(int i=0;i<threads;++i)pool.emplace_back([&,i](){
        try{
            Engine eng;
            while(!stop){
                int j=next++;
                if(j>=int(masks.size()))return;
                int m=masks[j];
                auto& job=jobs[m];
                job.run(m,cat,eng);
                if(!scan)check(job.expected==job.observed,"high replay differs");
            }
        }catch(const exception& e){errors[i]=e.what();stop=true;}
    });
    for(auto& w:pool)w.join();
    for(auto& s:errors)if(!s.empty())throw runtime_error(s);
    int64_t points=0,bases=0,steps=0,near_visits=0,far_visits=0;
    for(auto& j:jobs){
        steps+=j.steps;near_visits+=j.nears;far_visits+=j.fars;
        for(auto& item:j.observed) {
            auto& a=item.second;
            if(a.back())++bases;else ++points;
        }
    }
    check(points==6415&&bases==139,"high support");
    if(scan){
        fs::path tmp=dest;tmp+=".partial";
        check(!fs::exists(dest),"existing high output");
        ofstream out(tmp,ios::binary);
        check(bool(out),"high output");
        out<<header<<'\n';
        for(auto& j:jobs)for(auto& item:j.observed){
            auto& z=item.second;
            out<<z[0];
            for(int k=1;k<11;++k)out<<','<<z[k];
            out<<'\n';
        }
        out.close();check(!out.fail(),"high output error");fs::rename(tmp,dest);
    }
    double u=chrono::duration<double>(chrono::steady_clock::now()-start).count();
    cout<<"PASS high points="<<points<<" ordinary="<<bases<<" near="<<near_visits
        <<" far="<<far_visits<<" steps="<<steps<<" seconds="<<u<<endl;
}
}
int main(int argc,char** argv) {
    try{
        ant::check(argc>=4,"usage: high THREADS scan FIRST_PASS_DIR FILE | high THREADS check FILE");
        int k=stoi(argv[1]);
        ant::check(k>0&&k<=64,"threads");
#ifdef _WIN32
        ant::check(SetPriorityClass(GetCurrentProcess(),BELOW_NORMAL_PRIORITY_CLASS)!=0,"priority");
#endif
        bool scan=string(argv[2])=="scan";
        ant::check(scan?argc==5:argc==4&&string(argv[2])=="check","mode");
        high::run(k,scan,argv[3],scan?argv[4]:"");
        return 0;
    }catch(const exception& x){cerr<<"FAIL high "<<x.what()<<endl;return 1;}
}
