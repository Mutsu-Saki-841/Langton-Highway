// Independent all-radius replayer and monotone reductions. C++17.
// The original full run from time zero is used, with a separate prefix test
// for long windows. The reciprocal no-radius implementation uses suffixes.
#ifdef _WIN32
#define NOMINMAX
#include <windows.h>
#undef near
#undef far
#endif
#define main archived_primary_census
#include "../../census.cpp"
#undef main
#include <filesystem>
#include <charconv>
#include <numeric>

namespace joint {
using namespace ant;
namespace fs=std::filesystem;
using i64=int64_t;
constexpr int K=20,MAXF=8630;
using Counts=array<int,15>;    // N5..N19
using Digest=array<i64,9>;    // masks, near, predecessor, ordinary, positive, aligned, extra aligned, inactive, maximum radius
using Name=array<int,3>;      // mask, x, y
using Root=array<int,14>;
using HRow=array<int,3>;      // starts, slope at right boundary etc.
int rad(const Name& q){return max(abs(q[1]),abs(q[2]));}

struct PrefixTable {
    vector<uint8_t> tags;
    PrefixTable():tags(1u<<K,0){
        string w=string(pattern)+pattern;
        for(int r=10;r<=K;++r)for(int j=0;j<104;++j){
            int u=stoi(w.substr(j,r),nullptr,2)<<(K-r);
            if(r==K)check(tags[u]==K-1,"phase or dictionary");
            fill(tags.begin()+u,tags.begin()+u+(1<<(K-r)),uint8_t(r==K?K+j:r));
        }
        check(count_if(tags.begin(),tags.end(),[](int z){return z>=K;})==104,"phase count");
    }
    // The t-th register contains exactly t..t+19. The histogram counts
    // starts < E, avoiding any special padding for the beginning of time.
    Counts read(const Engine& run,const Result& x,vector<int>& runs)const{
        int count[K+1]{},prev=-1,end=0;
        runs.clear();
        uint32_t reg=0;
        for(int t=x.E+K-2;t>=x.E;--t)reg=(reg>>1)|(unsigned(run.bits[t])<<(K-1));
        for(int t=x.E-1;t>=0;--t){
            reg=(reg>>1)|(unsigned(run.bits[t])<<(K-1));
            int z=tags[reg];
            if(z<K){
                ++count[z];
                if(prev>=0){runs.push_back(end-t-1);prev=-1;}
            }else{
                ++count[K];
                if(prev<0)end=t+K;
                else if(prev!=(z==K+103?K:z+1)){
                    runs.push_back(end-t-1);
                    end=t+K;
                }
                prev=z;
            }
        }
        if(prev>=0)runs.push_back(end);
        Counts out{};
        copy(x.costs.begin(),x.costs.end(),out.begin());
        check(out[5]==count[0],"ten-letter prefix count");
        for(int r=11;r<K;++r)out[r-5]=out[r-6]+count[r-1];
        return out;
    }
};
struct Short {
    int value;
    Name key;
    int radius()const{return rad(key);}
};
// Strict record values with increasing radius. Break ties first by
// smaller radius, then by the canonical identity (mask,x,y).
void add(vector<Short>& list,Short z){
    int r=z.radius();
    auto near=lower_bound(list.begin(),list.end(),r,[](auto& a,int y){return a.radius()<y;});
    if(near!=list.begin() && (near-1)->value>=z.value)return;
    if(near!=list.end() && near->radius()==r &&
            (near->value>z.value || (near->value==z.value && near->key<=z.key)))return;
    auto last=near;
    while(last!=list.end() && last->value<=z.value)++last;
    if(last==near)list.insert(near,z);
    else{*near=z;list.erase(near+1,last);}
}
struct Knot {int start,value,slope;};
struct Curve {
    Name key{};
    int radius=0,a=0,p=0;
    array<int,6> ell{}; // sorted L_i+1 for the growing matches
    vector<Knot> seg;
    void prepare(Name z,int onset,vector<int>& fixed,const vector<int>& grow){
        key=z;radius=rad(z);p=int(grow.size());
        check(p<=6,"too many mobile matches");
        copy(grow.begin(),grow.end(),ell.begin());
        sort(ell.begin(),ell.begin()+p);
        a=onset;
        for(int i=0;i<p;++i){check(ell[i]>K,"mobile length");a-=ell[i];}
        int v=a+p*K;
        for(int l:fixed)v-=l+1-K;
        check(v>=0,"N20 negative");
        seg.clear();
        seg.push_back({K,v,p+int(fixed.size())});
        sort(fixed.begin(),fixed.end());
        for(int l:fixed){
            check(l>=K,"fixed length");
            if(seg.back().start==l+1)--seg.back().slope;
            else{
                auto t=seg.back();
                seg.push_back({l+1,t.value+(l+1-t.start)*t.slope,t.slope-1});
            }
        }
        auto end=seg.back();
        check(end.slope==p && end.value==a+p*end.start,"curve arithmetic");
    }
    // Sufficient, transitive and independent of the formula applied in
    // advance/global. Compare each affine term in the minimum over h,
    // in both parities of R, at all the knots of the lower curve.
    bool covers(const Curve& z)const{
        if(radius>z.radius || p!=z.p || a<z.a || seg[0].value<z.seg[0].value)return false;
        int margin=0;
        if(p){
            int diff=0;
            int dr=52*(radius-z.radius+(abs(radius-z.radius)&1));
            for(int i=0;i<p;++i){
                diff+=z.ell[i]-ell[i]+dr;
                margin=max(margin,diff);
            }
            if(a<z.a+margin || seg[0].value<z.seg[0].value+margin)return false;
        }
        size_t i=0;
        for(auto k:z.seg){
            while(i+1<seg.size()&&seg[i+1].start<=k.start)++i;
            auto t=seg[i];
            if(i64(t.value)+i64(t.slope)*(k.start-t.start)<k.value+margin)return false;
        }
        return true;
    }
    void write(ostream& out,int f)const{
        out<<"C,"<<f;
        for(int v:key)out<<','<<v;
        out<<','<<a<<','<<p;
        for(int i=0;i<p;++i)out<<','<<ell[i];
        for(size_t j=1;j<seg.size();++j)
            out<<','<<seg[j].start-1<<','<<seg[j-1].slope-seg[j].slope;
        out<<'\n';
    }
};
void add(vector<Curve>& list,const Curve& z){
    for(auto& old:list)if(old.covers(z)){
        if(z.key<old.key && z.covers(old))old=z;
        return;
    }
    list.erase(remove_if(list.begin(),list.end(),[&](auto& old){return z.covers(old);}),list.end());
    list.push_back(z);
}
struct Row {
    array<vector<Short>,15> small;
    vector<Curve> longwin; // small population per exact cost
    void set_short(Name name,const Counts& costs){
        for(int j=0;j<15;++j)add(small[j],{costs[j],name});
    }
    void merge(const Row& y){
        for(int j=0;j<15;++j)for(auto z:y.small[j])add(small[j],z);
        for(auto& w:y.longwin)add(longwin,w);
    }
    void save(int f,ostream& out){
        for(int j=0;j<15;++j)for(auto z:small[j]){
            out<<"S,"<<f<<','<<j+5<<','<<z.value;
            for(int h:z.key)out<<','<<h;
            out<<'\n';
        }
        sort(longwin.begin(),longwin.end(),[](auto& a,auto& b){return a.key<b.key;});
        for(auto& w:longwin)w.write(out,f);
    }
};
struct Summary {
    vector<Row> rows;
    vector<array<i64,3>> counts; // finite singleton, ordinary, positive root
    map<array<int,2>,i64> prefix;
    Digest totals{};
    Summary():rows(MAXF+1),counts(MAXF+1){}
    void join(const Summary& s){
        for(int j=0;j<=MAXF;++j){
            for(int i=0;i<3;++i)counts[j][i]+=s.counts[j][i];
            rows[j].merge(s.rows[j]);
        }
        for(auto& kv:s.prefix)prefix[kv.first]+=kv.second;
        for(int j=0;j<8;++j)totals[j]+=s.totals[j];
        totals[8]=max(totals[8],s.totals[8]);
    }
    // Optional final sweep across exact costs. It preserves all maxima
    // with upper bounds on both cost and radius, plus feasible witnesses.
    void save(const fs::path& out,bool collapse){
        fs::path part=out;part.replace_extension(".part");
        ofstream target(part,ios::binary);
        check(bool(target),"output");
        Row frontier;
        map<int,vector<Curve>> active;
        for(int f=0;f<=MAXF;++f){
            auto h=counts[f];
            if(h[0]||h[1]||h[2])target<<"H,"<<f<<','<<h[0]<<','<<h[1]<<','<<h[2]<<'\n';
            if(!collapse){rows[f].save(f,target);continue;}
            for(int j=0;j<15;++j){
                for(auto w:rows[f].small[j]){
                    bool ok=true;
                    for(auto u:frontier.small[j]){
                        if(u.radius()>w.radius())break;
                        if(u.value>=w.value){ok=false;break;}
                    }
                    if(ok){
                        target<<"S,"<<f<<','<<j+5<<','<<w.value;
                        for(int z:w.key)target<<','<<z;
                        target<<'\n';
                        add(frontier.small[j],w);
                    }
                }
            }
            auto& pack=rows[f].longwin;
            sort(pack.begin(),pack.end(),[](auto& a,auto& b){return a.key<b.key;});
            for(auto& w:pack){
                auto& old=active[w.p];
                if(any_of(old.begin(),old.end(),[&](auto& z){return z.covers(w);}))continue;
                w.write(target,f);
                add(old,w);
            }
        }
        for(auto& kv:prefix)target<<"K,"<<kv.first[0]<<','<<kv.first[1]<<','<<kv.second<<'\n';
        target<<'T';
        for(auto s:totals)target<<','<<s;
        target<<'\n';
        target.close();check(!target.fail(),"write");
        fs::rename(part,out);
    }
};


struct Job {
    const Catalogue& cat;
    const PrefixTable& table;
    Engine e;
    Summary& res;
    array<vector<int>,6> lengths;
    array<Counts,6> shortvals;
    vector<int> fixed,mobile;
    Curve buffer;
    Job(const Catalogue& c,const PrefixTable& st,Summary& s):cat(c),table(st),res(s){}
    void single(Name key,const Counts& w,int onset,vector<int>& ls){
        auto& row=res.rows.at(w[0]);
        row.set_short(key,w);
        int r=rad(key);
        // Each ordinary plateau is also an upper envelope. To remove a
        // finite player here use ONLY a genuinely finite lower-radius one.
        for(auto& g:row.longwin)if(!g.p && g.radius<=r && g.seg[0].value>onset)return;
        buffer.prepare(key,onset,ls,{});
        add(row.longwin,buffer);
    }
    void ordinary(const Patch& a,Point b,const Result& x,const Cut& c){
        int delay=c.delay;
        check(c.strideV==1 && delay%104==0 && delay>=104 && delay<=624,"ordinary type");
        int p=delay/104;
        check(b.x<0&&b.y<0,"nonaffine radius");
        shortvals[0]=table.read(e,x,lengths[0]);
        for(int j=1;j<=5;++j){
            auto y=e.run(a,b+v*j);
            res.totals[6]+=y.S+P;
            check(y.E==x.E+j*delay && y.defects==x.defects && y.costs==x.costs,"ray invariants");
            shortvals[j]=table.read(e,y,lengths[j]);
        }
        auto& l4=lengths[4];auto& l5=lengths[5];
        check(l4.size()==l5.size() && shortvals[4]==shortvals[5],"phase components");
        auto first=4;
        for(int j=3;j>=0;--j){
            if(lengths[j].size()!=l4.size() || shortvals[j]!=shortvals[4])break;
            bool ok=true;
            for(size_t h=0;h<l4.size();++h)if(l4[h]-lengths[j][h]!=(4-j)*(l5[h]-l4[h])){ok=false;break;}
            if(!ok)break;
            first=j;
        }
        ++res.prefix[{p,first}];
        for(int t=0;t<first;++t)single({int(a.mask),b.x-2*t,b.y-2*t},shortvals[t],x.E+t*delay,lengths[t]);
        mobile.clear();fixed.clear();
        for(size_t h=0;h<l4.size();++h){
            int gain=l5[h]-l4[h];
            check(gain==0 || gain==104,"two cores in one match");
            if(gain)mobile.push_back(lengths[first][h]+1);
            else fixed.push_back(lengths[first][h]);
        }
        check(int(mobile.size())==p,"missed insertion");
        Name name{int(a.mask),b.x-2*first,b.y-2*first};
        auto& row=res.rows.at(x.costs[0]);
        row.set_short(name,shortvals[first]);
        buffer.prepare(name,x.E+delay*first,fixed,mobile);
        add(row.longwin,buffer);
    }
    void mark(const Patch& shape,Point b,const Result& x,int kind){
        ++res.totals[kind];
        res.totals[5]+=x.S+104;
        res.totals[8]=max<i64>(res.totals[8],b.r());
        ++res.counts.at(x.costs[0])[max(0,kind-2)];
        if(kind<=2)
            single({int(shape.mask),b.x,b.y},table.read(e,x,lengths[0]),x.E,lengths[0]);
    }
    void nearfield(int mask){
        ++res.totals[0];
        Patch shape(mask);
        for(Point b:cat.direct(shape))mark(shape,b,e.run(shape,b),1);
    }
    void rays(int mask,const vector<Root>& roots){
        ++res.totals[0];
        Patch shape(mask);
        vector<Root> found;
        for(auto b:cat.frontier(shape)){
            int step=(mask==0x4238 && b.x-b.y==-29 && b.x%2==0)?10:1;
            for(int j=0;j<step;++j)for(Point z=b+v*j;;z=z+v*step){
                int h=z.h()-shape.height;
                auto x=e.run(shape,z);
                auto c=e.pump(x,h,step);
                if(!c.c){
                    check(h<1024,"no certified cut");
                    mark(shape,z,x,2);
                    continue;
                }
                found.push_back({mask,z.x,z.y,x.E,x.S,x.defects,x.delta.x,x.delta.y,
                                 c.c,c.delay,c.extra,c.cross,c.all,step});
                mark(shape,z,x,c.extra?4:3);
                if(!c.extra)ordinary(shape,z,x,c);
                else check((c.extra==47 && c.delay==220 && step==1) ||
                           (c.extra==1324 && c.delay==6912 && step==10),"unclassified growth");
                break;
            }
        }
        sort(found.begin(),found.end());
        check(found==roots,"recomputed cuts differ from archive");
    }
};

template<class Func>void parse(istream& in,Func fn){
    string line;
    vector<int> row;
    while(getline(in,line)){
        if(!line.empty()&&line.back()==char(13))line.pop_back();
        check(line.size()>=3,"short record");
        row.clear();
        const char* a=line.data();
        const char* end=a+line.size();
        int kind=0;
        if(*a>='A' && *a<='Z'){
            kind=*a;
            check(a[1]==',',"record type");
            a+=2;
        }
        while(a<end){
            int x;auto r=from_chars(a,end,x);
            check(r.ec==errc(),"input number");
            row.push_back(x);a=r.ptr;
            if(a==end)break;
            check(*a==',',"comma");++a;
        }
        fn(kind,row);
    }
    check(in.eof(),"reading input");
}
struct Inputs {
    Catalogue cat{256};
    PrefixTable table;
    vector<vector<Root>> roots;
    explicit Inputs(const fs::path& file):roots(65536){
        ifstream z(file);
        string line;getline(z,line);
        if(!line.empty()&&line.back()==char(13))line.pop_back();
        check(line==heading,"wrong header");
        int n=0;
        parse(z,[&](int kind,const vector<int>& q){
            check(q.size()==14 && !kind && q[0]>0 && q[0]<65536 && accept(q[0],"4x4"),"root record");
            Root w{};
            copy(q.begin(),q.end(),w.begin());
            roots[w[0]].push_back(w);++n;
        });
        for(auto& a:roots)sort(a.begin(),a.end());
        check(n==1832969,"square root count");
    }
};

void generate(const fs::path& dst,string id,const Inputs& in,int workers){
    bool remote=id=="rays" || id=="tiny-rays";
    bool bench=id=="tiny-rays" || id=="tiny";
    int unit=remote||bench?0:stoi(id);
    check(unit>=0 && unit<16,"unit id");
    auto filename=dst/(id+".csv");
    check(!fs::exists(filename),"unit already exists");
    auto start=chrono::steady_clock::now();
    vector<int> masks;
    for(int m=1;m<65536;++m){
        if(!accept(m,"4x4"))continue;
        if(!remote && !bench && m/4096!=unit)continue;
        if(bench && masks.size()>=32 && m!=0x453a && m!=0x4238 && m!=0x597f &&
             m!=0xb2f3 && m!=0x8fb5 && m!=0xbd9f && m!=0x0ca3 && m!=0x9925)continue;
        masks.push_back(m);
    }
    vector<thread> pool;
    vector<Summary> sums(workers);
    atomic<size_t> next{0};
    atomic<bool> abort{false};
    vector<string> errors(workers);
    for(int j=0;j<workers;++j)pool.emplace_back([&,j]{
        int m=0;
        try{
            Job job(in.cat,in.table,sums[j]);
            while(!abort){
                auto k=next.fetch_add(1);
                if(k>=masks.size())break;
                m=masks[k];
                if(remote)job.rays(m,in.roots[m]);else job.nearfield(m);
            }
        }catch(const exception& e){errors[j]=to_string(m)+" "+e.what();abort=true;}
    });
    for(auto& t:pool)t.join();
    for(auto& s:errors)if(!s.empty())throw runtime_error(s);
    Summary answer;
    for(auto& a:sums)answer.join(a);
    auto& t=answer.totals;
    check(t[0]==int(masks.size()),"missing masks");
    if(remote && !bench)check(t[2]==2939 && t[3]==1832942 && t[4]==27,"remote coverage");
    // The intermediate output keeps exact f frontiers for a second audit.
    answer.save(filename,false);
    double sec=chrono::duration<double>(chrono::steady_clock::now()-start).count();
    cout<<"PASS "<<id<<" masks="<<t[0]<<" aligned="<<t[5]<<" extra="<<t[6]<<" seconds="<<sec
        <<" rate="<<double(t[5]+t[6])/sec<<endl;
}

void collect(const fs::path& dst,bool bench){
    auto name=dst/(bench?"demo.csv":"reduced.csv");
    check(!fs::exists(name),"reduction already exists");
    vector<string> names={bench?"tiny-rays":"rays"};
    if(bench)names.push_back("tiny");else for(int j=0;j<16;++j)names.push_back(to_string(j));
    Summary answer;
    vector<int> grow,fixed;
    Curve c;
    for(auto id:names){
        ifstream f(dst/(id+".csv"));
        check(bool(f),"unit not found");
        string l;
        bool end=false;
        i64 samples=0;
        stringstream lines;
        while(getline(f,l)){
            check(!end && !l.empty(),"unexpected line");
            if(l[0]=='T'){
                replace(l.begin(),l.end(),',',' ');
                istringstream z(l.substr(1));
                Digest t{};
                for(auto& v:t)check(bool(z>>v),"bad totals");
                for(int j=0;j<8;++j)answer.totals[j]+=t[j];
                answer.totals[8]=max(answer.totals[8],t[8]);
                samples-=t[1]+t[2]+t[3]+t[4];
                end=true;
            }else lines<<l<<'\n';
        }
        check(end && f.eof(),"incomplete unit");
        parse(lines,[&](int k,auto& a){
            if(k=='K'){check(a.size()==3,"K data");answer.prefix[{a[0],a[1]}]+=a[2];return;}
            int b=a.at(0);auto& row=answer.rows.at(b);
            if(k=='H'){
                check(a.size()==4,"H data");
                for(int h=0;h<3;++h){answer.counts[b][h]+=a[h+1];samples+=a[h+1];}
            }else if(k=='S'){
                check(a.size()==6,"S data");
                add(row.small.at(a[1]-5),{a[2],{a[3],a[4],a[5]}});
            }else if(k=='C'){
                int p=a.at(5);
                check(0<=p && p<=6 && a.size()>=size_t(6+p) && (a.size()-6-p)%2==0,"C data");
                grow.assign(a.begin()+6,a.begin()+6+p);
                fixed.clear();
                for(size_t i=6+p;i<a.size();i+=2){
                    check(a[i]>=20 && a[i+1]>0 && a[i+1]<600000,"fixed matches");
                    fixed.insert(fixed.end(),a[i+1],a[i]);
                }
                c.prepare({a[1],a[2],a[3]},accumulate(grow.begin(),grow.end(),a[4]),fixed,grow);
                add(row.longwin,c);
            }else check(false,"unknown line");
        });
        check(!samples,"histogram mismatch");
        cout<<"read "<<id<<endl;
    }
    auto& t=answer.totals;
    if(!bench)check(t[0]==115712 && t[1]==210200761 && t[2]==2939 &&
            t[3]==1832942 && t[4]==27 && t[5]==3404660693189LL,"representatives");
    // A single inactive representative covers all untouched placements.
    // The minimal inactive radius is checked separately by positive.py.
    Engine q;
    auto x=q.run(Patch(1),{-8,-7});
    check(x.E==9977 && x.costs[0]==199 && x.defects==4542,"inactive");
    auto& row=answer.rows[199];
    row.set_short({1,-8,-7},PrefixTable().read(q,x,fixed));
    c.prepare({1,-8,-7},9977,fixed,{});
    add(row.longwin,c);
    ++t[7];
    answer.save(name,true);
    cout<<"PASS "<<name.string()<<endl;
}
} // namespace joint
int main(int argc,char** argv){
    using namespace joint;
    try{
        if(argc==3 && (string(argv[1])=="reduce"||string(argv[1])=="demo")){
            collect(argv[2],string(argv[1])=="demo");return 0;
        }
        check(argc>=5,"expected: joint THREADS DIR branches.csv {all|0..15|rays|tiny|tiny-rays} ... / joint {reduce|demo} DIR");
        int num=stoi(argv[1]);check(num>=1 && num<=32,"worker count");
#ifdef _WIN32
        check(bool(SetPriorityClass(GetCurrentProcess(),BELOW_NORMAL_PRIORITY_CLASS)),"priority");
#endif
        fs::path dir=argv[2];Inputs in(argv[3]);
        for(int j=4;j<argc;++j){
            string id=argv[j];
            if(id=="all"){
                for(int u=-1;u<16;++u){
                    string key=u<0?"rays":to_string(u);
                    if(!fs::exists(dir/(key+".csv")))generate(dir,key,in,num);
                }
            }else generate(dir,id,in,num);
        }
    }catch(const exception& e){cerr<<"ERROR "<<e.what()<<endl;return 1;}
}
