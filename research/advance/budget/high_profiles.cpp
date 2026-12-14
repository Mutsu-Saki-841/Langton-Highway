// Observe all isolated high-cost placements or the first ten levels of
// every high ordinary ray through the permanent period.
// The input has already passed high.cpp. This observer scans from left to
// right. A legal 20-window fixes one phase of the blank 104-bit word.
#ifdef _WIN32
#define NOMINMAX
#include <windows.h>
#undef near
#undef far
#endif
#define main archived_profile_census
#include "../../census.cpp"
#undef main
#include <filesystem>
namespace fs=std::filesystem;
namespace long_check {
using namespace ant;
using Entry=array<int,11>;
struct Table {
    vector<uint8_t> prefix;
    vector<int> phase;
    Table():prefix(1<<19),phase(1<<20,-1) {
        for(int r=5;r<=20;++r)for(int i=0;i<P;++i) {
            int z=0;
            for(int k=0;k<r;++k)z=2*z+st.word[(k+i)%P];
            if(r==20) {
                check(phase[z]<0,"phase uniqueness");
                phase[z]=i;
            }else{
                int n=1<<(19-r);
                fill_n(prefix.begin()+n*z,n,uint8_t(r));
            }
        }
    }
    string observe(const Entry& q,Engine& engine)const{
        auto a=engine.run(Patch(q[0]),{q[1],q[2]});
        check(a.E==q[3] && equal(a.costs.begin(),a.costs.end(),q.begin()+4),"high trajectory");
        array<int,20> hist{};
        vector<int> lengths;
        int code=0;
        for(int i=0;i<19;++i)code=2*code+engine.bits[i];
        int prev=-1,span=0;
        for(int i=0;i<a.E;++i){
            code=(2*code+engine.bits[i+19])&((1<<20)-1);
            ++hist[prefix[code>>1]];
            int j=phase[code];
            if(span&&j!=(prev+1)%104){lengths.push_back(span+19);span=0;}
            if(j>=0)++span;
            prev=j;
        }
        if(span)lengths.push_back(span+19);
        sort(lengths.begin(),lengths.end());
        ostringstream out;
        out<<q[0]<<','<<q[1]<<','<<q[2]<<','<<a.E;
        int u=0;
        for(int r=1;r<20;++r) {
            u+=hist[r-1];
            if(r<5)continue;
            if(r<=10)check(u==a.costs[r-5],"short-window agreement");
            out<<','<<u;
        }
        int n=int(lengths.size()),k=0,y=a.E;
        for(int z:lengths)y-=z-19;
        for(int r=20;r<=104;++r) {
            check(y>=u&&y<=a.E,"profile bounds");
            out<<','<<y;u=y;
            y+=n-k;
            while(k<n&&lengths[k]==r)++k;
        }
        out<<',';
        bool first=true;
        for(int L:lengths)if(L>=104){
            if(!first)out<<' ';
            out<<L;
            first=false;
        }
        return out.str();
    }
};
static void run(int threads,fs::path src,fs::path dest,bool ordinary){
    auto start=chrono::steady_clock::now();
    vector<Entry> items;
    string s;
    ifstream f(src);
    check(bool(f)&&bool(getline(f,s)),"inventory input");
    while(getline(f,s)){
        replace(s.begin(),s.end(),',',' ');
        istringstream line(s);
        Entry q;
        for(auto& a:q)check(bool(line>>a),"inventory row");
        check(q[0]>0&&q[0]<65536&&accept(q[0],"4x4")&&q[4]>=3795&&
              abs(int64_t(q[1]))<1024&&abs(int64_t(q[2]))<1024,"input fields");
        if(!ordinary&&!q.back())items.push_back(q);
        if(ordinary&&q.back()) {
            check(q.back()>0&&q.back()<=624&&q.back()%104==0,"ordinary step");
            for(int n=0;n<=9;++n) {
                items.push_back(q);
                q[1]-=2;q[2]-=2;q[3]+=q.back();
            }
        }
    }
    check(items.size()==size_t(ordinary?1390:6415)&&f.eof(),"point inventory");
    vector<string> rows(items.size()),errors(threads);
    vector<thread> pool;
    atomic<int> next{0};
    atomic<bool> stop{false};
    Table table;
    for(int i=0;i<threads;++i)pool.emplace_back([&,i](){
        try {
            Engine engine;
            while(!stop) {
                int j=next++;
                if(j>=int(items.size()))return;
                rows[j]=table.observe(items[j],engine);
            }
        }catch(const exception& e){errors[i]=e.what();stop=true;}
    });
    for(auto& w:pool)w.join();
    for(auto& e:errors)if(!e.empty())throw runtime_error(e);
    fs::path tmp=dest;tmp+=".partial";
    check(!fs::exists(dest),"existing output");
    ofstream out(tmp,ios::binary);
    out<<"mask,x,y,E";
    for(int r=5;r<=104;++r)out<<",N"<<r;
    out<<",matches_104_plus\n";
    for(auto& line:rows)out<<line<<'\n';
    out.close();check(!out.fail(),"profile output");fs::rename(tmp,dest);
    double elapsed=chrono::duration<double>(chrono::steady_clock::now()-start).count();
    cout<<"PASS high profiles "<<rows.size()<<" seconds="<<elapsed<<endl;
}
}
int main(int argc,char** argv){
    try{
        ant::check(argc==4||(argc==5&&string(argv[4])=="ordinary"),
                   "usage: high_profiles THREADS high.csv OUTPUT [ordinary]");
        int k=stoi(argv[1]);
        ant::check(k>0&&k<=64,"threads");
#ifdef _WIN32
        ant::check(SetPriorityClass(GetCurrentProcess(),BELOW_NORMAL_PRIORITY_CLASS)!=0,"priority");
#endif
        long_check::run(k,argv[2],argv[3],argc==5);
        return 0;
    }catch(const exception& x){cerr<<"FAIL high profiles "<<x.what()<<endl;return 1;}
}
