// The six non-square groups. Run from the project root. See prepare.py.
#define main replay_main
#include "../../audit/check.cpp"
#undef main
namespace slim {
#include <reused.inc>

struct Obs {
    Name key{};
    int E,p;
    Counts v;
    bool operator<(const Obs& z)const{return key<z.key;}
    void save(ostream& out,char kind)const{
        out<<kind;
        for(auto x:key)out<<','<<x;
        out<<','<<E<<','<<p;
        for(auto x:v)out<<','<<x;
        out<<'\n';
    }
};
struct Opt {
    int top=-1;
    vector<Obs> list;
    void offer(int val,const Obs& w){
        if(val<top)return;
        if(val>top){top=val;list.clear();}
        list.push_back(w);
    }
};
struct Fibre {
    i64 singleton=0,lines=0;
    array<Opt,6> best;
    Row front;
    void addObs(const Obs& w) {
        if(!w.p)++singleton;else ++lines;
        best[0].offer(w.E,w);
        for(int k=1;k<=5;++k)best[k].offer(w.v[k],w);
        front.set_short(w.key,w.v);
    }
    void absorb(const Fibre& z){
        singleton+=z.singleton; lines+=z.lines;
        front.merge(z.front);
        for(int k=0;k<=5;++k)for(auto& w:z.best[k].list)best[k].offer(z.best[k].top,w);
    }
    void save(int f,ostream& out){
        out<<"H,"<<f<<','<<singleton<<','<<lines<<'\n';
        set<Obs> witnesses;
        for(auto& b:best)witnesses.insert(b.list.begin(),b.list.end());
        for(auto& w:witnesses)w.save(out,'X');
        front.save(f,out);
    }
};
struct MaskJob {
    int m=0,prefix=0,nearN=0;
    i64 steps=0;
    vector<Certificate> rays;
    Peak high,ten;
};
struct Store {
    vector<Fibre> rows;
    vector<Obs> heavy;
    map<array<int,2>,i64> moving;
    i64 replay=0;
    Store():rows(MAXF+1){}
    void take(const Store& z){
        for(int i=0;i<=MAXF;++i)if(z.rows[i].singleton || z.rows[i].lines)rows[i].absorb(z.rows[i]);
        heavy.insert(heavy.end(),z.heavy.begin(),z.heavy.end());
        for(auto& kv:z.moving)moving[kv.first]+=kv.second;
        replay+=z.replay;
    }
    void save(ostream& out){
        for(int i=0;i<=MAXF;++i)if(rows[i].singleton || rows[i].lines)rows[i].save(i,out);
        sort(heavy.begin(),heavy.end());
        for(auto& w:heavy)w.save(out,'V');
        for(auto [a,n]:moving)out<<"L,"<<a[0]<<','<<a[1]<<','<<n<<'\n';
    }
};
struct Worker {
    Replay sim;
    const Domain& dom;
    const Suffix& dict;
    Store& res;
    vector<int> lens[4],temp,growing,stationary;
    Curve c;
    Worker(const Empty& e,const Domain& d,const Suffix& t,Store& s)
        :sim(e),dom(d),dict(t),res(s){}
    void one(MaskJob& j,const vector<Point>& shape,Point b,const Certificate* cr=nullptr){
        int p=cr?cr->delay/104:0;
        Answer a=sim.run(shape,b);
        auto v=dict.observe(sim,a,lens[0],temp);
        j.steps+=a.S+Period;
        j.high.add(a.E,j.m,b);j.ten.add(a.D,j.m,b);
        Obs w{{j.m,b.first,b.second},a.E,p,{}};
        copy(v.begin()+5,v.end(),w.v.begin());
        auto& row=res.rows.at(v[5]);
        row.addObs(w);
        if(v[5]>=2309)res.heavy.push_back(w);
        if(!cr){
            // Bound against actual singleton profiles only.
            int rho=rad(w.key);
            for(auto& x:row.front.longwin)
                if(!x.p&&x.radius<=rho&&x.seg[0].value>a.E)return;
            c.prepare(w.key,a.E,lens[0],{});
        }else{
            require(b.first<0&&b.second<0&&p>=1&&p<=6&&cr->k==1&&
                    cr->extra==0&&cr->delay==104*p,"unexpected ordinary ray");
            require(cr->E==a.E&&cr->S==a.S&&cr->D==a.D&&cr->delta==a.delta,"ray case");
            for(int n=1;n<=3;++n){
                Answer z=sim.run(shape,b-Point{2*n,2*n});
                auto u=dict.observe(sim,z,lens[n],temp);
                require(z.E==a.E+104*p*n&&u==v&&lens[n].size()==lens[0].size(),"early profile");
            }
            growing.clear();stationary.clear();
            for(size_t h=0;h<lens[0].size();++h){
                int inc=lens[1][h]-lens[0][h];
                require((inc==0||inc==104)&&lens[2][h]==lens[0][h]+2*inc&&
                           lens[3][h]==lens[0][h]+3*inc,"early gain");
                if(inc)growing.push_back(lens[0][h]+1);else stationary.push_back(lens[0][h]);
            }
            require(int(growing.size())==p,"shared matches");
            ++res.moving[{p,*min_element(growing.begin(),growing.end())-1}];
            c.prepare(w.key,a.E,stationary,growing);
        }
        add(row.front.longwin,c);
    }
    void handle(MaskJob& j,bool rays){
        auto shape=dom.box.shape(j.m);
        if(!rays){
            for(auto a:dom.anchors)if((j.m&a.near)&&(j.m&a.hit)){
                one(j,shape,a.p);++j.nearN;
            }
            require(j.nearN==dom.counts.at(j.m).first,"near mismatch");
            return;
        }
        int far=0;
        for(auto z:shape)far=max(far,-height(z));
        set<Point> lanes;
        for(auto kv:dom.lanes)if(j.m&kv.second)lanes.insert(kv.first);
        require(int(lanes.size())==dom.counts.at(j.m).second,"lane count");
        for(auto& r:j.rays){
            auto b=r.b;
            int h=height(b)-far;
            require(lanes.erase({b.first-b.second,parity(b.first)})&&h>=Height,"lane");
            one(j,shape,b,&r);
            for(int n=(h-Height)/4;n>0;--n){
                b=b+Point{2,2};one(j,shape,b);++j.prefix;
            }
        }
        require(lanes.empty(),"missing lane");
    }
};
void unit(const Empty& e,const Suffix& dict,const Box& box,bool rays,int threads,fs::path dir){
    string id=string(rays?"r":"n")+box.name;
    auto dst=dir/(id+".csv");
    if(fs::exists(dst)){cout<<"SKIP "<<id<<endl;return;}
    auto then=Clock::now();
    Domain dom(e,box);
    vector<MaskJob> jobs;
    vector<int> ix(1<<(box.w*box.h),-1);
    for(auto [m,ct]:dom.counts){
        ix[m]=int(jobs.size());jobs.emplace_back();jobs.back().m=m;
    }
    if(rays)csv(dir/(box.name+".rays"),"mask,bx,by,E,S,D,dx,dy,c,delay,extra,cross,all,k",
        [&](const string& line){
            auto [m,x,y,E,S,D,dx,dy,c,delay,a,t,total,k]=small<14>(line);
            jobs.at(ix.at(m)).rays.push_back({{x,y},E,S,D,{dx,dy},c,delay,a,t,total,k});
        });
    vector<thread> pool;
    vector<Store> results(threads);
    vector<string> errors(threads);
    atomic<size_t> next{0};
    atomic<bool> quit{false};
    cout<<"BEGIN "<<id<<" jobs="<<jobs.size()<<endl;
    for(int i=0;i<threads;++i)pool.emplace_back([&,i](){
        int m=0;
        try{
            Worker w(e,dom,dict,results[i]);
            while(!quit){
                auto t=next.fetch_add(1);
                if(t>=jobs.size())break;
                m=jobs[t].m;w.handle(jobs[t],rays);
            }
            results[i].replay=w.sim.updates;
        }catch(const exception& x){errors[i]=id+" "+to_string(m)+": "+x.what();quit=true;}
    });
    for(auto& t:pool)t.join();
    Store s;
    for(int i=0;i<threads;++i){if(errors[i].size())throw runtime_error(errors[i]);s.take(results[i]);}
    i64 anchors=0,prefix=0,branches=0,cost=0;
    auto part=dir/(id+".part");
    ofstream out(part,ios::binary);require(bool(out),"write");
    for(auto& j:jobs){
        out<<"M,"<<j.m<<','<<j.nearN<<','<<j.prefix<<','<<j.rays.size()<<','<<j.steps;
        for(auto z:{j.high,j.ten})out<<','<<z.value<<','<<z.b.first<<','<<z.b.second;
        out<<'\n';
        anchors+=j.nearN;prefix+=j.prefix;branches+=j.rays.size();cost+=j.steps;
    }
    require(anchors==(rays?0:box.near)&&prefix==(rays?box.prefix:0)&&branches==(rays?box.ordinary:0),"counts");
    s.save(out);
    out<<"T,"<<jobs.size()<<','<<anchors<<','<<prefix<<','<<branches<<','<<cost<<','<<s.replay<<'\n';
    out.close();require(!out.fail(),"file");
    fs::rename(part,dst);
    auto elapsed=chrono::duration<double>(Clock::now()-then).count();
    cout<<"PASS "<<id<<" representatives="<<anchors+prefix+branches<<" steps="<<cost
        <<" replayed="<<s.replay<<" seconds="<<elapsed<<" rate="<<s.replay/elapsed<<endl;
}
}
int main(int argc,char** argv){
    try{
        require(argc>=3,"usage: extend THREADS DIR [nr|n|r] [GROUP]");
        int num=stoi(argv[1]);require(num>0&&num<=64,"threads");
#ifdef _WIN32
        require(SetPriorityClass(GetCurrentProcess(),BELOW_NORMAL_PRIORITY_CLASS)!=0,"priority");
#endif
        Empty e;slim::Suffix store(e);
        string mode=argc>=4?argv[3]:"nr";
        require(mode=="r"||mode=="n"||mode=="nr","unknown mode");
        bool matched=false;
        for(bool rays:{true,false})if(mode.find(rays?'r':'n')!=string::npos)
            for(int i:{5,6,2,1,3,4})if(argc<=4||argv[4]==boxes[i].name){
                slim::unit(e,store,boxes[i],rays,num,argv[2]);matched=true;
            }
        require(matched,"unknown group");return 0;
    }catch(const exception& e){cerr<<"ERROR "<<e.what()<<endl;return 1;}
}
