// A simple path with ONE extra outward and returning segment.
// Rank step i stores |u| for an x step, and L-|v| for a y step.
// In each open simplex the distance to the first obstructing leg or
// the boundary is affine. Evaluate its extension at each vertex.
// Unlike bends.cpp, directly compute every vertex position and length.
#include <array>
#include <algorithm>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <limits>
#include <map>
namespace {
using namespace std;
using U=uint64_t;
constexpr int Max=10;
struct Total{U count=0,weight=0;};
using Path=array<array<int,2>,Max+2>;
using Hist=array<unsigned char,Max+1>;
map<Hist,Total> lines,extras;
int n,L,order[Max+1],sig[Max+1],dir[Max+1],size0[Max+1];
Path p{},v[Max+1];
void need(bool b){if(!b){fputs("bad ordering or overflow\n",stderr);exit(1);}}
void add(map<Hist,Total>& tab,const Hist& h,U w){
    auto& z=tab[h];
    need(z.weight<=numeric_limits<U>::max()-w);
    z.weight+=w;z.count++;
}
bool between(int x,int a,int b){return min(a,b)<=x && x<=max(a,b);}
bool simple(int j){
    int h=j%2;
    for(int k=j-3;k>=0;k-=2){
        if(between(p[k][h],p[j][h],p[j+1][h])&&
           between(p[j][1-h],p[k][1-h],p[k+1][1-h]))return false;
    }
    return true;
}
// Add the spur at p[j] in signed direction s of axis h. The point
// p[j] stays fixed. The outward stub stops BEFORE the chosen barrier.
void branch(int j,int h,int s,U w){
    int c=p[j][1-h];
    int best=L-abs(c)-s*p[j][h],bar=-1;need(best>0);
    for(int k=1-h;k<=n;k+=2){
        int step=s*(p[k][h]-p[j][h]);
        if(step>0&&step<best&&between(c,p[k][1-h],p[k+1][1-h])){
            best=step;bar=k;
        }
    }
    Hist arr{};
    int sum=0;
    for(int t=0;t<=n;++t){
        auto& path=v[t];
        int r=bar<0?1-abs(path[j][1-h])-s*path[j][h]
                   :s*(path[bar][h]-path[j][h]);
        need(r>=0&&r<=2);
        sum+=r;arr[t]=(unsigned char)(3*size0[t]+r);
    }
    // The sample is the barycenter multiplied by L.
    need(sum==best);
    sort(arr.begin(),arr.begin()+L);
    add(extras,arr,w);
}
void leaf(){
    U w=1;
    int turn[Max+1]={};
    for(int j=1;j<=n;j++){
        bool right=j%2?dir[j]==dir[j-1]:dir[j]!=dir[j-1];
        w*=turn[j]=(right?7:5);
    }
    Hist base{};
    int test=0;
    for(int t=0;t<=n;t++){
        auto& path=v[t];
        path[0]={0,0};
        int len=0;
        for(int j=0;j<=n;j++){
            int h=j%2;
            int r=j==n ? 1-abs(path[j][1-h]) : (h?order[j]<=t:order[j]>t);
            path[j+1]=path[j];path[j+1][h]=sig[j]*r;
            int d=dir[j]*(path[j+1][h]-path[j][h]);need(d>=0);
            len+=d;
        }
        need(len>=1&&len%2==1&&len<=2*n+1);
        size0[t]=len/2;
        base[len/2]++;test+=len;
    }
    for(int j=0;j<=n;j++)test-=abs(p[j+1][j%2]-p[j][j%2]);
    need(test==0);add(lines,base,w);
    // If the path after the starting excursion is rotated to +u,
    // the initial +u stub becomes -v.
    branch(0,1,-1,w);
    for(int j=1;j<=n;j++){
        // Past C along the incoming direction. Or opposite to the outgoing ray.
        branch(j,(j-1)%2,dir[j-1],w/turn[j]*7);
        branch(j,j%2,-dir[j],w/turn[j]*(turn[j]==7?5:7));
    }
}
void walk(int j,int used){
    int h=j%2;
    int bound=L-abs(p[j][1-h]);
    for(int m=j==n?bound:1;m<=(j==n?bound:bound-1);m++){
        int r=j==n?0:(h?L-m:m);
        if((used>>r)&1)continue;
        order[j]=r;
        for(int s=1;s>=-1;s-=2){
            if(!j&&s<0)continue;
            sig[j]=s;
            p[j+1]=p[j];p[j+1][h]=s*m;
            need(p[j+1][h]!=p[j][h]);
            dir[j]=p[j+1][h]>p[j][h]?1:-1;
            if(!simple(j))continue;
            if(j==n)leaf();
            else walk(j+1,used|(1<<r));
        }
    }
}
void print(const map<Hist,Total>& tab,char c){
    for(auto& e:tab){
        printf("%c %d %llu %llu",c,n,(unsigned long long)e.second.count,(unsigned long long)e.second.weight);
        for(int i=0;i<=n;i++)printf(" %d",(int)e.first[i]);
        puts("");
    }
}
}
int main(int argc,char**argv){
    int d=argc<2?8:atoi(argv[1]);need(d>=0&&d<=Max);
    for(n=0;n<=d;n++){
        lines.clear();extras.clear();L=n+1;
        walk(0,0);
        print(lines,'S');print(extras,'E');printf("end %d\n",n);fflush(stdout);
    }
}
