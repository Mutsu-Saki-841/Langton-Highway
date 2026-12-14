// Independent endpoint relaxations. Compile this source alone, C++17.
// Input is the same as cascadecheck. Reuse its strict verification first.
#define main strict_cascade_main
#include "cascadecheck.cpp"
#undef main
namespace waves {
struct Margins {
    int strict,uniform,lane,capacity;
};
Margins margins(const Seed& s,const Trace& t) {
    int capacity=std::numeric_limits<int>::max();
    for (Span b:s.spans)capacity=min(capacity,(b.t-b.s)/b.period-1);
    int g=capacity;
    // Each orbit under the common translation has fixed z and fixed h mod WIDTH.
    // Only heights near the original slit can obstruct a contraction by <= capacity.
    int bot=0,top=0;
    for (int i=0;i<s.E+BLOCK;i++) {
        bot=min(bot,t.pos[i].z);
        top=max(top,t.pos[i].z);
    }
    struct Band {int l=-100000000,u=100000000;};
    vector<Band> band(size_t(top-bot+1)*WIDTH);
    int lo=-100000000,up=100000000;
    auto feed=[&](Point p,bool high,bool end) {
        int h=p.h+(end?(high?WIDTH:-WIDTH):0);
        if(high)up=min(up,h);else lo=max(lo,h);
        if(g<=0 || p.z<bot || p.z>top)return;
        if(high?h>=s.cut+WIDTH*(g+1):h<s.cut-WIDTH*g)return;
        int lane=(p.z-bot)*WIDTH+(h%WIDTH+WIDTH)%WIDTH;
        auto& v=band[lane];
        if(high)v.u=min(v.u,h);else v.l=max(v.l,h);
        g=min(g,(v.u-v.l-1)/WIDTH-1);
    };
    for(Point p:s.sites)feed(p,p.h>=s.cut+WIDTH,false);
    auto range=[&](int i,int j,bool high,bool end) {
        for(;i<j;i++)feed(t.pos[i],high,end);
    };
    int prev=0;
    bool high=false;
    for (Span b:s.spans) {
        range(prev,b.s,high,false);
        range(b.s,b.s+b.period,high,true);
        range(b.t-b.period,b.t,!high,true);
        high=!high;
        prev=b.t;
    }
    range(prev,s.E,high,false);
    Point d=t.pos[s.E+WLEN]-t.pos[s.E];
    if(t.returning)range(s.E,s.E+BLOCK,high,true);
    else if(d.h)range(s.E,s.E+BLOCK,high,false);
    else {
        check(abs(d.z)==4,"transverse displacement");
        for(int i=s.E;i<s.E+WLEN;i++) {
            Point p=t.pos[i];
            while(bot<=p.z && p.z<=top) {
                feed(p,high,false);
                p.z+=d.z;
            }
        }
    }
    int flat=min(capacity,(up-lo-1)/WIDTH-1);
    int strict=t.slack(s);
    check(strict<=flat && flat<=g && g<=capacity,"inconsistent capacities");
    return {strict,flat,g,capacity};
}

// Direct deterministic walk on the contracted board, comparing its full
// transient with the predicted edit at every site. Prove permanence afresh.
// A negative answer only rejects this predicted edit, not the seed itself.
bool replay(const Seed& raw,const Trace& base,int steps) {
    Seed s=raw;
    for(auto& p:s.sites)if(p.h>=s.cut+WIDTH)p.h-=steps*WIDTH;
    if(s.sites[0]==s.sites[1] || s.sites[1]==s.sites[2] || s.sites[0]==s.sites[2])return false;
    int lag=0;
    for(Span& b:s.spans) {
        b.s-=lag;
        lag+=b.period*steps;
        b.t-=lag;
        check(b.t-b.s>=b.period,"empty shortened span");
    }
    s.E-=lag;
    Trace t;
    t.pos.resize(s.E+BLOCK+1);
    for(auto site:s.sites)t.board.flip(site);
    Point p{0,0};
    int u=DY[s.angle],v=-DX[s.angle],now=0;
    auto part=[&](int to,int shift) {
        for(;now<to;now++) {
            t.pos[now]=p;
            bool black=t.board.flip(p);
            if(base.read[now+shift]!='0'+black)return false;
            int w=u;
            u=black?v:-v;v=black?-w:w;
            p.h+=u;p.z+=v;
        }
        return true;
    };
    int delta=0;
    for(Span b:s.spans) {
        if(!part(b.t,delta))return false;
        delta+=steps*b.period;
    }
    check(delta==lag,"lag mismatch");
    if(!part(s.E+BLOCK,delta))return false;
    t.pos.back()=p;
    for(auto site:s.sites)
        if(find(t.pos.begin(),t.pos.end()-1,site)==t.pos.end()-1)return false;
    try {t.permanent(s);}
    catch(const runtime_error&) {return false;}
    return true;
}

int audit(int argc,char** argv) {
    bool direct=argc>=4 && string(argv[argc-1])=="--replay";
    if(direct)--argc;
    check(argc==3 || argc==4,"usage: lanes INPUT WAVE [JOBS] [--replay]");
    int jobs=1;
    if(argc==4) {
        string z=argv[3];size_t n=0;
        jobs=stoi(z,&n);
        check(n==z.size() && jobs>=1 && jobs<=64,"jobs");
    }
    Grammar lang(argv[2]);
    vector<string> lines;
    ifstream f(argv[1]);
    string row;
    while(getline(f,row))lines.push_back(row);
    check(!lines.empty() && f.eof(),"cannot read input");
    struct Data {Margins m{}; int direct=-1;string error;};
    vector<Data> data(lines.size());
    atomic<size_t> index{0};
    auto work=[&](){
        for(;;) {
            size_t i=index.fetch_add(1);
            if(i>=lines.size())return;
            try {
                Seed seed(lines[i]);
                Trace t;
                t.run(seed,lang);
                profile(i,seed,lang,t);
                auto m=margins(seed,t);
                data[i].m=m;
                if(direct) {
                    int n=0;
                    while(n<m.capacity && replay(seed,t,n+1))n++;
                    check(n>=m.lane,"direct walk conflicts with lane test");
                    data[i].direct=n;
                }
            }catch(const exception& e){data[i].error=e.what();}
        }
    };
    vector<thread> pool;
    for(int j=1;j<jobs;j++)pool.emplace_back(work);
    work();
    for(auto& th:pool)th.join();
    for(size_t i=0;i<data.size();i++)if(!data[i].error.empty())
        fail("row "+to_string(i)+": "+data[i].error);
    map<int,int> hist[5];
    for(size_t i=0;i<data.size();i++) {
        auto m=data[i].m;
        cout<<i;
        int j=0;
        for(int val:{m.strict,m.uniform,m.lane,m.capacity,data[i].direct}) {
            cout<<' '<<val;
            hist[j++][val]++;
        }
        cout<<'\n';
    }
    cout.flush();check(bool(cout),"write failure");
    for(int j=0;j<5;j++) {
        cerr<<array<const char*,5>{"strict","uniform","lane","capacity","direct"}[j];
        for(auto entry:hist[j])cerr<<' '<<entry.first<<'/'<<entry.second;
        cerr<<'\n';
    }
    return 0;
}
}
int main(int argc,char** argv) try {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);
    return waves::audit(argc,argv);
} catch(const std::exception& e) {
    std::cerr<<"lanes: "<<e.what()<<'\n';
    return 1;
}
