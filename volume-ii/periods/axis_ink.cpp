// Independent direct potential on a record-line graph.
// A horizontal-first pair has reward 3*dH+dV-2. Give a further reward
// of 4 when this pair reaches a new line.
// Directions are 0=N,1=E,2=S,3=W. Bits are low-end first.
#include <algorithm>
#include <array>
#include <cstdio>
#include <cstdlib>
#include <deque>
#include <vector>
using namespace std;
constexpr int X[]={0,1,0,-1}, Y[]={1,0,-1,0}, WIDTH=12;
constexpr int NB=1<<WIDTH, NS=2*NB, ALL=NS*5*32;
void require(bool x){if(!x){fprintf(stderr,"failed\n");exit(2);}}
inline int direction(int s){return (s/NB)*2+1;}
inline int turn(int d,int bit){return (d+(bit?3:1))&3;}
inline int key(int d,int bits){return (d/2)*NB+(bits&(NB-1));}
bool physical(int d,int bits,int len,int fresh=-1){
    // Simulate with explicit initially unset memory to the west or south.
    signed char a[33][33]={};
    if(fresh==1)a[15][16]=2;
    int x=16,y=16;
    for(int t=0;t<len;++t,bits>>=1){
        int b=bits&1;
        if(a[x][y]){
            if(a[x][y]!=b+1)return false;
        }else if(b&&((fresh==0&&x>=16)||(fresh==1&&y>=16)))return false;
        a[x][y]=(signed char)(2-b);
        d=turn(d,b); x+=X[d];y+=Y[d];
    }
    return true;
}
struct Edge{int j,c;};
vector<int> out[NS];
bool used[NS],fresh[NS];
void words(){
    int edges=0;
    for(int h:{1,3})for(int w=0;w<4*NB;w++){
        if(!physical(h,w,WIDTH+2))continue;
        int k=turn(turn(h,w&1),w&2);
        int i=key(h,w),j=key(k,w>>2);
        out[i].push_back(j);used[i]=used[j]=true;++edges;
    }
    require(count(used,used+NS,true)==2600&&edges==7360);
}
inline int bin(int z){return 1<<(clamp(z,-2,2)+2);}
int shift(int mask,int z){
    // Enumerate representatives in the five intervals. The two extremes
    // need at most two representatives for a translation by one.
    int ans=0;
    for(int u=-3;u<=3;u++)if(mask&bin(u))ans|=bin(u-z);
    return ans;
}
int pack(int i,int d,int mask){return (i*5+d)*32+mask;}
void verify(int axis,int reward){
    vector<vector<Edge>> g(ALL);
    vector<int> list;
    vector<char> was(ALL);
    auto add=[&](int i){if(!was[i]){was[i]=1;list.push_back(i);}};
    int freshCount=0;
    for(int i=0;i<NS;i++){
        fresh[i]=used[i]&&direction(i)==1&&physical(1,i,WIDTH,axis);
        if(fresh[i]){
            ++freshCount;
            add(pack(i,0,axis?bin(-1):0));
        }
    }
    int edges=0;
    for(size_t q=0;q<list.size();q++){
        int old=list[q], d=(old/32)%5, m=old%32, i=old/160;
        int x=0,y=0,h=direction(i), cost=-2;
        bool bad=false;
        for(int t=0;t<2;t++){
            int p=axis?y:x, u=axis?x:y;
            int b=(i>>t)&1;
            if(p==d){
                if(b&&!(m&bin(u)))bad=true;
                m|=bin(u);
            }else if(p>d&&b)bad=true;
            h=turn(h,b); x+=X[h];y+=Y[h];
            cost+=(t?1:3)*(1-2*b);
        }
        if(bad)continue;
        int p=axis?y:x, u=axis?x:y;
        require(abs(p)==1&&abs(u)==1);
        int shifted=shift(m,u);
        for(int j:out[i]){
            auto link=[&](int v,int c){
                g[old].push_back({v,c});add(v);++edges;
            };
            if(p>d){
                if(fresh[j])link(pack(j,0,axis?bin(-1):0),cost+reward);
                continue;
            }
            // Cases 4 and 5 cover all possible truncated successors.
            for(int depth=d;depth<=(d==4?5:d);depth++){
                if(depth==5&&p<0)continue;
                link(pack(j,min(4,depth-p),shifted),cost);
            }
        }
    }
    deque<int> q(list.begin(),list.end());
    vector<int> phi(ALL,0);
    vector<char> pending=was;
    unsigned long long pops=0;
    while(!q.empty()){
        int i=q.front();q.pop_front();pending[i]=0;++pops;
        for(auto [j,c]:g[i])if(phi[i]+c>phi[j]){
            phi[j]=phi[i]+c;
            require(phi[j]<128);
            if(!pending[j]){q.push_back(j);pending[j]=1;}
        }
    }
    for(int i:list)for(auto [j,c]:g[i])require(phi[i]+c<=phi[j]);
    printf("axis=%d reward=%d fresh=%d states=%zu edges=%d pops=%llu max=%d\n",
           axis,reward,freshCount,list.size(),edges,pops,*max_element(phi.begin(),phi.end()));
    fflush(stdout);
}
int main(int argc,char** argv){
    int reward=argc>1?atoi(argv[1]):4;
    require(reward>=1&&reward<=4);
    words();verify(0,reward);verify(1,reward);
}
