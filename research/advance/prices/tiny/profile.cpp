// Enumerate prefixes satisfying a disjunction of forced-failure bounds.
// Usage: profile MASS HORIZON r1 b1 [r2 b2 ...].  Output: used x1 y1 ...
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <map>
#include <stdexcept>
#include <string>
#include <vector>
using namespace std;
namespace {
constexpr char W[]="1011000011011000011000011010000101111000010010000111"
                   "1010000100001111010000101100111100110000110010110110";
static_assert(sizeof(W)==105);
constexpr int side=4096,zero=(side/2)*(side+1);
constexpr int step[4]={1,-side,-1,side};
struct Edge {int next,delta,limit;};
vector<array<Edge,2>> go;
int cut[231],credit[231],width,cutCount,cap,horizon,items[16];
uint64_t nodes=0,leaves=0;
unsigned char board[side*side];
void require(bool x){if(!x)throw runtime_error("bad parameter or output");}

void build(){
    string ring=W;
    while(int(ring.size())<104+width)ring+=W;
    map<string,int> state;
    state[""]=0;
    for(int i=0;i<104;++i)for(int k=1;k<=width;++k)
        state.emplace(ring.substr(i,k),int(state.size()));
    go.resize(state.size());
    for(auto& [s,j]:state)for(int bit:{0,1}){
        string v=s+char('0'+bit);
        int limit=min(width,int(v.size()));
        while(!state.count(v))v.erase(v.begin());
        go[j][bit]={state.at(v),limit-int(v.size()),limit};
    }
}

// Every smaller width r receives delta_r=max(0,limit_r-q).
// Store b_r+D_max-D_r. Only long interrupted standard runs affect it.
void visit(int z,int dir,int m,int t,int s,int bill,int best){
    ++nodes;
    if(t==horizon){
        ++leaves;
        cout<<m;
        for(int i=0;i<m;++i)cout<<' '<<items[i]%side-side/2<<' '<<items[i]/side-side/2;
        cout<<'\n';
        return;
    }
    const int old=board[z];
    auto branch=[&](int bit,int used){
        Edge e=go[s][bit];
        int d=(dir+(bit?3:1))&3;
        int u=z+step[d];
        int after=bill+e.delta;
        board[z]=2-bit;
        if(e.delta==0||e.limit<=cut[0]){
            if(after<=best)visit(u,d,used,t+1,e.next,after,best);
        }else{
            int k=0,newbest=best;
            for(;cut[k]<e.limit;++k){
                credit[k]+=min(e.delta,e.limit-cut[k]);
                newbest=max(newbest,credit[k]);
            }
            if(after<=newbest)visit(u,d,used,t+1,e.next,after,newbest);
            for(int i=0;i<k;++i)credit[i]-=min(e.delta,e.limit-cut[i]);
        }
    };
    if(!old&&m<cap){
        items[m]=z;
        branch(1,m+1);
    }
    branch(old==2,m);
    board[z]=old;
}
}
int main(int argc,char** argv){
    ios::sync_with_stdio(false);
    require(argc>=5&&argc%2==1&&argc<=463);
    cap=stoi(argv[1]);horizon=stoi(argv[2]);
    require(0<=cap&&cap<=15&&horizon>=1&&horizon<side/2);
    cutCount=(argc-3)/2;
    int best=-1;
    for(int i=0;i<cutCount;++i){
        cut[i]=stoi(argv[3+2*i]);credit[i]=stoi(argv[4+2*i]);
        require(cut[i]>width&&cut[i]<=230&&best<credit[i]&&credit[i]<=210);
        width=cut[i];best=credit[i];
    }
    build();
    visit(zero,3,0,0,0,0,best);
    cout.flush();require(cout.good());
    cerr<<"nodes "<<nodes<<" leaves "<<leaves<<'\n';
    return 0;
}
