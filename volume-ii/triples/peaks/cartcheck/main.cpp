// Verify every chart representative and every active coordinate unit vector.
// C++17. Input consists of length-framed source, P/W/G, Q and A text sections.
#include "physical.hpp"
#include <charconv>
#include <cstdlib>
#include <sstream>
#include <string_view>
#ifdef _WIN32
#include <fcntl.h>
#include <io.h>
#endif

namespace {
using namespace direct;
using namespace std;
string where;
int sourceId=-1,chartId=-1,axisNo=-1;
Vec copies{};
struct Reader {
    string_view text;
    Reader line() {
        auto n=text.find('\n');require(n!=string_view::npos,"short packet");
        auto part=text.substr(0,n);text.remove_prefix(n+1);return {part};
    }
    string_view word(){
        auto n=text.find(' ');
        require(n!=0&&!text.empty(),"missing token");
        auto part=text.substr(0,n);
        text.remove_prefix(n==string_view::npos?text.size():n+1);
        return part;
    }
    int number(int lo=0,int hi=4000000) {
        auto t=word();int v=0;
        auto end=t.data()+t.size();
        auto z=from_chars(t.data(),end,v);
        require(z.ec==errc{}&&z.ptr==end&&v>=lo&&v<=hi,"bad integer");
        return v;
    }
    template<size_t N> array<int,N> ints(int lo=0,int hi=4000000) {
        array<int,N> a{};
        for(auto& v:a)v=number(lo,hi);
        return a;
    }
    Runs lengths(){
        int n=number(0,200000);Runs r;r.reserve(n);
        while(n--)r.push_back(number(26));
        sort(r.begin(),r.end());return r;
    }
    void end() const {require(text.empty(),"trailing data");}
};
struct Ray {
    int type=0,mask=0,q=0;
};
struct Wheel {
    int total=0;
    Readout profile;
    void add(const Wheel& v) {
        total+=v.total;
        require(total<=4000000,"too many ring events");
        for(int i=0;i<19;i++)profile.defects[i]+=v.profile.defects[i];
        profile.runs.insert(profile.runs.end(),v.profile.runs.begin(),v.profile.runs.end());
    }
};
Wheel inspect(string_view w) {
    int n=int(w.size());require(n>0&&n<=4000000,"ring bounds");
    string raw=w.data()?string(w):string();
    for(auto& v:raw){require(v=='0'||v=='1',"ring alphabet");v-='0';}
    for(int i=0;i<20;i++)raw.push_back(raw[i%n]);
    return {n,dictionary.count(raw,n,true)};
}
struct Source {
    int dim=0,begin=-1,end=-1;
    Seeds origin{};
    array<Ray,3> ray{};
    array<Wheel,3> wheel{};
    void load(Reader s){
        int T=s.number();dim=s.number(0,3);s.number(-1,dim-1);
        for(auto& p:origin){p.x=s.number(-100000,100000);p.y=s.number(-100000,100000);}
        for(int j=0;j<dim;j++) {
            int a=s.number(-2,2),m=s.number(1,7),b=s.number(-100000,100000);
            int q=s.number(1,1024);s.number(0,T);
            require(a!=0&&(a>0?b>0:b+4*q<=0),"strip at origin");
            for(int i=0;i<3;i++) {
                int h=origin[i].x+(abs(a)==1?origin[i].y:-origin[i].y);
                require(((m>>i&1)==(a>0))?h>=b+4*q:h<b,"strip and seed inconsistent");
            }
            ray[j]={a,m,q};
        }
        s.end();
    }
    Seeds place(Vec base,int step) const {
        auto p=origin;
        for(int j=0;j<dim;j++) {
            auto [a,m,q]=ray[j];
            long long dx=(a>0?2LL:-2LL)*q*(base[j]-1+(j==step));
            require(abs(dx)<=1000000,"big chart offset");
            for(int i=0;i<3;i++)if(m>>i&1) {
                p[i].x+=int(dx);p[i].y+=abs(a)==1?int(dx):-int(dx);
            }
        }
        return p;
    }
};
struct Key {
    int leaf,E;
    Vec base{},live{},gain{};
    void read(Reader& r){
        leaf=r.number();
        base=r.ints<3>(1,1000000);
        live=r.ints<3>(0,1);
        E=r.number();
        gain=r.ints<3>();
        for(int j=0;j<3;j++)require(live[j]||!gain[j],"inactive gain");
    }
    auto signature() const {return make_pair(leaf,base);}
    void same(const Key& t) const {
        require(signature()==t.signature()&&live==t.live&&E==t.E&&gain==t.gain,"P/Q/A disagreement");
    }
};
using Growth=vector<pair<int,Vec>>;
Growth growth(Reader& r) {
    Growth out;
    int n=r.number(0,200000);
    for(int i=0;i<n;i++){
        int h=r.number(26);auto c=r.ints<3>();
        require(c!=Vec{},"unmarked growth");
        out.emplace_back(h,c);
    }
    return out;
}
struct Chart : Key {
    bool qrow=false,arow=false;
    Vec grad{},top{};
    Values val{};
    Growth marks;
    Runs fixed;
    void enter() const {sourceId=leaf;copies=base;}
    void loadQ(Reader r,const Source& L) {
        enter();require(r.word()=="Q","missing Q");
        Key key;key.read(r);same(key);
        grad=r.ints<3>();marks=growth(r);
        top=r.ints<3>();val=r.ints<19>();
        require(is_sorted(val.begin(),val.end())&&val.back()<=E,"window ordering");
        for(int j=0;j<3;j++) {
            const auto& wheel=L.wheel[j];
            require(grad[j]==(live[j]?wheel.total:0),"G length or missing G");
            long long slope=grad[j];
            for(auto& u:marks)slope+=u.second[j];
            require(slope==gain[j],"growth decomposition");
            if(grad[j])for(int i=0;i<16;i++)
                require(r.number()==wheel.profile.defects[i],"cyclic price 5..20");
        }
        r.end();qrow=true;
    }
    void loadA(Reader& r,const Source& L,const Key& t) {
        enter();same(t);
        require(qrow&&!arow&&r.ints<3>()==grad,"A key or gradient");
        fixed=r.lengths();
        require(growth(r)==marks,"A versus Q growth");
        for(int j=0;j<3;j++) {
            auto h=r.lengths();
            require(live[j]?h==L.wheel[j].profile.runs:h.empty(),"A ring run summary");
        }
        r.end();arow=true;
    }
    // Remove exactly one copy of each claimed variable run. Multiplicities
    // matter, e.g. two marked runs and one fixed run of the same length.
    Runs residual(const Readout& seen,const Source& L,int j) const {
        Runs costs;
        if(j>=0)costs=L.wheel[j].profile.runs;
        for(auto& [h,c]:marks)costs.push_back(h+(j<0?0:c[j]));
        sort(costs.begin(),costs.end());
        Runs rest;
        auto pos=costs.begin();
        for(int h:seen.runs){
            if(pos!=costs.end() && *pos==h)++pos;
            else rest.push_back(h);
        }
        require(pos==costs.end(),"predicted run not present");
        Vec summary{};
        for(size_t k=0;k<3&&k<rest.size();k++)summary[k]=rest[rest.size()-1-k];
        require(top==summary,"Q fixed top three");
        if(arow)require(rest==fixed,"A fixed run multiset");
        return rest;
    }
    void run(const Source& L,Stats& st) const {
        enter();
        require(arow||grad==Vec{},"missing unbounded A");
        // A P-only case is an extra from the pure list.
        if(!qrow)for(int j=0;j<L.dim;j++)require(!L.wheel[j].total,"nonstandard extra");
        Runs rest;
        for(int j=-1;j<L.dim;j++){
            if(j>=0&&!live[j])continue;
            axisNo=j;
            int entry=E+(j<0?0:gain[j]);
            physical(L.place(base,j),entry,st);
            if(j<0) {++st.p;st.q+=qrow;st.a+=arow;}
            else {++st.axes;st.qAxes+=qrow;st.aAxes+=arow;st.zero+=gain[j]==0;}
            if(!qrow)continue;
            Readout seen=dictionary.count(pathword,entry);
            Values expected=val;
            if(j>=0) {
                for(int i=0;i<19;i++)expected[i]+=L.wheel[j].profile.defects[i];
                for(auto& [h,c]:marks){
                    expected[17]+=min(max(0,25-h),c[j]);
                    expected[18]+=min(max(0,119-h),c[j]);
                }
            }
            for(int i=0;i<19;i++)if(expected[i]!=seen.defects[i]){
                int r=i==18?140:i==17?46:i+5;
                throw runtime_error("N"+to_string(r)+" expected "+to_string(expected[i])+
                                    " observed "+to_string(seen.defects[i]));
            }
            Runs checked=residual(seen,L,j);
            if(j<0)rest=std::move(checked);
            else require(rest==checked,"unchanged long runs differ");
        }
    }
};
void group(Reader& in,int part,Stats& st) {
    sourceId=chartId=axisNo=-1;copies={};
    Reader head=in.line();
    require(head.number(0,2)==part,"part order");
    int leaves=head.number(0,100000),lines=head.number(0,1000000);
    int count=head.number(0,200000),nq=head.number(0,200000),na=head.number(0,200000);
    head.end();
    require(leaves<=count&&count<=lines&&na<=nq&&nq==(part==2?0:count),"part dimensions");
    st.leaves+=leaves;
    vector<Source> src(leaves);
    for(int j=0;j<leaves;j++){sourceId=j;src[j].load(in.line());}
    vector<Chart> charts(count);
    vector<Wheel> words;
    int next=0,prev=-1;
    for(int j=0;j<lines;j++) {
        auto r=in.line();auto tag=r.word();
        if(tag=="P"){
            require(next<count,"too many P");
            chartId=next;
            auto& z=charts[next++];
            z.read(r);z.enter();
            require(z.leaf<leaves&&(z.leaf==prev||z.leaf==prev+1),"P index");
            auto& u=src[z.leaf];
            if(z.leaf!=prev)u.begin=next-1;
            u.end=next;prev=z.leaf;
        }else if(tag=="W"){
            require(r.number()==int(words.size()),"dictionary sequence");
            words.push_back(inspect(r.word()));++st.words;
        }else {
            require(tag=="G","unknown row");
            int i=r.number(0,leaves-1);
            require(i==prev+1,"G leaf");
            int d=r.number(0,src[i].dim-1),u=r.number(0,int(words.size())-1);
            src[i].wheel[d].add(words[u]);++st.rings;
        }
        r.end();
    }
    require(next==count&&prev+1==leaves,"missing leaf");
    for(auto& L:src) {
        for(auto& w:L.wheel)sort(w.profile.runs.begin(),w.profile.runs.end());
        // Cartesian coverage of the finite chart split using the caps
        // recorded in its last row. The caps themselves come from the proof.
        require(L.begin>=0&&L.end>L.begin,"empty chart box");
        auto cap=charts[L.end-1].base;
        require(1LL*cap[0]*cap[1]*cap[2]==L.end-L.begin,"missing subchart");
        for(int i=L.begin;i<L.end;i++) {
            chartId=i;
            auto& z=charts[i];z.enter();
            int rem=i-L.begin;
            for(int j=2;j>=0;j--){
                require(z.base[j]==1+rem%cap[j],"duplicate or missing base");
                require(j<L.dim||cap[j]==1,"phantom coordinate");
                require(z.live[j]==(j<L.dim&&cap[j]==z.base[j]),"activity flags");
                rem/=cap[j];
            }
        }
    }
    for(int i=0;i<nq;i++){
        chartId=i;
        charts[i].loadQ(in.line(),src[charts[i].leaf]);
    }
    int cursor=0;
    for(int i=0;i<na;i++){
        Reader r=in.line();require(r.word()=="A","missing A");
        Key v;v.read(r);
        while(cursor<count&&charts[cursor].signature()<v.signature())++cursor;
        require(cursor<count,"stray A row");chartId=cursor;
        Chart& z=charts[cursor++];z.loadA(r,src[z.leaf],v);
    }
    for(int i=0;i<count;i++){
        chartId=i;
        charts[i].run(src[charts[i].leaf],st);
    }
}
void packet(const string& raw){
    Reader in{raw};Stats st;
    string label(in.line().text);
    for(int j=0;j<3;j++){
        where=label+" part="+to_string(j);
        group(in,j,st);
    }
    in.end();
    cout<<"done "<<label<<' '<<st.leaves<<' '<<st.p<<' '<<st.q<<' '<<st.a<<' '
        <<st.axes<<' '<<st.qAxes<<' '<<st.aAxes<<' '<<st.zero<<' '
        <<st.words<<' '<<st.rings<<' '<<st.steps<<' '<<st.peakE<<' '
        <<st.peakK<<' '<<st.peakR<<' '<<st.fallback<<'\n'<<flush;
}
}
int main(){
#ifdef _WIN32
    _setmode(_fileno(stdin),_O_BINARY);
    _setmode(_fileno(stdout),_O_BINARY);
#endif
    ios::sync_with_stdio(false);cin.tie(nullptr);
    try {
        setup();
        for(;;) {
            int bytes=-1;
            require(bool(cin>>bytes)&&cin.get()=='\n',"transport header");
            if(!bytes)break;
            require(0<bytes&&bytes<=100000000,"packet length");
            string raw(size_t(bytes),'\0');
            require(bool(cin.read(raw.data(),bytes)),"short input");
            packet(raw);
        }
        return 0;
    }catch(const exception& x){
        cerr<<"chartcheck "<<where<<" leaf="<<sourceId<<" chart="<<chartId
            <<" base="<<copies[0]<<','<<copies[1]<<','<<copies[2]
            <<" step="<<axisNo<<" : "<<x.what()<<'\n';
        return 1;
    }
}