// Complete the deferred regions. Allow increments of more than one period,
// split the free positive integer coordinates into disjoint residue classes
// and, if necessary, peel an entire lower-dimensional slice.
#define SURFACE_AS_LIBRARY
#ifndef SURFACE_LIMIT
#define SURFACE_LIMIT 2600000
#endif
#ifndef GRID
#define GRID 8193
#endif
#include "surface.cpp"
#include <numeric>
#include <tuple>
namespace {
struct Option{int b,q,a;};
using Vec=std::vector<Option>;
using Stride=std::array<int,3>;
int key,nodes=0;
constexpr int TRY=320;
// A checked failure produces a new subproblem. Never silently consume it.
void unresolved(Data s,Stride steps,int why){
    std::printf("X %d %d %d",key,s.d,why);
    for(int z:s.z)std::printf(" %d %d",X(z),Y(z));
    for(int i=0;i<s.d;i++)std::printf(" %d %d %d",s.g[i].a,s.g[i].m,steps[i]);
    std::printf("\n");std::fflush(stdout);
}
bool fits(int a,int b,int q,int x=0,int u=0){
    int c=b+4*q;
    const Tape& f=tape[a-1];
    if(c>f.zmin&&b<=f.zmax)return false;
    int lo=f.first(b),hi=f.first(c),diff=q*inc(a);
    const Tape& other=tape[2-a];
    int p=x?other.first(x):0,r=x?other.first(x+4*u):0;
    if(x){
        for(int line:{p,r})for(int v=line;v;v=other.prev[v])
            for(int k:{v-1,v})if(unsigned(proj(t[k],a)-b)<unsigned(4*q))return false;
    }
    while(lo&&hi){
        if(t[lo-1]+diff!=t[hi-1]||t[lo]+diff!=t[hi])return false;
        if(x){
            for(int k:{lo-1,lo,hi-1,hi})if(unsigned(proj(t[k],3-a)-x)<unsigned(4*u))return false;
            int end=std::max(lo,hi);
            while(p>end)p=other.prev[p];
            while(r>end)r=other.prev[r];
            if(std::max(p,r)>=std::min(lo,hi))return false;
        }
        lo=f.prev[lo];hi=f.prev[hi];
    }
    return !lo&&!hi;
}
Vec options(int j,int step){
    Range g=G[j];Vec v;
    int a=0;
    auto keep=[&](int q){
        int c=q/std::gcd(q,step);
        if(a&&c>a)return;
        for(int b=g.low;b+4*q<=g.high+4;b++)if(fits(g.a,b,q)){
            if(!a||c<a){a=c;v.clear();}
            v.push_back({b,q,c});
        }
    };
    for(int q=1;q<=TRY&&q*4<=g.high+4-g.low;q++){
        keep(q);
        if(a==1)break;
    }
    return v;
}
int choose(Data s,Stride rep,Option* out){
    tape[0].reset();tape[1].reset();
    int cntA=0;
    for(int j=0;j<s.d;j++){
        auto g=s.g[j];int l=1,r=L0;
        for(int i=0;i<3;i++){
            int v=proj(s.z[i],g.a);
            if(g.m>>i&1)r=std::min(r,v);
            else l=std::max(l,v+1);
        }
        need(r<L0&&l<=r,"order");
        if(r<l+4)return j;
        if(g.a<0){int f=1-r;r=1-l;l=f;}
        int a=std::abs(g.a);G[j]={a,0,l,r-4};
        tape[a-1].include(l,r);cntA+=a==1;
    }
    fill(1);fill(2);
    Vec opt[3];
    for(int j=0;j<s.d;j++){
        opt[j]=options(j,rep[j]);
        if(opt[j].empty())return j;
        out[j]=opt[j][0];
    }
    if(cntA==0||cntA==s.d)return -1;
    for(int i=0;i<s.d;i++){
        if(s.d==3&&(G[i].a==1?cntA:s.d-cntA)!=1)continue;
        for(auto x:opt[i]){
            out[i]=x;bool ok=true;
            for(int j=0;j<s.d&&ok;j++)if(i!=j){
                ok=false;
                for(auto u:opt[j])if(fits(G[j].a,u.b,u.q,x.b,x.q)){ok=true;out[j]=u;break;}
            }
            if(ok)return -1;
        }
    }
    int k=0;
    for(int j=1;j<s.d;j++)if(s.g[j].c<s.g[k].c)k=j;
    return k;
}
// Return value -1 means that no further auxiliary axis is needed.
int firstAxis(Data s,Option* x){
    if(s.d==1)return -1;
    bool both=false;
    for(int i=1;i<s.d;i++)for(int j=0;j<i;j++){
        if(G[i].a==G[j].a){
            need(x[i].b+4*x[i].q<x[j].b||x[j].b+4*x[j].q<x[i].b,"strip collision");
        }else both=true;
    }
    if(!both)return -1;
    for(int i=0;i<s.d;i++){
        bool ok=true;
        for(int j=0;j<s.d&&ok;j++)if(i!=j)
            ok=G[j].a!=G[i].a&&fits(G[j].a,x[j].b,x[j].q,x[i].b,x[i].q);
        if(ok)return i;
    }
    need(false,"axis plan");return -2;
}

void branch(Data s,Stride rep,int level){
    Option cut[3]{};
    // A guard is always reported as an unproved whole orthant.
    if(++nodes>100000||level>512){unresolved(s,rep,1);return;}
    for(int j=0;j<s.d;j++)if(rep[j]>512||s.g[j].c>1100){unresolved(s,rep,2);return;}
    if(!simulate(s)){unresolved(s,rep,3);return;}
    if(!s.d){
        std::printf("P %d %d\n",key,e);return;
    }
    int bad=choose(s,rep,cut);
    if(bad>=0){
        std::printf("L %d %d %d\n",key,bad,e);
        Stride q=rep;q[bad]=rep[s.d-1];
        branch(s.frozen(bad),q,level+1);
        s.grow(bad,rep[bad]);
        branch(s,rep,level+1);
        return;
    }
    int order=firstAxis(s,cut);
    Stride next=rep;
    int total=1,v=0;
    std::printf("B %d %d %d %d",key,e,s.d,order);
    for(int j=0;j<s.d;j++){
        int r=volume(G[j].a,cut[j].b,cut[j].q*4);
        v+=r;
        std::printf(" %d %d %d",cut[j].b,cut[j].q,r);
        next[j]*=cut[j].a;
        total*=cut[j].a;
    }
    std::printf("\n");
    need(v<=e&&total>0,"finite volume");
    for(int i=1;i<total;i++){
        int k=i;Data z=s;
        for(int j=0;j<s.d;j++){
            int a=k%cut[j].a;k/=cut[j].a;
            z.grow(j,a*rep[j]);
        }
        branch(z,next,level+1);
    }
}
}
int main(){
    prepare();
    int count=0,d;
    while(std::scanf("%d%d",&key,&d)==2){
        group=key;nodes=0;
        need(key==count++&&0<=d&&d<=3,"key");
        Data s{};s.d=d;Stride x{};
        for(int& z:s.z){
            int a,b;need(std::scanf("%d%d",&a,&b)==2,"coordinates");
            z=point(a,b);
        }
        for(int i=0;i<d;i++){
            auto& g=s.g[i];
            need(std::scanf("%d%d%d",&g.a,&g.m,&x[i])==3&&std::abs(g.a)<=2&&g.a&&g.m>0&&g.m<8&&x[i]>0,"arguments");
        }
        branch(s,x,0);
        if((key&15)==0)std::fflush(stdout);
    }
    need(std::feof(stdin),"broken input");
    std::printf("total %d %llu %llu\n",count,cnt.sim,cnt.steps);
}

