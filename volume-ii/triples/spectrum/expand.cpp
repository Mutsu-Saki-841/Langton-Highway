// Recover exact affine profiles for the remaining large defect targets.
// Input: geometric certificates in witness.cpp format, one per line.
// This verifier reconstructs each orbit, both border lists and the tail.
// The optional DETAIL build exports *all* affine branches for small tests.
#define WITNESS_LIB
#define WITNESS_DATA
#include "../all/witness.cpp"
#include <numeric>
#include <map>
#include <tuple>
namespace {
using V=array<int,3>;
using span=vector<int>;
constexpr int minrun=25,maxrun=1390;  // r in [46,1411]
constexpr int lim21=(1<<21)-1;
bool legal[1<<21];
#ifdef SHORT_CHARTS
#include "../peaks/shortscan.h"
#endif
void setup(){
#ifdef SHORT_CHARTS
    suffixes();
#endif
    insist(target.size()==104,"target");
    for(int j=0;j<104;j++){
        int a=0;
        for(int i=0;i<21;i++)a=(a*2)|(target[(i+j)%104]-'0');
        insist(!legal[a],"phase uniqueness");legal[a]=true;
    }
}
// Read a string as a word of good/bad length-21 factors.  Internal
// occurrences in long unchanged fragments can be shared by all branches.
struct Local{
#ifdef SHORT_CHARTS
    Scores scores;
    int defects21=0;
#endif
    int initial=-1,trailing=-1,last=0;
    span finite;
    void prepare(int l,int r){
        if(r-l<=64)return;
        int buf=0,w=0;
        for(int i=l;i<r;i++){
            buf=(buf*2+(word[i]-'0'))&lim21;
            if(i<l+20)continue;
#ifdef SHORT_CHARTS
            scores.add(buf,21);defects21+=!legal[buf];
#endif
            if(legal[buf])w++;
            else{
                if(initial<0)initial=w;else if(w>minrun)finite.push_back(w);
                w=0;
            }
        }
        last=buf;trailing=w;
    }
};
struct Part{
    int l=0,r=0,j=-1,entry=0,shift=0,link=-1,root=-1;
    Local chunk;
};
struct Ring{
    int j,lo=0,hi=0,net=0,repeat=0;
    string unit;
    span finite;
    bool pure=false;
    int base()const{return hi-lo+repeat+1;}
    int put(int n)const{return (net==1?-lo:n-1-hi)+net*repeat;}
    void analyze(){
        int n=int(unit.size());
        insist(n>0&&abs(net)==1,"winding");repeat=(20+n-1)/n+1;
        int fp=0;
        span bad;
        for(int i=0;i<n+20;i++){
            fp=(fp*2+unit[i%n]-'0')&lim21;
            if(i>=20&&!legal[fp])bad.push_back(i-20);
        }
        pure=bad.empty();
        if(pure){insist(n%104==0,"cyclic word");return;}
        bad.push_back(bad[0]+n);
        for(int i=1;i<int(bad.size());i++){
            int m=bad[i]-bad[i-1]-1;
            if(m>minrun)finite.push_back(m);
        }
    }
};
struct Stripe{int h;V extra;};
struct Scan{
#ifdef SHORT_CHARTS
    Scores scores;
    int defects21=0;
#endif
    int buf=0,n=0,run=0;
    V mark{};
    span finite;
    vector<Stripe> live;
    void finish(){
        if(mark!=V{}){
            insist(run>minrun,"misplaced pure marker");
            live.push_back({run,mark});mark={};
        }else if(run>minrun)finite.push_back(run);
        run=0;
    }
    void append(char c){
        buf=(buf*2+(c-'0'))&lim21;
#ifdef SHORT_CHARTS
        scores.add(buf,n+1);
        if(n>=20&&!legal[buf])defects21++;
#endif
        if(++n>=21){if(legal[buf])run++;else finish();}
    }
    void block(const Part& p){
        auto& u=p.chunk;
        if(u.trailing<0){
            for(int i=p.l;i<p.r;i++)append(word[i]);
            return;
        }
        for(int i=p.l;i<p.l+20;i++)append(word[i]);
        if(u.initial<0)run+=u.trailing;
        else{
            run+=u.initial;finish();
            finite.insert(finite.end(),u.finite.begin(),u.finite.end());run=u.trailing;
        }
#ifdef SHORT_CHARTS
        scores.merge(u.scores);defects21+=u.defects21;
#endif
        n+=p.r-p.l-20;buf=u.last;
    }
};
vector<Part> seq;
vector<Ring> rings;
V cap,amount,base,scaleN;
span incRuns[3];
int T=0;
using Event=pair<int,int>;
#ifdef RADII
// In this build also retain all non-standard cyclic words. Give a
// dictionary entry to the lexicographically least cyclic shift, with
// all repetitions intact.
std::map<string,int> catalog;
void exportRing(int j,const string& v){
    int n=int(v.size()),a=0,b=1,i=0;
    while(a<n&&b<n&&i<n){
        char x=v[(a+i)%n],y=v[(b+i)%n];
        if(x==y){i++;continue;}
        if(x>y){a+=i+1;if(a==b)a++;}
        else {b+=i+1;if(a==b)b++;}
        i=0;
    }
    int left=min(a,b);
    auto result=catalog.emplace(v.substr(left)+v.substr(0,left),int(catalog.size()));
    if(result.second)cout<<"W "<<result.first->second<<' '<<result.first->first<<'\n';
    cout<<"G "<<key<<' '<<j<<' '<<result.first->second<<'\n';
}
#endif
void graph(){
#ifdef SHORT_CHARTS
    for(auto& q:prices)q={};
#endif
    seq.clear();rings.clear();cap={1,1,1};amount={};scaleN={};
    for(auto& z:incRuns)z.clear();
    vector<Event> rim[3][2];
    auto cut=[&](int i,int j){
        if(!seq.empty()){
            auto& p=seq.back();p.r=i;
            if(number)p.chunk.prepare(p.l,p.r);
        }
        if(i<T){
            seq.emplace_back();auto& p=seq.back();p.l=i;p.j=j;
        }
    };
    cut(0,-1);
    if(number)for(int i=1;i<=T;i++){
        int j=-1;
        for(int k=0;k<number;k++)if(strips[k].has(path[i])){
            insist(j<0,"visited overlap");j=k;
        }
        int old=seq.back().j;
        if(j==old)continue;
        insist((j<0)!=(old<0),"two adjacent slabs");
        int m=max(j,old),side=strips[m].zone(path[old<0?i-1:i])/2;
        int slot=int(seq.size())-(j<0);
        rim[m][side].push_back({slot,j>=0});
        if(j<0)seq.back().shift=(side==0?-1:1);
        cut(i,j);
        if(j>=0)seq.back().entry=side;
    }
    if(seq.back().r!=T)cut(T,-1);
    vector<char> marked(seq.size());
    for(int j=0;j<number;j++){
        const auto& a=rim[j][0];const auto& b=rim[j][1];
        insist(a.size()==b.size(),"rim");
        for(int i=0;i<int(a.size());i++){
            insist(a[i].second+b[i].second==1,"rim direction");
            if(a[i].second)seq[b[i].first].link=a[i].first;
            else seq[a[i].first].link=b[i].first;
        }
    }
    for(int i=0;i<int(seq.size());i++){
        if(seq[i].j<0||marked[i])continue;
        auto& f=seq[i];
        f.root=int(rings.size());rings.emplace_back();auto& c=rings.back();
        int k=i;c.j=f.j;
        do{
            insist(0<=k&&k<int(seq.size())&&!marked[k]&&seq[k].j==f.j,"ring order");
            marked[k]=1;auto& p=seq[k];
            c.lo=min(c.lo,c.net);c.hi=max(c.hi,c.net);
            c.unit.append(word,p.l,p.r-p.l);
            c.net+=p.shift;k=p.link;
        }while(k!=i);
        c.analyze();int j=c.j;
        cap[j]=max(cap[j],c.base());amount[j]+=int(c.unit.size());
        if(!c.pure){
#ifdef RADII
            exportRing(j,c.unit);
#endif
#ifdef SHORT_CHARTS
            int n=int(c.unit.size()),b=0;
            insist(n>=20,"minimum tested ring length");
            for(int h=0;h<n+19;++h){
                b=(2*b+c.unit[h%n]-'0')&lim21;
                if(h>=19)prices[j].add(b,20);
            }
#endif
            scaleN[j]+=int(c.unit.size());
            incRuns[j].insert(incRuns[j].end(),c.finite.begin(),c.finite.end());
        }
    }
    for(int i=0;i<number;i++)insist(amount[i]==strips[i].volume,"all visits in graph");
}
uint64_t branches=0,generated=0,kept=0,unbounded=0,top=0;
int discard=0,bound0=0;
long long maxr=0,denom=1;
void send(const V& a){for(int z:a)cout<<' '<<z;}
void runs(const span& x){
    cout<<' '<<x.size();
    for(int j:x)cout<<' '<<j;
}
bool candidate(V axis){
    // LP maximum times 2. Rational comparisons are exact.
    long long den=1;
    for(int j=0;j<number;j++)den=lcm(den,(long long)scale[j]);
    long long best=0;
    for(int b=1;b<(1<<number);b++){
        bool dis=true;int u=0;long long w=0;
        for(int j=0;j<number;j++)if(b>>j&1){
            dis&=(u&mask[j])==0;u|=mask[j];
            w+=axis[j]*(den/scale[j]);
        }
        if(dis)best=max(best,2*w);
        if(number==3&&b==7&&!(mask[0]&mask[1]&mask[2]))best=max(best,w);
    }
    if((__int128)best*denom>(__int128)maxr*den){
        long long g=gcd(den,best);maxr=best/g;denom=den/g;
    }
    return best>=1720*den;
}
void evaluate(){
    Scan s;
    int m=0,l=0,z=0,needlen=T;
    V active{},de{},lin{};
    int exp=0;
    for(int j=0;j<number;j++){
        needlen+=amount[j]*(base[j]-1);
        if(base[j]==cap[j]){
            active[j]=1;de[j]=amount[j];lin[j]=scaleN[j];
        }
    }
    for(const auto& r:rings)if(active[r.j])++exp;
    int targetNodes=0;
    for(auto& p:seq)targetNodes+=(p.j==-1?1:base[p.j]);
#ifdef DETAIL
    vector<vector<char>> check;
    for(auto& t:seq)check.emplace_back(t.j<0?1:base[t.j]);
#endif
    int left=targetNodes;
    while(m<int(seq.size())){
        insist(m>=0&&left-->0,"loop");
        auto& p=seq[m];int j=p.j;
        insist(j<0?l==0:(0<=l&&l<base[j]),"layer index");
#ifdef DETAIL
        insist(!check[m][l],"duplicate vertex");check[m][l]=true;
#endif
        if(p.root>=0&&active[j]){
            const auto& r=rings[p.root];
            if(l==r.put(base[j])){
                ++z;
                if(r.pure)s.mark[j]+=int(r.unit.size());
            }
        }
        s.block(p);
        if(j<0){
            if(++m<int(seq.size())){
                auto& b=seq[m];
                insist(b.j>=0,"entry");
                l=b.entry?base[b.j]-1:0;
            }
        }else{
            l+=p.shift;
            if(l<0||l>=base[j]){l=0;++m;}else m=p.link;
        }
    }
    insist(left==0&&s.n==needlen&&z==exp,"graph cover");
    for(int i=0;i<20;i++)s.append(word[T+i]);
    int entry=needlen-s.run;
    for(int j=0;j<number;j++){de[j]-=s.mark[j];insist(de[j]>=lin[j],"growing part");}
    branches++;generated+=needlen;
    bool fast=candidate(de),delta=lin!=V{};
    top+=fast;unbounded+=delta;
    int upper=entry;
    for(int t:s.finite)upper-=max(0,t-maxrun);
    for(auto& t:s.live)upper-=max(0,t.h-maxrun);
    // For an active pure ring, each additional round contributes at
    // most (1390-h)_+ over the entire marked run. Its longer part is
    // subtracted against E, exactly cancelling the increase in E.
    if(!delta)for(auto& t:s.live)upper+=max(0,maxrun-t.h);
    bound0=max(bound0,entry);
#ifdef SHORT_CHARTS
    // In this build every chart is reported, including the low ones.
    ++kept;
    cout<<"Q "<<key;
    send(base);send(active);
    cout<<' '<<entry;send(de);send(lin);
    cout<<' '<<s.live.size();
    for(const auto& u:s.live){cout<<' '<<u.h;send(u.extra);}
    s.finite.insert(s.finite.end(),3,0);
    partial_sort(s.finite.begin(),s.finite.begin()+3,s.finite.end(),greater<int>());
    for(int i=0;i<3;i++)cout<<' '<<s.finite[i];
    s.scores.print();
    cout<<' '<<s.defects21;
    for(int x:{25,119}){
        int q=entry;
        for(int h:s.finite)q-=max(0,h-x);
        for(const auto& u:s.live)q-=max(0,u.h-x);
        cout<<' '<<q;
    }
    for(int i=0;i<3;i++)if(lin[i])prices[i].print();
    cout<<'\n';
    return;
#endif
#ifdef RADII
    cout<<"P "<<key;
    send(base);send(active);
    cout<<' '<<entry;send(de);cout<<'\n';
    #ifndef BOTH
    kept++;return;
    #endif
#endif
#ifndef DETAIL
    if(!delta&&!fast&&upper<381637){discard=max(discard,upper);return;}
#endif
    ++kept;
    cout<<"A "<<key;
    send(base);send(active);
    cout<<' '<<entry;
    send(de);send(lin);
    runs(s.finite);
    cout<<' '<<s.live.size();
    for(auto& u:s.live){
        cout<<' '<<u.h;send(u.extra);
    }
    for(int j=0;j<3;j++){
        if(active[j])runs(incRuns[j]);else cout<<" 0";
    }
    cout<<'\n';
}
void all(){
    graph();
    for(base[0]=1;base[0]<=cap[0];base[0]++)
        for(base[1]=1;base[1]<=cap[1];base[1]++)
            for(base[2]=1;base[2]<=cap[2];base[2]++)evaluate();
}
}
int main(){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    setup();
    while(cin>>T){
        certify(T);all();key++;
#ifdef HEARTBEAT
        if((key&63)==0)cout.flush();
#endif
    }
    insist(cin.eof(),"trailing data");
    cout<<"total "<<key<<' '<<examined<<' '<<branches<<' '<<generated<<' '<<kept<<' '<<unbounded<<' '<<top<<' '<<discard<<' '<<bound0<<' '<<maxr<<' '<<denom<<'\n';
}

