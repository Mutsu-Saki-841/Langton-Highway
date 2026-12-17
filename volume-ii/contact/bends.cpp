// A cell decomposition of nonintersecting flights, sorted by total length.
// Coordinates are evaluated at the rank/(n+1) interior point of a simplex.
// Integer weights omit 2^(-n). Build with a C++17 compiler. No input files.
#include <cstdio>
#include <cstdlib>
#include <algorithm>
#include <cstdint>
#include <map>
#include <limits>
#include <array>
namespace {
using namespace std;
using U=uint64_t;
constexpr int maxN=12;
int n,L;
void need(bool test){if(!test){fputs("invalid simplex or count overflow\n",stderr);exit(1);}}
int coord[maxN+4],signs[maxN+4],rnk[maxN+4];
using Profile=array<unsigned char,maxN+1>;
struct Total{U count=0,weight=0;};
map<Profile,Total> out[2];
U boxes,culled,hit;
inline bool inside(int x,int a,int b){return (x<a && x>b)||(x>a && x<b);}
// c[0]=c[1]=0. Segment j varies from c[j-1] to c[j+1] at level c[j].
// Optional build: allow a single transverse crossing on each receiving
// leg. The first one is charged outside this program. See JUNCTION.md.
#ifdef TRANSVERSE
constexpr int limit=1;
#else
constexpr int limit=0;
#endif
inline int crossing(int j,int end){
    int c=0;
    for(int i=j-3;i>=1;i-=2)
        if(inside(coord[i],coord[j-1],end) && inside(coord[j],coord[i-1],coord[i+1]) && ++c>limit)return c;
    return c;
}
inline int turn(int j){
    return (j&1?signs[j]!=signs[j-1]:signs[j]==signs[j-1]) ? 7:5;
}
void record(int mask,U weight){
    int x0=1,delta[maxN+1]={};
    for(int i=1;i<=n;i++){
        int a=signs[i]-(i<n?signs[i+2]:0);
        if(coord[i+1]<0)a=-a;
        if(i==n)--a;
        if(i&1)x0+=a;
        delta[rnk[i]]=i&1?-a:a;
    }
    Profile f{};
    for(int k=0;k<=n;k++){
        x0+=delta[k];
        need(x0>=1 && (x0&1) && x0<=1+2*n);
        ++f[x0/2];
    }
    auto &v=out[mask==15][f];
    need(v.weight<=numeric_limits<U>::max()-weight);
    ++v.count;v.weight+=weight;
}
void walk(int j,unsigned used,int mask,U weight,int previous=0){
    if(j>n){
        for(int s:{1,-1}){
            if(j==1 && s<0)continue;
            int end=s*(L-abs(coord[j]));
            need(s*(end-coord[j-1])>0);
            ++boxes;
            int c=crossing(j,end);
            if(c>limit){++hit;continue;}
            signs[j]=s;
            int newmask=mask|1<<((j-1)%2+(s<0?2:0));
            if(previous+c)need(newmask==15);
#ifdef TRANSVERSE
            newmask=previous+c?15:0;
#endif
            record(newmask,weight*(j>1?turn(j)-(previous&&c?3:0):1));
        }
        return;
    }
    for(int k=1;k<L-abs(coord[j]);k++){
        int r=j&1?k:L-k;
        if(used&(1u<<r))continue;
        for(int s:{1,-1}){
            if(j==1 && s<0)continue;
            int end=s*k;
            int c=crossing(j,end);
            if(c>limit){++culled;continue;}
            coord[j+1]=end;
            rnk[j]=r;
            int t=signs[j]=end>coord[j-1]?1:-1;
            walk(j+1,used|(1u<<r),mask|(1<<((j-1)%2+(t<0?2:0))),weight*(j>1?turn(j)-(previous&&c?3:0):1),previous+c);
        }
    }
}
}
int main(int argc,char**argv){
    int stop=argc==2?atoi(argv[1]):8;need(stop>=0 && stop<=maxN);
    for(n=0;n<=stop;n++){
        L=n+1;boxes=culled=hit=0;
        out[0].clear();out[1].clear();
        walk(1,0,0,1);
        U good=0;
        for(int g:{0,1})for(const auto &item:out[g]){
            auto &f=item.first;auto &a=item.second;
            printf("B %d %d %llu %llu",n,g,(unsigned long long)a.count,(unsigned long long)a.weight);
            for(int i=0;i<=n;i++)printf(" %d",int(f[i]));
            puts("");good+=a.count;
        }
        need(good+hit==boxes);
        printf("end %d %llu %llu %llu\n",n,(unsigned long long)good,(unsigned long long)hit,(unsigned long long)culled);
        fflush(stdout);
    }
}
