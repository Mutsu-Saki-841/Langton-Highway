// Pump two independent gaps using ordered two-boundary traces.
// stdin: shift0 shift1 step0 step1 search_limit followed by a full exception row
// stdout: same shifts, E, terminal direction, then (A,B,C,events at A,events at B)
// for each gap. A match proves extensions by (C-B)/4 in that parameter.
#define TRIPLE_GEOMETRY_ONLY
#include "../main.cpp"
#include <tuple>
#include <numeric>
#include <iostream>
namespace {
struct Hit {int t,other,h;};
using Row=std::vector<Hit>;
struct Match{int a,b,c,m,n;};
bool same(const Row& outer,const Row& u,const Row& v){
    if(u.size()!=v.size())return false;
    for(size_t k=0;k<u.size();k++)
        if(u[k].other!=v[k].other||u[k].h!=v[k].h)return false;
    // For the kth right-side event, check how many left events preceded it.
    int i=0,j=0;
    for(size_t k=0;k<u.size();k++){
        while(i<int(outer.size())&&outer[i].t<u[k].t)++i;
        while(j<int(outer.size())&&outer[j].t<v[k].t)++j;
        if(i!=j)return false;
    }
    return true;
}
int tailGuard(const Template& s,const Trace& z){
    int high=p[z.end].on(z.axis)+48;
    for(int j=0;j<2;j++)if(z.axis==s.a[j].axis)
        for(int i=0;i<3;i++)high=std::max(high,s.z[i].on(z.axis)+40);
    return high;
}
Match findMatch(const Template& s,const Trace& z,int index,int step,int lim){
    auto a=s.a[index];
    int l=0,rgt=2*r;
    for(int j=0;j<3;j++){
        int d=s.z[j].on(a.axis);
        if((a.mask>>j)&1)rgt=std::min(rgt,d);
        else l=std::max(l,d);
    }
    // A>=l+1 and C<=rgt. Neither box contains an initial seed.
    ++l;
    need(l>0&&rgt<2*r&&l+8<rgt,"no room");
    std::vector<Row> cross(rgt-l+1);
    for(int t=0;t<z.end;t++){
        int u=p[t].on(a.axis),v=p[t+1].on(a.axis),k=std::max(u,v);
        if(k>=l&&k<=rgt)
            cross[k-l].push_back({t,std::abs(a.axis)==1?p[t].f:p[t].d,hw[t]});
    }
    int first=rgt+1,last=l-1;
    for(int t=z.end-104;t<z.end;t++){
        int u=p[t].on(a.axis);
        first=std::min(first,u);
        last=std::max(last,u);
    }
    if(a.axis==z.axis)last=2*r;
    if(a.axis==-z.axis)first=-2*r;
    std::vector<int> options;
    for(int q=1;q<=lim&&l+4*q<rgt;q++)options.push_back(q);
    std::stable_sort(options.begin(),options.end(),[step](int a,int b){
        return a/std::gcd(a,step)<b/std::gcd(b,step);
    });
    // If the last cycle is on one side, all future cycles stay there.
    // Prefer an outside test at the low end. Only parallel gaps use this proof.
    for(int q:options){
        for(int b=l+1;b+4*q<=rgt;b++){
            int c=b+4*q;
            if(c>first&&b<=last+1)continue;
            int a=c<=first?l:std::max(l,last+1);
            if(a>=b)continue;
            auto &x=cross[a-l],&y=cross[b-l],&w=cross[c-l];
            if(!x.empty()&&!y.empty()&&same(x,y,w))return {a,b,c,(int)x.size(),(int)y.size()};
        }
    }
    return {};
}
}
int main(){
    for(int j=40;j<104;j++)filterW=2*filterW+W[j]-'0';
    int p0,p1,s0,s1,limitQ;
    while(std::cin>>p0>>p1>>s0>>s1>>limitQ){
        char tag;int x,y,X,Y,w,b,c,code,e,axis;
        Template s{};s.mass=3;
        std::cin>>tag>>group>>id>>c>>code>>e>>axis>>x>>y>>X>>Y>>w>>b;
        for(int i=0;i<2;i++)std::cin>>s.a[i].axis>>s.a[i].mask>>s.a[i].L;
        need(std::cin.good()&&tag=='C'&&p0>=0&&p1>=0&&s0>0&&s1>0,"input");
        s.z[0]={x+y,x-y};s.z[1]={X+Y,X-Y};s.z[2]={w+b,w-b};
        for(int i=0;i<2;i++)for(int j=0;j<3;j++){
            need(s.a[i].side(s.z[j])==((s.a[i].mask>>j&1)?1:-1),"old masks");
        }
        for(int i=0;i<2;i++)for(int j=0;j<3;j++){
            if(s.a[i].mask>>j&1)s.z[j]=s.z[j].shift(s.a[i].axis,i?p1:p0);
        }
        need(std::abs(s.a[0].axis)==std::abs(s.a[1].axis),"not parallel");
        Trace z{};simulate(s,z);
        extend(z,tailGuard(s,z));
        Match a=findMatch(s,z,0,s0,limitQ),d=findMatch(s,z,1,s1,limitQ);
        need(!a.a||!d.a||s.a[0].axis!=s.a[1].axis||a.c<d.a||d.c<a.a,"overlap");
        std::printf("%d %d %d %d %d %d %d %d",group,id,p0,p1,s0,s1,z.E,z.axis);
        for(auto r:{a,d})std::printf(" %d %d %d %d %d",r.a,r.b,r.c,r.m,r.n);
        std::printf("\n");std::fflush(stdout);
    }
}
