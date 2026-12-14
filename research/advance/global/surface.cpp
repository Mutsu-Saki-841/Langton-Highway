// Square problem: all lengths at a five-defect budget. 64-bit C++17.
// Use the prior audit's first-contact replayer and independently verified
// domain; no change to those files. See NOTES.md for scope and proof.
#define main archived_replay_driver
#include "../../audit/check.cpp"
#undef main
namespace surface {
constexpr int L=20, LIM=(1<<L)-1;
using Small = array<int,L>; // indices 5..19
struct State {
    uint32_t bits=0;
    // prev is the phase ending here (start phase + L code); -1 if unmatched.
    int prev=-1, begin=0, saved=0;
    Small bins{};
};
struct Suffix {
    vector<Byte> code;
    vector<State> prefix;
    vector<int> fixed;
    // code of low 20 bits: length of longest standard suffix when <20,
    // otherwise 20 plus its starting phase in the period.
    explicit Suffix(const Empty& blank): code(1<<L,0) {
        for(int len=1;len<=L;++len)
          for(int i=0;i<Period;++i) {
            int u=0;
            for(int j=0;j<len;++j) u=u*2+blank.word[(i+j)%Period];
            for(int a=u;a<=LIM;a+=1<<len) {
                if(len==L)require(code[a]<L,"ambiguous phase");
                code[a]=len==L?L+i:len;
            }
          }
        State st;
        prefix.push_back(st);
        for(int t=0;t<int(blank.bits.size());++t) {
            read(st,fixed,t,blank.bits[t]); st.saved=int(fixed.size());
            prefix.push_back(st);
        }
    }
    inline void read(State& s,vector<int>& lens,int t,unsigned bit)const{
        s.bits=s.bits*2+bit;
        int z=code[s.bits&LIM];
        if(t<L-1)z=min(t+1,z);
        // The current letter has index t. A token ending here covers t-19..t.
        if(z<L){
            ++s.bins[z];
            if(s.prev>=0){lens.push_back(t-s.begin);s.prev=-1;}
        }else{
            if(s.prev<0) s.begin=t-(L-1);
            else if(z!=(s.prev==L+Period-1?L:s.prev+1)){
                lens.push_back(t-s.begin);
                s.begin=t-(L-1);
            }
            s.prev=z;
        }
    }
    Small observe(const Replay& sim,const Answer& a,vector<int>& result,vector<int>& extra)const{
        int end=a.E+L-1, t=min(sim.hit,end);
        State s=prefix.at(t);
        extra.clear();
        // The sequence is read only up to E+18 inclusive; all possible
        // missing factors have started by E-1.
        for(;t<end;++t) read(s,extra,t,sim.out[t]);
        if(s.prev>=0)extra.push_back(end-s.begin);
        result.assign(fixed.begin(),fixed.begin()+s.saved);
        result.insert(result.end(),extra.begin(),extra.end());
        Small out{};
        int sum=0;
        for(int r=1;r<L;++r) {
            sum+=s.bins[r-1];
            out[r]=sum-(r-1);
        }
        if(out[10]!=a.D || out[4]!=0 || out[5]<0 || out[19]>a.E)
            throw runtime_error("counting suffixes");
        return out;
    }
};
struct Key {
    int m,x,y,n; // n=0..4 representative, or -1 eventual envelope
    auto tuple()const{return tie(m,x,y,n);}
    bool operator<(const Key& b)const{return tuple()<b.tuple();}
};
static ostream& operator<<(ostream& o,const Key& k){
    return o<<k.m<<','<<k.x<<','<<k.y<<','<<k.n;
}
struct Knot {
    int r,y,s; // value at r, slope immediately to its right
};
struct Curve {
    Key key{};
    int a=0,p=0; // large-r extrapolating line a+pr
    vector<Knot> knots;
    // f(r)=a+p*r-sum_l (l+1-r)_+, finite multiset of match lengths l.
    void build(Key id,int base,int slope,vector<int>& lengths){
        key=id;a=base;p=slope;
        int y=a+L*p, d=p+int(lengths.size());
        for(int t:lengths) y-=t+1-L;
        knots.clear();
        knots.push_back({L,y,d});
        sort(lengths.begin(),lengths.end());
        for(int t:lengths) {
            int r=t+1;
            if(r==knots.back().r)--knots.back().s;
            else{
                auto b=knots.back();
                knots.push_back({r,b.y+b.s*(r-b.r),b.s-1});
            }
        }
        auto b=knots.back();
        if(b.s!=p||b.y!=a+p*b.r||y<0)throw runtime_error("invalid curve");
    }
    bool dominates(const Curve& z)const{
        if(p<z.p || knots[0].y<z.knots[0].y || (p==z.p && a<z.a))return false;
        // Concavity: enough to check all knots of z and the asymptotic slope.
        size_t k=0;
        for(auto u:z.knots){
            while(k+1<knots.size()&&knots[k+1].r<=u.r)++k;
            auto b=knots[k];
            if(i64(b.y)+i64(b.s)*(u.r-b.r)<u.y)return false;
        }
        return true;
    }
};
struct Maximum {
    int value=-1;
    Key key{};
    void add(int y,Key id){
        if(y>value || (y==value && id<key)){value=y;key=id;}
    }
};
struct Row {
    i64 count=0;
    // raw pointwise maxima (including 60 X's); used for cross-checks
    array<Maximum,L> raw{};
    Maximum onset;
    // reduced short maxima exclude those 60 known placements
    array<Maximum,L> best{};
    int floor=-1;
    vector<Curve> curves;
    void put(const Curve& c){
        for(auto& z:curves)if(z.dominates(c)){
            if(c.key<z.key && c.dominates(z))z=c; // equal function
            return;
        }
        curves.erase(remove_if(curves.begin(),curves.end(),
                  [&](auto& z){return c.dominates(z);}),curves.end());
        curves.push_back(c);floor=max(floor,c.knots[0].y);
    }
    void emit(const Key& k,const Small& s){
        for(int r=6;r<L;++r)best[r].add(s[r],k);
    }
    void merge(const Row& z){
        count+=z.count;
        onset.add(z.onset.value,z.onset.key);
        for(int r=6;r<L;++r){
            best[r].add(z.best[r].value,z.best[r].key);
            raw[r].add(z.raw[r].value,z.raw[r].key);
        }
        for(auto& c:z.curves)put(c);
    }
};
struct Tables {
    vector<Row> row;
    i64 total=0,skipped=0,extended=0;
    map<pair<int,int>,int> gains;
    Row& at(int f){
        if(f<0 || f>8630)throw runtime_error("unexpected N5");
        if(size_t(f)>=row.size())row.resize(f+128);
        return row[f];
    }
    void merge(const Tables& z){
        total+=z.total;skipped+=z.skipped;extended+=z.extended;
        for(size_t i=0;i<z.row.size();++i)
            if(z.row[i].count)at(int(i)).merge(z.row[i]);
        for(auto [a,n]:z.gains)gains[a]+=n;
    }
    void save(ostream& o){
        for(size_t i=0;i<row.size();++i) {
            auto& b=row[i];
            if(!b.count)continue;
            o<<"F,"<<i<<','<<b.count<<','<<b.onset.value<<','<<b.onset.key;
            for(int r=6;r<L;++r)o<<','<<b.raw[r].value<<','<<b.raw[r].key;
            o<<'\n';
            if(b.best[6].value>=0) {
                o<<"S,"<<i;
                for(int r=6;r<L;++r)o<<','<<b.best[r].value<<','<<b.best[r].key;
                o<<'\n';
            }
            sort(b.curves.begin(),b.curves.end(),[](auto& x,auto& y){return x.key<y.key;});
            for(auto& c:b.curves) {
                o<<"C,"<<i<<','<<c.key<<','<<c.a<<','<<c.p;
                for(size_t k=1;k<c.knots.size();++k){
                    auto z=c.knots[k];
                    o<<','<<z.r-1<<','<<c.knots[k-1].s-z.s;
                }
                o<<'\n';
            }
        }
        for(auto [a,n]:gains)o<<"G,"<<a.first<<','<<a.second<<','<<n<<'\n';
    }
};
struct Item {
    int m;
    vector<Certificate> roots;
    int points=0,bases=0;
    i64 steps=0;
    Peak high,ten;
    void add(Point b,Answer a){
        steps+=a.S+Period;
        high.add(a.E,m,b);ten.add(a.D,m,b);
    }
};
struct Job {
    Replay sim;
    const Domain& domain;
    const Suffix& dict;
    Tables results;
    Curve buf;
    vector<int> lengths,tmp,prev,stat;
    explicit Job(const Empty& e,const Domain& w,const Suffix& t):sim(e),domain(w),dict(t){}
    void one(Item& task,const vector<Point>& shape,Point b){
        auto a=sim.run(shape,b);
        task.add(b,a);++task.points;
        Small s=dict.observe(sim,a,lengths,tmp);
        int f=s[5];
        Row& row=results.at(f);
        Key id{task.m,b.first,b.second,0};
        ++row.count; ++results.total;
        row.onset.add(a.E,id);
        for(int r=6;r<L;++r)row.raw[r].add(s[r],id);
        if(task.m==0x453a && f>=225 && f<285 && b==Point{425-2*f,454-2*f}){
            ++results.skipped; return;
        }
        row.emit(id,s);
        if(a.E<row.floor)return;
        buf.build(id,a.E,0,lengths);
        row.put(buf);
    }
    void ray(Item& task,const vector<Point>& shape,const Certificate& z){
        int m=task.m;
        int c=z.delay/104;
        require(z.k==1 && z.extra==0 && c*104==z.delay && c>=1 && c<=6,"root type");
        int f=-1, e=0; Small at4{};
        for(int n=0;n<=5;++n){
            Point b=z.b-Point{2*n,2*n};
            auto a=sim.run(shape,b);
            auto s=dict.observe(sim,a,lengths,tmp);
            Key id{m,z.b.first,z.b.second,n};
            if(!n){
                require(a.S==z.S && a.delta==z.delta && a.E==z.E && a.D==z.D,"initial data");
                f=s[5]; ++task.bases;task.add(b,a);
            }
            if(a.E!=z.E+n*z.delay || s[5]!=f || s[10]!=z.D)throw runtime_error("affine invariant");
            auto& row=results.at(f);
            if(!n) {
                ++row.count; ++results.total;
                row.onset.add(a.E,id);
                for(int r=6;r<L;++r)row.raw[r].add(s[r],id);
            } else ++results.extended;
            if(n<4){
                row.emit(id,s);
                if(a.E>=row.floor){
                    buf.build(id,a.E,0,lengths);
                    row.put(buf);
                }
            }else if(n==4){
                e=a.E; at4=s;
                prev.swap(lengths);
                row.emit(id,s); // actual n=4 point for short lengths
            }else{
                require(s==at4,"first nineteen increments");
                // No sorting yet: compare maximal matches in chronological order.
                if(lengths.size()!=prev.size())throw runtime_error("phase run count");
                int d=0,j=0;
                stat.clear();
                for(size_t t=0;t<prev.size();++t){
                    int delta=lengths[t]-prev[t];
                    if(delta<0 || delta%104)throw runtime_error("phase run change");
                    if(!delta)stat.push_back(prev[t]);
                    else{d+=delta;++j;e-=prev[t]+1;}
                }
                if(!j || d!=z.delay)throw runtime_error("unaccounted periods");
                ++results.gains[{c,j}];
                id.n=-1;
                buf.build(id,e,j,stat);
                row.put(buf);
            }
        }
    }
    void handle(Item& t,bool rays){
        int m=t.m;
        auto shape=domain.box.shape(m);
        if(!rays){
            for(auto z:domain.anchors)if((m&z.near)&&(m&z.hit))one(t,shape,z.p);
            require(t.points==domain.counts.at(m).first,"finite coverage");
            return;
        }
        int far=0;
        for(auto p:shape)far=max(far,-height(p));
        map<Point,int> needed;
        for(auto a:domain.lanes)if(m&a.second)
            needed[a.first]=(m==0x4238 && a.first==Point{-29,0})?1023:1;
        for(const auto& z:t.roots) {
            auto b=z.b;
            int h=height(b)-far;
            Point key{b.first-b.second,parity(b.first)};
            int k=(m==0x4238 && key==Point{-29,0})?10:1;
            require(h>=Height && k==z.k,"bad residue");
            int q=(h-Height)/4, flag=1<<(q%k);
            require(needed.at(key)&flag,"duplicate residue");
            needed.at(key)^=flag;
            if(z.extra==0)ray(t,shape,z);
            else {
                require((k==1 && z.delay==220 && z.extra==47)||
                        (k==10 && z.delay==6912 && z.extra==1324),"wrong excluded branch");
                ++results.skipped;
            }
            for(;q>=k;q-=k){b=b+Point{2*k,2*k};one(t,shape,b);}
        }
        for(auto a:needed)require(a.second==0,"missing ray");
    }
};

void run(const Empty& ref,const Domain& d,const Suffix& dict, int threads,
         const fs::path& dst,const string& name){
    const bool bench=name=="mini"||name=="mini-rays";
    const bool rays=name=="rays"||name=="mini-rays";
    int unit=bench||rays?0:stoi(name);
    require(unit>=0&&unit<16,"bad unit");
    fs::path output=dst/(name+".csv");
    require(!fs::exists(output),"already exists "+output.string());
    auto start=Clock::now();
    vector<Item> work;
    vector<int> offset(65536,-1);
    for(auto [m,ct]:d.counts) {
        if(!rays && (m>>12)!=unit)continue;
        if(bench && work.size()>=30 && m!=0x453a && m!=0x597f && m!=0x4238)continue;
        offset[m]=int(work.size());
        work.emplace_back(); work.back().m=m;
    }
    if(rays)csv(dst/"branches.csv","mask,bx,by,E,S,D,dx,dy,c,delay,extra,cross,all,k",
        [&](const string& line){
            auto [m,x,y,e,s,a,dx,dy,c,delay,ex,q,mass,k]=small<14>(line);
            require(m>0&&m<65536,"mask");
            if(offset[m]<0){require(bench,"unknown mask");return;}
            work[offset[m]].roots.push_back({{x,y},e,s,a,{dx,dy},c,delay,ex,q,mass,k});
        });
    vector<thread> pool;
    atomic<size_t> next{0};
    atomic<bool> abort{false};
    vector<string> errors(threads);
    vector<Tables> workers(threads);
    vector<i64> steps(threads);
    for(int k=0;k<threads;++k)pool.emplace_back([&,k](){
        int m=-1;
        try {
            Job h(ref,d,dict);
            while(!abort){
                size_t j=next.fetch_add(1);
                if(j>=work.size())break;
                m=work[j].m;
                h.handle(work[j],rays);
            }
            steps[k]=h.sim.updates;
            workers[k]=move(h.results);
        }catch(const exception& e){abort=true;errors[k]=to_string(m)+" "+e.what();}
    });
    for(auto& x:pool)x.join();
    Tables final;
    i64 cost=0;
    for(int k=0;k<threads;++k){
        if(errors[k].size())throw runtime_error(errors[k]);
        final.merge(workers[k]);cost+=steps[k];
    }
    fs::path tmp=dst/(name+".part");
    ofstream f(tmp,ios::binary);
    require(bool(f),"open");
    i64 points=0,bases=0,certs=0;
    for(auto& item:work) {
        f<<"M,"<<item.m<<','<<item.points<<','<<item.bases<<','<<item.steps;
        for(auto p:{item.high,item.ten})f<<','<<p.value<<','<<p.b.first<<','<<p.b.second;
        f<<'\n';
        points+=item.points;bases+=item.bases;certs+=item.steps;
    }
    final.save(f);
    f<<"T,"<<work.size()<<','<<points<<','<<bases<<','<<certs<<','<<final.skipped<<','<<final.extended<<','<<cost<<'\n';
    f.close();require(!f.fail(),"write error");
    require(points+bases==final.total && final.extended==5*bases,"count mismatch");
    if(!bench&&rays)require(points==2939 && bases==1832942 && final.skipped==27,"ray coverage");
    fs::rename(tmp,output);
    double sec=chrono::duration<double>(Clock::now()-start).count();
    cout<<"PASS "<<name<<" finite="<<points<<" ordinary="<<bases<<" steps="<<cost
        <<" elapsed="<<sec<<" sec, "<<double(cost)/sec<<" moves/s"<<endl;
}
} // namespace
int main(int argc,char** argv){
    try{
        require(argc>=4,"usage: surface THREADS OUTPUT_DIR {mini|mini-rays|0..15|rays|all} ...");
        int num=stoi(argv[1]);require(num>0&&num<=64,"threads");
#ifdef _WIN32
        require(SetPriorityClass(GetCurrentProcess(),BELOW_NORMAL_PRIORITY_CLASS)!=0,"priority");
#endif
        Empty ref;Domain d(ref,boxes[0]);surface::Suffix dict(ref);
        for(int j=3;j<argc;++j) {
            string name=argv[j];fs::path dir=argv[2];
            if(name=="all"){
                for(int u=-1;u<16;++u){
                    string t=u<0?"rays":to_string(u);
                    if(!fs::exists(dir/(t+".csv")))surface::run(ref,d,dict,num,dir,t);
                }
            }else surface::run(ref,d,dict,num,dir,name);
        }
    }catch(const exception& e){cerr<<"ERROR "<<e.what()<<endl;return 1;}
}

