// Project the clipped affine charts onto the unresolved progressions.
// All loop bounds and intersections are exact. No sampling of targets.
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <map>
#include <numeric>
#include <queue>
#include <string>
#include <vector>
using namespace std;
namespace {
using I=long long;
using V=array<I,3>;
void need(bool a){if(!a){cerr<<"invalid intersection input\n";exit(3);}}
I get(){I n;need(bool(cin>>n));return n;}
V vec(){return {get(),get(),get()};}
struct Run{
    vector<I> h,s;
    void load(){
        I n=get();need(0<=n&&n<4000000);h.resize(n);
        for(auto& t:h)t=get();
        sort(h.begin(),h.end());s.resize(n+1);s[0]=0;
        for(int i=0;i<n;i++)s[i+1]=s[i]+h[i];
    }
    I fee(I d)const{
        if(h.empty()||d>=h.back())return 0;
        auto i=upper_bound(h.begin(),h.end(),d)-h.begin();
        return s.back()-s[i]-d*(I(h.size())-i);
    }
};
I inverse(I x,I y){
    I s=1,r=0,t=y;
    while(y){
        I k=x/y;
        x-=k*y;s-=k*r;swap(x,y);swap(s,r);
    }
    need(x==1);
    return (s%t+t)%t;
}
struct Hit{string file;I chart,n;V pos,step;};
struct Target{
    I a,p;
    map<pair<I,I>,Hit> archive;
    void add(const string& file,I seq,I b,I slope,V pos,int axis){
        I n=0,per=0;
        V step{};
        if(slope==0){
            if(b<a||(b-a)%p)return;
            n=(b-a)/p;
        }else{
            I g=gcd(p,slope);
            if((b-a)%g)return;
            per=slope/g;
            if(per>1)n=(((b-a)/g%per)*inverse(p/g,per)%per+per)%per;
            if(n*p+a<b)n+=((b-n*p-a-1)/(p*per)+1)*per;
            need(n*p+a>=b&&(n*p+a-b)%slope==0);
            pos[axis]+=(n*p+a-b)/slope;
            step[axis]=p/g;
        }
        auto key=make_pair(per,per?n%per:n);
        auto it=archive.find(key);
        if(it==archive.end()||it->second.n>n)archive[key]={file,seq,n,pos,step};
    }
};
vector<Target> targets;
map<int,vector<int>> byWidth;
struct Cap{I h;V w;};
string file;
I serial=0,all=0,cells=0,dim2=0,clipped=0,pairs=0;
struct Profile{
    I E;V linear,on;
    Run base,loop[3];vector<Cap> live;
    void load(){
        (void)get();(void)vec();on=vec();E=get();(void)vec();linear=vec();
        base.load();live.resize(get());
        for(auto& c:live)c={get(),vec()};
        for(auto& r:loop)r.load();
    }
    I top(I d)const{
        I v=E-base.fee(d);
        for(const auto& x:live)v+=d-x.h;
        return v;
    }
    void image(const vector<int>& rows,I b,V x,V s){
        cells++;
        int i=-1,dim=0;
        for(int j=0;j<3;j++)if(s[j]){
            need(s[j]>0);dim++;
            if(i<0||s[j]<s[i])i=j;
        }
        auto emit=[&](I start,V z){
            pairs+=rows.size();
            for(int j:rows)targets[j].add(file,serial,start,i<0?0:s[i],z,i);
        };
        if(dim<2){emit(b,x);return;}
        // For multiple unbounded generators, Dijkstra gives the least
        // sum at every reachable residue modulo the smallest generator.
        dim2++;
        I q=s[i];
        vector<I> cost(q,-1);vector<V> how(q);cost[0]=0;
        priority_queue<pair<I,I>,vector<pair<I,I>>,greater<pair<I,I>>> heap;
        heap.push({0,0});how[0]=x;
        while(!heap.empty()){
            auto [v,l]=heap.top();heap.pop();
            if(cost[l]!=v)continue;
            emit(b+v,how[l]);
            for(int j=0;j<3;j++)if(j!=i&&s[j]){
                I w=v+s[j],r=w%q;
                if(cost[r]<0||cost[r]>w){
                    cost[r]=w;how[r]=how[l];how[r][j]++;heap.push({w,r});
                }
            }
        }
    }
    void generate(){
        bool constant=linear==V{};
        for(auto& item:byWidth){
            int r=item.first;I d=r-21;
            const auto& rows=item.second;
            if(constant&&top(d)<targets[rows.front()].a)continue;
            I steady=E-base.fee(d);
            V limit{},slope{};
            for(int j=0;j<3;j++)slope[j]=linear[j]-loop[j].fee(d);
            for(auto& c:live){
                if(c.h>=d)steady-=c.h-d;
                else for(int j=0;j<3;j++)if(c.w[j])
                    limit[j]=max(limit[j],(d-c.h+c.w[j]-1)/c.w[j]);
            }
            if(limit!=V{})clipped++;
            V x{};
            for(x[0]=0;x[0]<=limit[0];x[0]++)
            for(x[1]=0;x[1]<=limit[1];x[1]++)
            for(x[2]=0;x[2]<=limit[2];x[2]++){
                V s=slope;I b=steady+inner_product(slope.begin(),slope.end(),x.begin(),I(0));
                for(auto& c:live)if(c.h<d)b+=min(d-c.h,inner_product(c.w.begin(),c.w.end(),x.begin(),I(0)));
                for(int j=0;j<3;j++)if(x[j]!=limit[j])s[j]=0;
                image(rows,b,x,s);
            }
        }
        serial++;all++;
    }
};
void output(){
    I rows=0,removed=0;
    for(int i=0;i<int(targets.size());i++){
        auto& t=targets[i];
        for(auto& [k,h]:t.archive){
            I step=k.first;
            bool redundant=false;
            // The union is unchanged if a coarser progression already
            // covers every member of this row, including its first term.
            if(step==0){
                for(const auto& [u,w]:t.archive)
                    if(u.first>0&&h.n>=w.n&&(h.n-w.n)%u.first==0){redundant=true;break;}
            }else{
                for(I j=1;j*j<=step&&!redundant;j++)if(!(step%j))for(I u:{j,step/j}){
                    if(u==step)continue;
                    auto q=t.archive.find({u,h.n%u});
                    if(q!=t.archive.end()&&q->second.n<=h.n){redundant=true;break;}
                }
            }
            if(redundant){removed++;continue;}
            cout<<i<<' '<<h.n<<' '<<step<<' '<<h.file<<' '<<h.chart;
            for(I a:h.pos)cout<<' '<<a;
            for(I a:h.step)cout<<' '<<a;
            cout<<'\n';rows++;
        }
    }
    cout<<"summary "<<all<<' '<<cells<<' '<<pairs<<' '<<dim2<<' '<<clipped<<' '<<rows<<' '<<removed<<'\n';
}
}
int main(int argc,char**argv){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    need(argc==2);ifstream f(argv[1]);int r;I a,p;
    while(f>>r>>a>>p){
        need(46<=r&&r<=1411&&a>=381637&&p>0);
        byWidth[r].push_back(int(targets.size()));targets.push_back({a,p,{}});
    }
    need(f.eof()&&targets.size()==297);
    for(auto& [width,rows]:byWidth)
        sort(rows.begin(),rows.end(),[](int i,int j){return targets[i].a<targets[j].a;});
    Profile z;string tag;
    while(cin>>tag){
        if(tag=="F"){cin>>file;serial=0;}
        else{need(tag=="A"&&!file.empty());z.load();z.generate();}
    }
    need(cin.eof());output();
}
