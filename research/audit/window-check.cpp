// Independent variable-length observer on the original audited dynamics.
// Reuse the immutable simulator, domain, and readers. No census code.
#define main archived_replay_driver
#include "check.cpp"
#undef main

namespace windows_audit {
using Histo=array<int,7>;
using Six=array<int,6>;
using Winners=array<Peak,6>;
constexpr const char *header="mask,n5,x5,y5,n6,x6,y6,n7,x7,y7,n8,x8,y8,n9,x9,y9,n10,x10,y10";
struct Prefix { Histo counts{}; uint32_t bits=0; };

static Six cumul(const Histo& h){
    Six out{};
    for(int j=0,s=0;j<6;++j)out[j]=(s+=h[j]);
    return out;
}
struct Observer {
    // At a fixed right endpoint, every suffix longer than a forbidden
    // suffix is forbidden. Bucket j records the shortest forbidden length
    // j+5. Bucket 6 means that every available length is legal.
    array<Byte,2048> table{};
    vector<Prefix> prefix;
    explicit Observer(const Empty& blank){
        array<set<int>,11> legal;
        for(int j=0;j<Period;++j){
            int x=0;
            for(int r=1;r<=10;++r){
                x=x*2+blank.word[(j+r-1)%Period];
                legal[r].insert(x);
            }
        }
        for(int len=0;len<=10;++len){
            for(int w=0;w<(1<<len);++w){
                int shortest=11;
                for(int r=5;r<=len;++r){
                    bool present=legal[r].count(w&((1<<r)-1))!=0;
                    require(!present || shortest==11,"non-nested forbidden suffixes");
                    if(!present && shortest==11)shortest=r;
                }
                table[(1<<len)+w]=Byte(shortest-5);
                if(len==10)require((shortest<=10)==bool(blank.illegal[w]),"10-bit code mismatch");
            }
        }
        cerr<<"cyclic factor counts";
        for(int r=5;r<=10;++r)cerr<<" "<<r<<"="<<legal[r].size();
        cerr<<endl;
        Prefix p;
        prefix.push_back(p);
        for(int b:blank.bits){
            p.bits=p.bits*2+b;
            int n=int(prefix.size());
            add(p.counts,p.bits,n);
            prefix.push_back(p);
        }
    }
    int bin(uint32_t bits,int n)const{
        return n<10?table[(1u<<n)+bits]:table[1024+(bits&1023)];
    }
    void add(Histo& h,uint32_t bits,int n)const{
        int j=bin(bits,n);
        ++h[j];
        // On a short initial prefix the illegal suffixes stop at the
        // available length. End the range explicitly in the difference array.
        if(n<10 && j<6)--h[n-4];
    }
    Six observe(const Replay& sim,const Answer& a)const{
        // All counted windows must start before E. For r <= 10, the last
        // possible ending index is E+8. At most nine beginnings of a stream
        // require length-specific handling.
        const int end=a.E+9;
        int t=min(sim.hit,end);
        Prefix p=prefix[t];
        while(t<end && t<9){
            p.bits=p.bits*2+sim.out[t++];
            add(p.counts,p.bits,t);
        }
        const Byte* mapping=table.data()+1024;
        const Byte* data=sim.out.data();
        for(;t<end;++t){
            p.bits=p.bits*2+data[t];
            ++p.counts[mapping[p.bits&1023]];
        }
        auto answer=cumul(p.counts);
        if(answer[5]!=a.D)throw runtime_error("N10 differs from archived observer");
        return answer;
    }
    Six strip(const Replay& sim,const Answer& a,const Certificate& row)const{
        int h=0,d=0;
        uint32_t bits=0;
        Histo tally{};
        for(int t=0;t<a.E+9;++t){
            int b=sim.read(t);
            bits=2*bits+b;
            if(row.c<=h && h<row.c+4*row.k)add(tally,bits,t+1);
            d=(d+1+2*b)&3;
            h+=d<2?-1:1;
        }
        auto result=cumul(tally);
        require(result[5]==row.extra,"strip N10 mismatch");
        return result;
    }
};
struct Positive { Certificate cert; Six base,inc; };
struct Result {
    Winners winners{};
    vector<Positive> positive;
    i64 count=0,steps=0;
};
struct Runner {
    Replay sim;
    const Observer& obs;
    Runner(const Empty& e,const Observer& o):sim(e),obs(o){}
    void work(const Unit& u,const Work& item,Result& result){
        const int m=item.mask;
        const auto shape=u.domain.box.shape(m);
        auto visit=[&](Point b,const Certificate* cert=nullptr){
            auto a=sim.run(shape,b);
            auto values=obs.observe(sim,a);
            ++result.count;
            result.steps+=a.S+Period;
            for(int j=0;j<6;++j)result.winners[j].add(values[j],m,b);
            if(cert){
                require(cert->E==a.E && cert->S==a.S && cert->D==a.D &&
                        cert->delta==a.delta,"base replay mismatch");
                Six inc=obs.strip(sim,a,*cert);
                if(inc[5])result.positive.push_back({*cert,values,inc});
            }
        };
        if(!u.ray){
            for(const auto& anchor:u.domain.anchors)
                if((m&anchor.near) && (m&anchor.hit))visit(anchor.p);
        } else {
            int far=0;
            for(auto z:shape)far=max(far,-height(z));
            for(const auto& cert:item.certs){
                auto b=cert.b;
                visit(b,&cert);
                int q=(height(b)-far-Height)/4;
                for(;q>=cert.k;q-=cert.k){
                    b=b+Point{2*cert.k,2*cert.k};
                    visit(b);
                }
            }
        }
        if(result.count!=item.target.direct+item.target.rays || result.steps!=item.target.steps ||
           result.winners[5].key()!=item.target.D.key())
            throw runtime_error("archived aggregate mismatch for "+to_string(m));
    }
};
static void compare(const Unit& u,const vector<Result>& out){
    fs::path dir=u.ray?fs::path("tmp/release/full"):fs::path("tmp/release/direct/chunk"+u.label.substr(1));
    map<int,size_t> remaining;
    for(size_t i=0;i<u.tasks.size();++i)remaining.emplace(u.tasks[i].mask,i);
    for(const auto& file:shards(dir,"factors")){
        csv(file,header,[&](const string& line){
            auto a=small<19>(line);
            auto it=remaining.find(a[0]);
            require(it!=remaining.end(),"unexpected mask "+line);
            const auto& answers=out[it->second].winners;
            for(int j=0;j<6;++j){
                const auto& peak=answers[j];
                if(peak.value!=a[3*j+1] || peak.b!=Point{a[3*j+2],a[3*j+3]})
                    throw runtime_error("N"+to_string(j+5)+" computed "+show(peak)+" vs "+line);
            }
            remaining.erase(it);
        });
    }
    require(remaining.empty(),"missing factor records in "+u.label);
}
static void run(const Unit& u,const Observer& obs,int n){
    const auto start=Clock::now();
    cerr<<"BEGIN "<<u.label<<" masks="<<u.tasks.size()<<" threads="<<n<<endl;
    vector<Result> results(u.tasks.size());
    vector<thread> workers;
    vector<string> error(n);
    vector<i64> updates(n,0);
    atomic<size_t> next{0};
    atomic<bool> stop{false};
    for(int i=0;i<n;++i)workers.emplace_back([&,i](){
        try{
            Runner runner(u.blank,obs);
            while(!stop){
                size_t index=next.fetch_add(1);
                if(index>=u.tasks.size())break;
                runner.work(u,u.tasks[index],results[index]);
            }
            updates[i]=runner.sim.updates;
        }catch(const exception& e){error[i]=e.what();stop=true;}
    });
    for(auto& w:workers)w.join();
    for(auto& e:error)if(!e.empty())throw runtime_error(e);
    Winners global{};
    i64 steps=0,count=0,totalUpdates=0;
    for(auto k:updates)totalUpdates+=k;
    ofstream dump("tmp/audit/window-"+u.label+".csv");
    dump<<header<<"\n";
    ofstream positive;
    if(u.ray){
        positive.open("tmp/audit/window-growth.csv");
        positive<<"mask,bx,by,k,c,E,delay,N5,N6,N7,N8,N9,N10,d5,d6,d7,d8,d9,d10\n";
    }
    for(size_t i=0;i<results.size();++i){
        int m=u.tasks[i].mask;
        const auto& r=results[i];
        steps+=r.steps;count+=r.count;
        dump<<m;
        for(int j=0;j<6;++j){
            const auto& p=r.winners[j];
            global[j].merge(p);
            dump<<","<<p.value<<","<<p.b.first<<","<<p.b.second;
        }
        dump<<"\n";
        for(const auto& v:r.positive){
            auto c=v.cert;
            positive<<m<<","<<c.b.first<<","<<c.b.second<<","<<c.k<<","<<c.c<<","<<c.E<<","<<c.delay;
            for(auto x:v.base)positive<<","<<x;
            for(auto x:v.inc)positive<<","<<x;
            positive<<"\n";
        }
    }
    dump.close();require(!dump.fail(),"write failure");
    if(u.ray){positive.close();require(!positive.fail(),"growth output failed");}
    compare(u,results);
    double seconds=chrono::duration<double>(Clock::now()-start).count();
    cout<<u.label<<","<<n<<","<<results.size()<<","<<count<<","<<steps<<","<<totalUpdates;
    for(auto& a:global)cout<<","<<show(a);
    cout<<","<<seconds<<",PASS"<<endl;
    cerr<<"PASS "<<u.label<<" seconds="<<seconds<<" updates_per_second="<<totalUpdates/seconds<<endl;
}
}
int main(int argc,char** argv){
    try{
        require(argc>=3,"usage: window-check WORKERS {r4x4|n00..n15|all} ...");
        int n=stoi(argv[1]);require(n>=1 && n<=64,"invalid worker count");
#ifdef _WIN32
        require(SetPriorityClass(GetCurrentProcess(),BELOW_NORMAL_PRIORITY_CLASS)!=0,"priority");
#endif
        Empty empty;
        Domain domain(empty,boxes[0]);
        windows_audit::Observer observer(empty);
        set<string> units;
        for(int i=2;i<argc;++i)units.insert(argv[i]);
        bool all=units.erase("all");
        cout<<"unit,threads,masks,cases,S_plus_104_sum,replayed_steps";
        for(int j=5;j<=10;++j)cout<<",N"<<j<<",m"<<j<<",x"<<j<<",y"<<j;
        cout<<",seconds,status"<<endl;
        for(int i=-1;i<16;++i){
            string label=i<0?"r4x4":string(i<10?"n0":"n")+to_string(i);
            if(units.erase(label) || all)
                windows_audit::run(Unit(empty,domain,i<0,i),observer,n);
        }
        require(units.empty(),"unknown unit");
        return 0;
    }catch(const exception& e){
        cerr<<"FAIL "<<e.what()<<endl;
        return 1;
    }
}
