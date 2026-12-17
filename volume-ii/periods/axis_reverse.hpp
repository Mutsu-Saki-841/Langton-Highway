// Reverse shortest path computation on a 3 by 7 rectangle.
// The comparison walk in the exterior ignores all obstacles.
#include <array>
#include <vector>
#include <algorithm>
#include <cstdio>
#include <cstdlib>
namespace Reverse {
using std::array;
using std::vector;
struct Pose{int x,y,h;};
constexpr int ux[4]={1,0,-1,0},uy[4]={0,-1,0,1}; // E,S,W,N
constexpr int M=1<<21,R=48,cols=6;
bool inside(int x,int y){return x>=-2&&x<=0&&y>=-3&&y<=3;}
int bit(int x,int y){return 1<<((x+2)*7+y+3);}
vector<Pose> arrivals,leavings;
using Costs=array<unsigned char,cols>;
vector<Costs> cost;
vector<int> bucket[R];
int lower_length(Pose a,Pose b){
    // All moves except the last may take either sign on their prescribed axis.
    int dx=abs(b.x-ux[b.h]-a.x),dy=abs(b.y-uy[b.h]-a.y);
    for(int n=1;n<R;n++)if(((a.h+n-b.h)&1)==0){
        int hor=(n-1+(a.h&1))/2,ver=n-1-hor;
        if(hor>=dx&&ver>=dy&&(hor-dx)%2==0&&(ver-dy)%2==0)return n;
    }
    return R;
}
void submit(int node,int d){
    auto &v=cost[node/cols][node%cols];
    if(v>d){
        v=(unsigned char)d;
        bucket[d].push_back(node);
    }
}
unsigned go_back(int mask,Pose a){
    int t=0;
    for(;;){
        int x=a.x-ux[a.h],y=a.y-uy[a.h];
        if(!inside(x,y)){
            if(x>0)return 0;
            for(int i=0;i<int(arrivals.size());i++){
                auto b=arrivals[i];
                if(a.x==b.x&&a.y==b.y&&a.h==b.h)
                    return (unsigned(mask*cols+i)<<6)|unsigned(t);
            }
            std::abort();
        }
        if(++t>=R)return 0;
        int one=bit(x,y);
        mask^=one;
        int h=(a.h+((mask&one)?1:3))&3;
        a={x,y,h};
    }
}
void build(){
    for(int x=-2;x<=0;x++)for(int y=-3;y<=3;y++)for(int h=0;h<4;h++){
        if((x+y+h)%2!=0){
            if(x-ux[h]<=0&&!inside(x-ux[h],y-uy[h]))arrivals.push_back({x,y,h});
        }else{
            int i=x+ux[h],j=y+uy[h];
            if(i<=0&&!inside(i,j))leavings.push_back({i,j,h});
        }
    }
    if(int(arrivals.size())!=cols||leavings.size()!=7)std::abort();
    int ext[7][cols];
    for(int k=0;k<7;k++)for(int i=0;i<cols;i++)ext[k][i]=lower_length(leavings[k],arrivals[i]);
    Costs init;init.fill(R);
    cost.assign(M+M/128,init);
    vector<array<unsigned,7>> prev(M);
    for(int m=0;m<M;m++){
        // A successful final move may turn from either north or south.
        unsigned source=go_back(m,{1,0,0});
        if(source)submit(source>>6,source&63);
        for(int k=0;k<7;k++)prev[m][k]=go_back(m,leavings[k]);
    }
    for(int t=1;t<R;t++)for(int n:bucket[t]){
        int m=n/cols,i=n%cols;
        if(cost[m][i]!=t)continue;
        for(int k=0;k<7;k++){
            unsigned s=prev[m][k];
            if(s)submit(s>>6,t+ext[k][i]+int(s&63));
        }
    }
    unsigned long long sum=0;
    for(int m=0;m<M;m++)for(int i=0;i<cols;i++){
        sum+=cost[m][i];
        auto &v=cost[M+(m>>7)][i];
        v=std::min(v,cost[m][i]);
    }
    std::printf("reverse patch sum=%llu\n",sum);
}
Costs approach(Pose a){
    Costs v;
    for(int i=0;i<cols;i++)v[i]=(unsigned char)lower_length(a,arrivals[i]);
    return v;
}
}
