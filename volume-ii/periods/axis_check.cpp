// Independent implementation. Ordinary single turns, reverse finite graph.
#include "axis_reverse.hpp"
#include <array>
#include <algorithm>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <map>
#include <queue>
#include <unordered_map>
#include <vector>
using namespace std;
using I = uint64_t;
constexpr int R=64,L=2*R+1,D=5;
constexpr int step[]={L,-1,-L,1}; // E,S,W,N. i=(x+R)*L+(y+R)
int pos(int x,int y){return (x+R)*L+y+R;}
unsigned char colour[L*L]; // 0 unknown, 1 white, 2 black
struct Node {
    int full=0;
    // code=(distance from frontier)*512+(ordinate+96)*2+black.
    vector<int> exceptions;
    bool operator<(const Node&v)const{
        if(full!=v.full)return full<v.full;
        return exceptions<v.exceptions;
    }
};
map<Node,int> price;
priority_queue<pair<int,Node>> queue1;
int capacity,depth,wall;
bool shorten=false;
I steps=0,hits=0;
using Snap=array<I,4*(D+1)+1>;
struct Hash {
    size_t operator()(const Snap&v)const{
        I k=0x243f6a8885a308d3ULL;
        for(I b:v)k=(k^b)*0x9e3779b97f4a7c15ULL;
        return k^(k>>27);
    }
};
Snap current;
unordered_map<Snap,int,Hash> visited;
void update(int i,unsigned char c){
    colour[i]=c;
    if(!depth)return;
    int column=R-i/L,y=i%L;
    if(column<0||column>D||y>=128)abort();
    int w=4*column+(y>>6);
    I u=I(1)<<(y&63);
    current[w]=(current[w]&~u) | ((c==1)?u:0);
    current[w+2]=(current[w+2]&~u) | ((c==2)?u:0);
}
void terminal(int ordinate,int t){
    if(t%4!=2)abort();
    hits++;
    Node v;v.full=min(D,depth+1);
    int upto=(t<=18)?min(D,wall+1):v.full;
    for(int k=1;k<=upto;k++)for(int y=-R;y<=R;y++){
        int c=colour[pos(1-k,y)];
        if(!c&&k<=v.full)abort();
        if(!c||(k<=v.full&&c==1))continue;
        int j=y-ordinate;
        if(j<-60||j>60)abort();
        v.exceptions.push_back(k*512+(j+96)*2+int(c==2));
    }
    int w=(capacity+2-t)/2;
    auto &p=price[v];
    if(w>p){p=w;queue1.emplace(w,v);}
}
Reverse::Costs approach[D+1][2][47];
vector<array<unsigned char,47*(D-2)>> distances;
I stamp=1,epoch[L];
int projected[L];
int window(int j){
    if(j<-60||j>60)abort();
    if(epoch[j+R]==stamp)return projected[j+R];
    int m=0;
    for(int x=0;x>=-2;x--)for(int y=3;y>=-3;y--){
        int c=colour[pos(x,j+y)];
        if(!c&&x>=-depth)abort();
        m=2*m+(c==2);
    }
    if(depth==1)m=Reverse::M+(m>>7);
    epoch[j+R]=stamp;
    return projected[j+R]=m;
}
bool possible(int out,int y,int t){
    int rem=capacity-t;
    if(rem>=Reverse::R)return true;
    int dyads=rem/2;
    if(dyads<wall+out+1)return false;
    for(int r=-dyads;r<=dyads;r++){
        int j=y-r;
        if(!(j%2))continue;
        if((wall+out+r)%2==0)abort();
        int m=window(j);
        auto &d=distances[m][47*(wall-3)+23+r];
        if(!d){
            d=Reverse::R;
            for(int k=0;k<Reverse::cols;k++)
                d=min(d,(unsigned char)(approach[wall][out][23+r][k]+Reverse::cost[m][k]));
        }
        if(d<=rem)return true;
    }
    return false;
}
void trace(int p,int h,int t){
    int x=p/L-R,y=p%L-R;
    if(t+2*(1-x)-(h%2)>capacity)return;
    // 44 single turns = 22 completed pairs. For the 17-pair version,
    // change the left boundary only at a horizontal entry.
    if(shorten&&depth&&wall==5&&x>=-4&&t>=44&&t%2==0){
        wall=4;
        trace(p,h,t);
        wall=5;
        return;
    }
    if(t%2!=h%2)abort();
    steps++;
    if(x==1){if(h!=0)abort();terminal(y,t);return;}
    if(depth&&x==-wall-1){
        if(h!=2)abort();
        if(!possible(1,y,t))return;
        // Outside the wall the number of dyads is odd and covers the height change.
        for(int r=1;t+2*(r+wall+1)<=capacity;r+=2){
            trace(p+L-r,0,t+2*r);
            trace(p+L+r,0,t+2*r);
        }
        return;
    }
    if(depth&&x==-wall&&h==0){
        if(!possible(0,y,t))return;
        if(capacity-t>=36&&(!shorten||wall<5)){
            current.back()=I(y+96);
            auto key=current;
            if(shorten)for(int i=20;i<=23;i++)key[i]=0;
            auto [it,add]=visited.try_emplace(key,t);
            if(!add){
                if(it->second<=t)return;
                it->second=t;
            }
            if(visited.size()>2000000)visited.clear();
        }
    }
    unsigned char c=colour[p];
    for(int b=0;b<=1;b++)if(!c||b+1==c){
        update(p,2-b);
        if(x>=-2)++stamp;
        int g=(h+(b?3:1))%4;
        trace(p+step[g],g,t+1);
    }
    update(p,c);
    if(x>=-2)++stamp;
}
void run(const Node&v,int goal){
    depth=v.full;wall=depth?min(D,max(3,depth+1)):D;
    capacity=2*(goal-1);
    if(capacity>=120)abort();
    visited.clear();
    current={};
    for(int i=0;i<L*L;i++)colour[i]=(i/L-R>=-depth);
    for(int z:v.exceptions){
        int k=z/512,y=(z%512)/2-96;
        colour[pos(-k,y)]=1+(z%2);
    }
    if(depth)for(int x=-wall;x<=0;x++)for(int y=-R;y<R;y++){
        int p=pos(x,y);update(p,colour[p]);
    }
    ++stamp;
    trace(pos(0,0),0,0);
}
int main(int argc,char**argv){
    int goal=argc>1?atoi(argv[1]):17;
    if(goal<12||goal>17||argc>2)abort();
    shorten=goal==17;
    Reverse::build();
    for(int s=3;s<=D;s++)for(int out=0;out<=1;out++)for(int r=-23;r<=23;r++)
        approach[s][out][r+23]=Reverse::approach({-s-out,r,2*out});
    distances.resize(Reverse::cost.size());
    run(Node{},goal);
    int peak=0,runs=0;
    while(!queue1.empty()){
        auto [w,v]=queue1.top();queue1.pop();
        if(price.at(v)!=w)continue;
        if(w>peak||runs%1000==0){
            printf("run=%d states=%d steps=%llu w=%d\n",runs,int(price.size()),(unsigned long long)steps,w);
            fflush(stdout);
        }
        peak=max(peak,w);runs++;
        run(v,goal+w);
    }
    printf("goal=%d states=%d runs=%d steps=%llu hits=%llu max-debt=%d\n",goal,int(price.size()),runs,(unsigned long long)steps,(unsigned long long)hits,peak);
}
