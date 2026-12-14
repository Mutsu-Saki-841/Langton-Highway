// Exact five-defect budget census. Needs the unchanged archived checker
// for the board, first-contact snapshots and the finite closure/cut tests.
#define main archived_replay_driver
#include "../../audit/check.cpp"
#undef main

namespace budget {
using Vector = array<int,6>;
using Three = uint64_t;
constexpr int width=20, cap=1<<width;
static_assert(Bound+Period+Span<cap,"packed counters require more bits");
struct Count {
    Three low=0, high=0;
    void add(Count v) { low+=v.low; high+=v.high; }
    Vector values() const {
        Vector a{};
        for (int j=0;j<6;++j)
            a[j]=int(((j<3?low:high)>>((j%3)*width))&(cap-1));
        return a;
    }
};
struct State { Count sum; uint32_t bits=0; };
struct References {
    // table[2^min(10,t)+trailing bits] counts all defects ending at bit t.
    array<Count,2048> table{};
    vector<State> before;
    explicit References(const Empty& blank) {
        array<set<int>,11> legal;
        for (int t=0;t<Period;++t) {
            int z=0;
            for (int j=1;j<=10;++j) {
                z=z*2+blank.word[(t+j-1)%Period];
                legal[j].insert(z);
            }
        }
        for (int n=0;n<=10;++n) {
            int m=1<<n;
            for (int i=0;i<m;++i) {
                auto& item=table[m+i];
                for (int j=5;j<=n;++j) {
                    if (!legal[j].count(i&((1<<j)-1))) {
                        (j<8?item.low:item.high)|=Three(1)<<(((j-5)%3)*width);
                    }
                }
                if (n==10)require(item.values()[5]==blank.illegal[i],"defect map");
            }
        }
        State s;
        before.reserve(blank.bits.size()+1);
        before.push_back(s);
        for (int bit:blank.bits) {
            s.bits=(s.bits<<1)+bit;
            s.sum.add(entry(s.bits,int(before.size())));
            before.push_back(s);
        }
        require(before.at(Onset+9).sum.values()[0]==199,"blank N5");
        require(before.at(Onset+9).sum.values()[5]==4542,"blank N10");
    }
    inline Count entry(uint32_t bits,int n) const {
        return n<10?table[(1<<n)+bits]:table[1024+(bits&1023)];
    }
    Vector read(const Replay& sim,Answer ans) const {
        int end=ans.E+9, t=min(end,sim.hit);
        auto p=before[t];
        while(t<end && t<9) {
            p.bits=(p.bits<<1)+sim.out[t++];
            p.sum.add(entry(p.bits,t));
        }
        const auto* map=table.data()+1024;
        const auto* bits=sim.out.data();
        for(;t<end;++t) {
            p.bits=(p.bits<<1)+bits[t];
            p.sum.add(map[p.bits&1023]);
        }
        auto result=p.sum.values();
        if(result[5]!=ans.D)throw runtime_error("N10 mismatch");
        return result;
    }
    Vector strip(const Replay& sim,Answer ans,const Certificate& row) const {
        int h=0,d=0;
        uint32_t bits=0;
        Count sum;
        for(int t=0;t<ans.E+9;++t) {
            int b=sim.read(t);
            bits=2*bits+b;
            if(row.c<=h && h<row.c+4*row.k)sum.add(entry(bits,t+1));
            d=(d+1+2*b)&3;
            h+=d<2?-1:1;
        }
        auto result=sum.values();
        require(result[5]==row.extra,"strip N10");
        // Window lengths ending after E+8 all start in the periodic suffix.
        if(row.extra==0)require(result==Vector{},"zero-growth strip");
        return result;
    }
};
struct Witness {
    int m;
    Point b;
    int E;
    Vector counts;
    auto key() const {return tie(m,b);}
    bool operator<(const Witness& rhs) const {return key()<rhs.key();}
};
struct RayRecord { Witness w; int k,delay; Vector gains; };
struct Mask {
    int m=0,points=0,roots=0;
    i64 steps=0;
    Peak onset;
    array<Peak,6> best{};
    vector<Certificate> input;
    vector<RayRecord> rays;
    void update(const Witness& w,int time) {
        steps+=time;
        onset.add(w.E,m,w.b);
        for(int j=0;j<6;++j)best[j].add(w.counts[j],m,w.b);
    }
};
struct Finalists {
    int score=-1;
    vector<Witness> tied;
    void offer(int r,const Witness& point) {
        int value=point.counts[r];
        if(value<score)return;
        if(value>score){tied.clear();score=value;}
        tied.push_back(point);
    }
};
struct Bucket {
    i64 count=0;
    array<Finalists,5> best{};
    void offer(const Witness& w) {
        ++count;
        for(int j=0;j<5;++j)best[j].offer(j+1,w);
    }
    void merge(const Bucket& b) {
        count+=b.count;
        for(int j=0;j<5;++j)for(const Witness& w:b.best[j].tied)best[j].offer(j+1,w);
    }
};
struct SummaryBins {
    vector<Bucket> bins;
    void offer(const Witness& w) {
        auto u=size_t(w.counts[0]);
        if(u>=bins.size())bins.resize(u+512);
        bins[u].offer(w);
    }
    void merge(const SummaryBins& t) {
        if(t.bins.size()>bins.size())bins.resize(t.bins.size());
        for(size_t i=0;i<t.bins.size();++i)if(t.bins[i].count)bins[i].merge(t.bins[i]);
    }
};
static void work(Replay& sim,const Domain& domain,const References& refs,
                 Mask& task,bool ray,SummaryBins& solo) {
    const int m=task.m;
    const auto shape=domain.box.shape(m);
    auto point=[&](Point b) {
        Answer a=sim.run(shape,b);
        Witness w{m,b,a.E,refs.read(sim,a)};
        task.update(w,a.S+Period);
        ++task.points;
        solo.offer(w);
    };
    if(!ray) {
        for(auto a:domain.anchors)if((m&a.near)&&(m&a.hit))point(a.p);
        require(task.points==domain.counts.at(m).first,"near completeness");
        return;
    }
    int far=0;
    for(auto z:shape)far=max(far,-height(z));
    map<Point,int> lanes;
    for(auto kv:domain.lanes)if(m&kv.second)
        lanes.emplace(kv.first,(m==0x4238 && kv.first==Point{-29,0})?1023:1);
    require(int(lanes.size())==domain.counts.at(m).second,"geometric count");
    task.rays.reserve(task.input.size());
    for(const auto& cert:task.input) {
        Point b=cert.b;
        Point key{b.first-b.second,parity(b.first)};
        int H=height(b)-far, k=(m==0x4238 && key==Point{-29,0})?10:1;
        require(H>=Height && k==cert.k,"wrong ray type");
        int n=(H-Height)/4, flag=1<<(n%k);
        require(lanes.at(key)&flag,"duplicate residue");
        lanes.at(key)^=flag;
        auto a=sim.run(shape,b);
        require(cert.E==a.E && cert.S==a.S && cert.D==a.D && cert.delta==a.delta,
                "ray replay");
        auto strip=verifySplice(sim,a,cert,H);
        require(strip.delay==cert.delay && strip.extra==cert.extra &&
                strip.cross==cert.cross && strip.all==cert.all,"strip mismatch");
        auto inc=refs.strip(sim,a,cert);
        Witness w{m,b,a.E,refs.read(sim,a)};
        task.update(w,a.S+Period);
        ++task.roots;
        task.rays.push_back({w,k,cert.delay,inc});
        for(;n>=k;n-=k) {
            b=b+Point{2*k,2*k};
            point(b);
        }
    }
    for(auto kv:lanes)require(kv.second==0,"omitted residue");
    sort(task.rays.begin(),task.rays.end(),[](const RayRecord& a,const RayRecord& b){return a.w<b.w;});
}

static void writeWitness(ostream& out,const Witness& w) {
    out<<','<<w.m<<','<<w.b.first<<','<<w.b.second<<','<<w.E;
    for(auto x:w.counts)out<<','<<x;
}
static void run(const Empty& blank,const Domain& domain,const References& refs,
                const string& name,int threads,const fs::path& folder) {
    bool ray=name=="r4x4", bench=name=="bench";
    int chunk=(ray||bench)?0:stoi(name.substr(1));
    require(ray||bench||(chunk>=0 && chunk<=15 && name==string(chunk<10?"n0":"n")+to_string(chunk)),
            "unknown task "+name);
    const auto then=Clock::now();
    vector<Mask> masks;
    vector<int> ix(65536,-1);
    for(auto [m,z]:domain.counts)if(ray || m/4096==chunk) {
        ix[m]=int(masks.size());
        masks.emplace_back();masks.back().m=m;
        if(bench && masks.size()==25)break;
    }
    if(ray) {
        csv(folder/"branches.csv","mask,bx,by,E,S,D,dx,dy,c,delay,extra,cross,all,k",
          [&](const string& row) {
            auto [m,x,y,E,S,D,dx,dy,c,delay,extra,cross,all,k]=small<14>(row);
            require(m>0 && m<65536 && ix[m]>=0,"ray mask");
            masks[ix[m]].input.push_back({{x,y},E,S,D,{dx,dy},c,delay,extra,cross,all,k});
          });
    }
    vector<SummaryBins> summaries(threads);
    vector<thread> workers;
    vector<string> errors(threads);
    vector<i64> updates(threads,0);
    atomic<size_t> next{0};
    atomic<bool> abort{false};
    cerr<<"BEGIN "<<name<<" masks="<<masks.size()<<" threads="<<threads<<endl;
    for(int i=0;i<threads;++i)workers.emplace_back([&,i](){
        try {
            Replay sim(blank);
            while(!abort) {
                size_t j=next.fetch_add(1);
                if(j>=masks.size())break;
                work(sim,domain,refs,masks[j],ray,summaries[i]);
            }
            updates[i]=sim.updates;
        } catch(const exception& e){abort=true;errors[i]=e.what();}
    });
    for(auto& w:workers)w.join();
    for(auto& e:errors)if(!e.empty())throw runtime_error(e);
    SummaryBins total;
    i64 moves=0,steps=0,points=0,roots=0,hcount=0,kept=0;
    for(auto& s:summaries)total.merge(s);
    for(auto v:updates)moves+=v;
    fs::path dst=folder/(name+".csv");
    require(!fs::exists(dst),"already present: "+dst.string());
    fs::path tmp=folder/(name+".partial");
    ofstream f(tmp,ios::binary);
    require(bool(f),"cannot create "+tmp.string());
    for(auto& m:masks) {
        steps+=m.steps;points+=m.points;roots+=m.roots;
        f<<"M,"<<m.m<<','<<m.points<<','<<m.roots<<','<<m.steps;
        f<<','<<m.onset.value<<','<<m.onset.b.first<<','<<m.onset.b.second;
        for(auto p:m.best)f<<','<<p.value<<','<<p.b.first<<','<<p.b.second;
        f<<'\n';
        for(const auto& r:m.rays) {
            f<<'R';writeWitness(f,r.w);
            f<<','<<r.k<<','<<r.delay;
            for(int x:r.gains)f<<','<<x;
            f<<'\n';
        }
    }
    for(size_t i=0;i<total.bins.size();++i) {
        const auto& bin=total.bins[i];
        if(!bin.count)continue;
        hcount+=bin.count;
        f<<"H,"<<i<<','<<bin.count<<'\n';
        set<Witness> s;
        for(auto& w:bin.best) {
            require(!w.tied.empty(),"missing tie");
            s.insert(w.tied.begin(),w.tied.end());
        }
        kept+=s.size();
        for(auto& w:s){f<<'F';writeWitness(f,w);f<<'\n';}
    }
    require(points==hcount,"bad histogram");
    if(ray)require(points==2939 && roots==1832969,"incomplete ray census");
    f<<"T,"<<masks.size()<<','<<points<<','<<roots<<','<<steps<<','<<moves<<','<<kept<<'\n';
    f.close();require(!f.fail(),"write failure");
    fs::rename(tmp,dst);
    double t=chrono::duration<double>(Clock::now()-then).count();
    cout<<"PASS "<<name<<" threads="<<threads<<" cases="<<roots+points<<" steps="<<steps
        <<" replayed="<<moves<<" retained="<<kept<<" elapsed="<<t<<" rate="<<moves/t<<endl;
}
}
int main(int argc,char** argv){
    try {
        require(argc>=4,"usage: budget THREADS OUTPUT_DIR {bench|n00..n15|r4x4|all} ...");
        int n=stoi(argv[1]); require(n>0 && n<=64,"invalid thread count");
#ifdef _WIN32
        require(SetPriorityClass(GetCurrentProcess(),BELOW_NORMAL_PRIORITY_CLASS)!=0,"priority");
#endif
        fs::path dir=argv[2];
        Empty blank;
        Domain domain(blank,boxes[0]);
        budget::References refs(blank);
        for(int arg=3;arg<argc;++arg) {
            string target=argv[arg];
            if(target=="all") {
                for(int j=-1;j<16;++j) {
                    string label=j<0?"r4x4":string(j<10?"n0":"n")+to_string(j);
                    if(!fs::exists(dir/(label+".csv")))budget::run(blank,domain,refs,label,n,dir);
                }
            } else budget::run(blank,domain,refs,target,n,dir);
        }
        return 0;
    } catch(const exception& e){ cerr<<"FAIL "<<e.what()<<endl;return 1;}
}
