// First-read prefix coverage for a prescribed budget. Prints every surviving
// prefix as (internal price, mass used, initial black cells in discovery order).
// All prefixes are generated before a row is interpreted. Use lower.py for
// the infinite continuation argument.
#include <algorithm>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <string>
using namespace std;
using U=uint64_t;
constexpr int side=2048,zero=(side/2)*(side+1),step[]={side,1,-side,-1};
constexpr char W[]="10110000110110000110000110100001011110000100100001111010000100001111010000101100111100110000110010110110";
static_assert(sizeof(W)==105);
unsigned char board[side*side];
int mmax,r,b,tmax,ink[20]; U nodes=0,hits=0,mask;
struct Bucket { int size=0; U values[104]; };
Bucket good[4096];
void require(bool p){if(!p)throw runtime_error("failed check");}
inline bool allowed(U x){
    U z=x&mask;
    auto const &v=good[z&4095];
    for(int j=0;j<v.size;++j)if(v.values[j]==z)return true;
    return false;
}
void dfs(int z,int h,int m,int t,U past,int cost){
    ++nodes;
    if(t==tmax){
        ++hits;
        cout<<cost<<' '<<m;
        for(int i=0;i<m;++i)cout<<' '<<ink[i]%side-side/2<<' '<<ink[i]/side-side/2;
        cout<<'\n';
        return;
    }
    int old=board[z];
    if(!old&&m<mmax){
        U s=2*past+1;
        int newcost=cost+(t+1>=r&&!allowed(s));
        if(newcost<=b){
            board[z]=1;ink[m]=z;
            int d=(h+3)&3;
            dfs(z+step[d],d,m+1,t+1,s,newcost);
        }
    }
    int value=(old==2);
    U s=2*past+value;
    int newcost=cost+(t+1>=r&&!allowed(s));
    if(newcost<=b){
        board[z]=2-value;
        int d=(h+1+2*value)&3;
        dfs(z+step[d],d,m,t+1,s,newcost);
    }
    board[z]=old;
}
int main(int argc,char**argv){
    ios::sync_with_stdio(false);
    require(argc==5);
    mmax=stoi(argv[1]);r=stoi(argv[2]);b=stoi(argv[3]);tmax=stoi(argv[4]);
    require(0<=mmax&&mmax<=20&&1<=r&&r<=63&&b>=0&&1<=tmax&&tmax<=1000);
    mask=(U(1)<<r)-1;
    for(int j=0;j<104;++j){
        U x=0;
        for(int i=0;i<r;++i)x=2*x+W[(j+i)%104]-'0';
        if(allowed(x))continue;
        auto &slot=good[x&4095];
        slot.values[slot.size++]=x;
    }
    dfs(zero,0,0,0,0,0);
    cout.flush();
    require(cout.good());
    cerr<<"nodes "<<nodes<<" hits "<<hits<<'\n';
}
