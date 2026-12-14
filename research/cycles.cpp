// Read the census ray certificates, replay each root, and compute the
// permutation of excursions in a single strip. No finite horizon test.
#define ANT_NO_MAIN
#include "census.cpp"
#include <mutex>

namespace cycles {
using namespace ant;
struct Root {
    unsigned m;
    Point b;
    int E,S,D,dx,dy,c,a,z,n,L,k;
    explicit Root(const string &line) {
        int count=sscanf(line.c_str(),"%u,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d",
              &m,&b.x,&b.y,&E,&S,&D,&dx,&dy,&c,&a,&z,&n,&L,&k);
        check(count==14 && m && m<65536 && k>0 && n>0 && n<=600000 && c>=1 &&
              S>=E && S<cap && E>=1,"malformed ray");
    }
};

struct Arc { int next=-1, shift=0; string bits; };
struct Reader {
    Engine e;
    vector<Arc> arcs;
    vector<int> seen;
    vector<tuple<int,int,int,int>> events[2];

    // Crossing number i is zero-based. Even i enters through the lower cut,
    // odd i enters through the upper cut. The other i is an exit.
    void follow(const Root& r,int columns){
        Patch shape(r.m,columns);
        auto v=e.run(shape,r.b);
        check(v.E==r.E && v.S==r.S && v.defects==r.D &&
              v.delta==Point{r.dx,r.dy},"inconsistent replay");
        int c=r.c, hi=c+4*r.k;
        check(r.b.h()-shape.height>=hi,"seed too close");
        events[0].clear();events[1].clear();
        arcs.resize(r.n);
        for(auto& a:arcs){a.next=-1;a.bits.clear();}
        int source=-1, used=0, pre=0, bad=0, d=0, t=0;
        unsigned hist=0;
        Point p{};
        for(;;){
            int end=t==0?r.S+104:t+104, mn=1000000,mx=-1000000;
            for(;t<end;t++){
                int b=t<r.S?e.bits[t]:st.word[(t-r.S)%104];
                hist=(hist<<1)|unsigned(b);
                d=turn(d,b); Point q=p+step[d];
                int u=p.h(),w=q.h();
                if(t>=r.S){mn=min(mn,u);mx=max(mx,u);}
                bool in=u>=c && u<hi;
                if(in){
                    check(source>=0&&t!=r.E-1,"strip ownership");
                    arcs[source].bits.push_back(char('0'+b));
                    used++;pre+=t<r.E;bad+=t>=9 && st.bad[hist&1023];
                }
                if(in!=(c<=w && w<hi)){
                    int side=max(u,w)==hi;
                    auto& chain=events[side];
                    int j=int(chain.size());
                    int phase=t+1<r.E?-1:(t+1-r.S+104)%104;
                    chain.emplace_back(q.x-q.y,d,phase,int(hist&511)+512*min(t+1,9));
                    check(j<r.n,"too many crossings");
                    if(in){
                        check(arcs[source].next<0&&j%2!=side,"double exit");
                        arcs[source].next=j;
                        arcs[source].shift=side?1:-1;
                        source=-1;
                    }else{
                        check(source<0&&arcs[j].bits.empty()&&j%2==side,"double entry");
                        source=j;
                    }
                }
                p=q;
            }
            int dh=v.delta.h();
            if((dh>=0&&mn+dh>=hi)||(dh<=0&&mx+dh<c))break;
            check(dh!=0&&t<2*cap,"non-escaping cut");
        }
        check(events[0]==events[1] && int(events[0].size())==r.n,"crossing mismatch");
        check(source<0&&used==r.L&&pre==r.a&&bad==r.z,"strip counts");
    }
};

using Profile=tuple<string,int,int,int,int,int,int,int,int>;
struct Counts {
    map<Profile,long long> profiles;
    map<string,long long> foreign;
    long long total=0;
    void merge(const Counts& b){
        for(const auto& kv:b.profiles)profiles[kv.first]+=kv.second;
        for(const auto& kv:b.foreign)foreign[kv.first]+=kv.second;
        total+=b.total;
    }
    void save(const string& folder) const {
        ofstream stats(folder+"/cycles.csv");
        stats<<"group,k,delay,extra,all,forward_W,backward_W,reverse116,wave2752,branches\n";
        for(auto &kv:profiles){
            auto [g,k,a,z,L,f,b,s,w]=kv.first;
            stats<<g<<','<<k<<','<<a<<','<<z<<','<<L<<','<<f<<','<<b
                 <<','<<s<<','<<w<<','<<kv.second<<'\n';
        }
        stats.close();check(bool(stats),"cannot write profiles");
        ofstream words(folder+"/cyclic-words.csv");
        words<<"length,cycles,least_rotation\n";
        for(const auto& kv:foreign)
            words<<kv.first.size()<<','<<kv.second<<','<<kv.first<<'\n';
        words.close();check(bool(words),"cannot write cyclic words");
    }
};
string canonical(const string& a){
    string r=a;
    for(size_t j=1;j<a.size();j++) r=min(r,a.substr(j)+a.substr(0,j));
    return r;
}
void rings(const string& group,const Root& r,Reader& reader,Counts& out){
    const static string ww=string(pattern)+pattern;
    reader.seen.assign(r.n,0);
    int plus=0,minus=0,V=0,G=0,sum=0;
    for(int i=0;i<r.n;i++)if(!reader.seen[i]){
        string w;int j=i,net=0;
        do{
            check(0<=j&&j<r.n&&!reader.seen[j],"not a permutation");
            reader.seen[j]=1;
            const Arc& a=reader.arcs[j];
            w+=a.bits;net+=a.shift;j=a.next;
        }while(j!=i);
        sum+=int(w.size());
        check(abs(net)==1 && !w.empty(),"non-unit winding");
        if(int(w.size())==104*r.k && ww.find(w.substr(0,104))<104 &&
           w.compare(104,string::npos,w,0,w.size()-104)==0){
            if(net>0)++plus;else ++minus;
        }else{
            if(net==-1 && w.size()==116)++V;
            else if(net==1 && w.size()==2752)++G;
            else throw runtime_error("unexpected cycle");
            out.foreign[canonical(w)]++;
        }
    }
    check(sum==r.L&&V+G<=1&&r.z==47*V+1324*G,"inconsistent cycles");
    out.profiles[{group,r.k,r.a,r.z,r.L,plus,minus,V,G}]++;out.total++;
}
} // cycles
// Usage: cycles NTHREADS OUTPUT_DIRECTORY 4x4:path/to/rays-0.csv [...]
int main(int argc,char**argv){
  using namespace cycles;
  try{
    check(argc>=4,"need threads, output folder and group:path files");
    int threads=stoi(argv[1]);
    check(threads>=1&&threads<=64,"thread limit");
    atomic<bool> failed{false};
    vector<Counts> local(threads);
    vector<thread> pool;
    mutex io;
    int f=3; ifstream input; string group;
    // Share the parse cursor in batches. Keep memory independent of the
    // number of rays, including for a single large worker file.
    for(int w=0;w<threads;w++)pool.emplace_back([&,w](){
        string here,line;
        try{
            vector<string> lines;Reader reader;
            while(!failed){
                {
                    lock_guard<mutex> guard(io);
                    if(!input.is_open()||!input){
                        if(f==argc)break;
                        if(input.is_open())input.close();
                        string spec=argv[f++];auto k=spec.find(':');
                        check(k!=string::npos,"missing group");
                        group=spec.substr(0,k);
                        input.open(spec.substr(k+1));
                        check(bool(getline(input,line)),"cannot read ray file");
                        if(!line.empty()&&line.back()=='\r')line.pop_back();
                        check(line==heading,"bad ray header");
                        cout<<spec<<endl;
                    }
                    here=group;lines.clear();
                    while(lines.size()<128&&getline(input,line))lines.push_back(line);
                    check(!input.bad(),"read failure");
                }
                for(auto& row:lines){
                    line=row;
                    Root r(line);
                    reader.follow(r,cols(here));
                    rings(here,r,reader,local[w]);
                }
            }
        }catch(const exception& ex){
            failed=true;
            lock_guard<mutex> guard(io);
            cerr<<here<<": "<<line<<": "<<ex.what()<<endl;
        }
    });
    for(auto& w:pool)w.join();
    check(!failed,"cycle calculation aborted");
    Counts s;
    for(auto& v:local)s.merge(v);
    s.save(argv[2]);
    cout<<"verified "<<s.total<<" branches, "<<s.foreign.size()<<" nonstandard necklaces"<<endl;
    return 0;
  }catch(const exception& ex){cerr<<"fatal: "<<ex.what()<<endl;return 1;}
}
