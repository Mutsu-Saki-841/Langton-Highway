// Leading four-parameter cones.  Degrees, masks, q and cuts are ordered
// by inheritance. A fourth site in an internal band splits its degree.
#define FOUR_CONTACTS
#define TRIPLE_GEOMETRY_ONLY
#include "../triples/main.cpp"
#include <tuple>
#include <string>
namespace {
struct Cut {
    int a,m,q,lo;
    int zone(Point p)const{
        int k=p.on(a);return (k>=lo)+(k>=lo+4*q);
    }
};
[[maybe_unused]] Cut middle(const Template& s,int a,int m,int q){
    int l=0,u=2*r;
    for(int j=0;j<s.mass;j++){
        int k=s.z[j].on(a);
        if(m>>j&1)u=std::min(u,k);else l=std::max(l,k);
    }
    need(l+4*q+4<u && u<2*r,"insufficient space");
    return {a,m,q,(l+u-4*q)/2};
}
using Set=std::array<Cut,4>;
bool factors[512];
#include "loops.h"
struct Tables {
    LoopData loops[4];
    int time[4]{},hits[4]{},touched=0;
    long long n9=0;
};
using Key=std::tuple<int,int,int>;
std::vector<Key> edge[4][2];
int assess(const Template& s,const Set& A,Trace& out,Tables& z){
    int high=p[out.end].on(out.axis)+44;
    for(int j=0;j<4;j++){
        auto c=A[j];
        need(c.lo>0&&c.q>0,"cut");
        for(int i=0;i<s.mass;i++)
            need(c.zone(s.z[i])==(c.m>>i&1?2:0),"wrong mask");
        if(c.a==out.axis)high=std::max(high,c.lo+4*c.q+40);
        for(int i=0;i<j;i++)
            if(A[i].a==c.a)need(A[i].lo+4*A[i].q<c.lo||c.lo+4*c.q<A[i].lo,"overlap");
        edge[j][0].clear();edge[j][1].clear();
    }
    extend(out,high);
    int mask=0,v=0;int side[4]={};
    // Track the order of visits relative to the other seams.  Encoding
    // the oriented entry step by its first transverse coordinate + heading.
    for(int t=0;t<out.end;++t){
        // The three parent contacts cut the trace into four phases.
        // Matching records must stay in the same phase under all lifts.
        if(s.mass==3 && (t==out.hit[0] || t==out.hit[1] || t==out.hit[2])){
            for(int k=0;k<4;k++)
                need(edge[k][0].size()==edge[k][1].size(),"prefix through an unmatched band");
        }
        v=(2*v+word[t]-'0')&511;
        if(t>=8&&!factors[v])z.n9++;
        int crossed=-1,occupied=-1;
        for(int j=0;j<4;j++){
            auto c=A[j];
            int now=c.zone(p[t+1]);
            if(side[j]==1){
                if(occupied>=0)return 10+j;
                occupied=j;z.time[j]++;
            }
            if(side[j]!=now){
                if(crossed>=0)return 20+j;
                crossed=j;
                int y=(std::abs(c.a)==1?p[t].f:p[t].d);
                int left=std::min(now,side[j]);
                z.loops[j].cross(t+1,left,int(edge[j][left].size()));
                edge[j][left].emplace_back(y,hw[t],mask-z.hits[j]);
                ++mask;++z.hits[j];
            }
            side[j]=now;
        }
        if(occupied>=0&&crossed>=0&&occupied!=crossed)return 30+occupied;
        if(t>=out.end-104&&(occupied>=0||crossed>=0))return 40;
    }
    for(int j=0;j<4;j++){
        auto c=A[j];
        if(side[j]==1||(c.a==out.axis&&side[j]!=2)||(c.a==-out.axis&&side[j]!=0))return 50+j;
        if(edge[j][0]!=edge[j][1])return 60+j;
        if(z.time[j])z.touched++;
        z.loops[j].finish(z.time[j],c.q);
    }
    return 0;
}
void table(int which,int code,const Template& s,const Set& A,const Trace& tr,const Tables& tab){
    std::printf("%c %d %d %d %d",s.mass==3?'P':'C',group,id,which,code);
    for(int j=0;j<s.mass;j++)std::printf(" %d %d",s.z[j].x(),s.z[j].y());
    for(int j=0;j<s.mass;j++)std::printf(" %d",tr.hit[j]);
    std::printf(" %d %d %d %lld",tr.E,tr.end,tr.axis,tab.n9);
    for(int j=0;j<4;j++)
        std::printf(" %d %d %d %d %d %d",A[j].a,A[j].m,A[j].q,A[j].lo,tab.time[j],tab.hits[j]);
    for(const auto& x:tab.loops)std::printf(" %d %d %d %llu",x.count,x.other,x.n9,x.h);
    std::printf("\n");
}
[[maybe_unused]] int failures=0,parents=0,kids=0;
struct Child{int time,which;Point pos;};
#ifndef QUAD_LIBRARY
void run(Template s,Set A,bool bases){
    ++parents;id=-1;Trace q{};Tables z{};
    simulate(s,q);
    int c=p[q.end].on(q.axis);
    A[3]={q.axis,0,1,c+512};
    int code=assess(s,A,q,z);
    table(-1,code,s,A,q,z);
    if(code){++failures;return;}
    need(z.touched==4,"unvisited seam");
    std::vector<Child> children;
    int exterior=0;
    for(int t=q.hit[2]+1;t<q.end;t++)if(fresh[t]){
        int k=0;
        while(k<4&&A[k].zone(p[t])!=1)++k;
        if(k<4){
            exterior+=int(k==3);
            children.push_back({t,k,p[t]});
        }
    }
    need(exterior==22,"exterior cardinality");
    if(bases)return;
    for(auto child:children){
        ++id;++kids;Template u=s;u.mass=4;u.z[3]=child.pos;
        Set B;int n=0;
        for(int i=0;i<4;i++){
            auto a=A[i];
            if(i==child.which){
                B[n++]=middle(u,a.a,a.m|8,a.q);
                if(i<3)B[n++]=middle(u,a.a,a.m,a.q);
            }else if(i<3){
                int j=a.zone(child.pos);need(j!=1,"ambiguous split");
                B[n++]=middle(u,a.a,a.m|(j>1?8:0),a.q);
            }
        }
        need(n==4,"degrees");
        Trace tr{};Tables w{};
        simulate(u,tr);
        for(int j=0;j<3;j++)need(tr.hit[j]==q.hit[j],"parent contacts");
        need(tr.hit[3]==child.time,"last contact");
        int err=assess(u,B,tr,w);
        table(child.which,err,u,B,tr,w);
        if(err)++failures;
    }
    std::fflush(stdout);
}
#endif
}
#ifndef QUAD_LIBRARY
int main(int argc,char**argv){
    if(argc<5||argc>6)return 2;
    int j0=std::atoi(argv[2]),end=std::atoi(argv[3]),step=std::atoi(argv[4]);
    auto in=std::fopen(argv[1],"rb");need(in,"input");
    for(int j=40;j<104;j++)filterW=2*filterW+W[j]-'0';
    for(int j=0;j<104;j++){
        int k=0;for(int i=0;i<9;i++)k=2*k+W[(j+i)%104]-'0';
        factors[k]=true;
    }
    for(group=0;group<end;group++){
        int g,j,b;
        Template s{};s.mass=3;
        Set A{};
        need(std::fscanf(in,"%d%d%d",&g,&j,&b)==3,"key");
        for(int i=0;i<3;i++){
            int x,y;need(std::fscanf(in,"%d%d",&x,&y)==2,"points");
            s.z[i]={x+y,x-y};
        }
        for(int i=0;i<3;i++){
            int a,m,q;need(std::fscanf(in,"%d%d%d",&a,&m,&q)==3,"seams");
            A[i]=middle(s,a,m,q);
        }
        if(group>=j0&&(group-j0)%step==0)run(s,A,argc>5);
    }
    std::printf("end %d %d %d %d %d %d %llu\n",j0,end,step,parents,kids,failures,steps);
    std::fclose(in);
}
#endif
