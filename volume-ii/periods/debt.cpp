// Computer-assisted proof of the record-time inequality. See DEBT.md.
// GNU C++17, or a C++17 compiler with unsigned __int128.
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstdlib>
#include <iostream>
#include <map>
#include <unordered_map>
#include <vector>
using namespace std;
using U = uint64_t;
using Row = unsigned __int128;
constexpr int offset = 62;
void require(bool ok){
    if (!ok) { cerr << "aborted: failed invariant or resource limit\n"; exit(2); }
}
Row cell(int x){
    require(abs(x)<offset);
    return Row(1)<<(offset+x);
}
Row translate(Row m,int x){
    require(abs(x)<offset);
    Row r = x>=0 ? m>>x : m<<(-x);
    require((x>=0 ? r<<x : r>>(-x))==m);
    return r;
}

// Reverse shortest paths in a 22-site patch. Outside excursions have cost 1
// after the move leaving the patch, whatever the exit and reentry positions.
namespace Patch {
constexpr int width=21, origin=10*(width+1), size=width*width;
constexpr int delta[]={1-width,1+width,width-1,-1-width}; // N E S W in (s,d)
constexpr int count=1<<22, infinity=50;
int bit[size],level[size];
unsigned char val[count],partial[count/16];
vector<int> queue[infinity];
void back(int mask,int cost,int p,int next){
    // At each visited site we know the new colour and outgoing direction.
    while(bit[p]){
        int old=(mask&bit[p]) ? 0 : 1;
        mask ^= bit[p];
        next = (next+3+2*old)%4;
        p -= delta[next];
        if(++cost>=infinity)return;
    }
    if(level[p]<2 && val[mask]>cost){
        val[mask]=cost;
        queue[cost].push_back(mask);
    }
}
void build(){
    for(int z=0;z<size;z++) level[z]=z%width-10;
    int n=0;
    for(int s=-3;s<=1;s++)for(int d=-4;d<=4;d++)
        if((s+d)%2==0) bit[origin+s+d*width]=1<<n++;
    require(n==22);
    vector<pair<int,int>> exits;
    for(int z=0;z<size;z++)if(bit[z])for(int g=0;g<4;g++){
        int q=z+delta[g];
        if((g+level[z])%2!=0 && !bit[q] && level[q]<2) exits.push_back({z,g});
    }
    fill_n(val,count,infinity);
    // Last site (s,d)=(1,1) must have just turned E -> N on black.
    int last=origin+1+width;
    for(int m=0;m<count;m++)if(!(m&bit[last]))back(m,0,last,0);
    for(int c=1;c<infinity;c++)for(int m:queue[c])if(val[m]==c)
        for(auto [z,g]:exits)back(m,c+1,z,g);
    for(int i=0;i<count/16;i++) partial[i]=*min_element(val+16*i,val+16*(i+1));
    U sum=0;
    for(unsigned char v:val)sum+=v;
    cout<<"patch exits="<<exits.size()<<" sum="<<sum<<" white="<<int(val[0])
        <<" bottom-free="<<int(partial[0])<<'\n';
}
}

// Rows 0..7 in Board represent s=-6..1. In a State only -6..-1 are stored.
// The bottom 'uncertain' rows have a separate known mask, the rest are full.
struct Board {
    array<Row,8> black{};
    array<Row,6> known{};
};
struct State {
    int uncertain=6;
    array<Row,6> black{},known{};
    bool operator<(const State& v) const {
        if(uncertain!=v.uncertain)return uncertain<v.uncertain;
        if(known!=v.known)return known<v.known;
        return black<v.black;
    }
};
Board grid;
State start;
map<State,int> debt;
map<int,vector<State>> todo;
int cap;
U initial=0,nodes=0,hits=0;
void arrive(int x,int t){
    require(t<=cap && t%2==0);
    ++hits;
    State v;
    v.uncertain=max(0,start.uncertain-2);
    for(int i=v.uncertain;i<6;i++)v.black[i]=translate(grid.black[i+2],x);
    // Keep additional constraints from short first segments only.
    if(start.uncertain==6 && t<=28)for(int i=0;i<4;i++){
        v.known[i]=translate(grid.known[i+2],x);
        v.black[i]=translate(grid.black[i+2],x);
        require(!(v.black[i]&~v.known[i]));
    }
    require(!(v.black[5]&cell(0)));
    int w=cap+2-t;
    auto& old=debt[v];
    if(w>old){old=w;todo[w].push_back(v);}
}

// Unrestricted first segment: 0 = unknown, 1 = white, 2 = black.
constexpr int side=129, home=(side+1)*64, step[]={side,1,-side,-1};
unsigned char colour[side*side];
void first(int z,int s,int h,int t){
    if(t+2-s>cap)return;
    ++initial;
    int x=z%side-64;
    if(s==2){require(h==0);arrive(x,t);return;}
    int old=colour[z];
    if(s>=0)grid.black[s+6]^=cell(x);
    for(int b=0;b<=1;b++)if(old==0||old==1+b){
        Row a=0,o=0;
        if(s<0&&s>=-4){
            int i=s+6;
            a=grid.known[i];o=grid.black[i];grid.known[i]|=cell(x);
            grid.black[i]=b ? o&~cell(x) : o|cell(x);
        }
        colour[z]=2-b;
        int g=(h+1+2*b)&3;
        first(z+step[g],s+(g<2?1:-1),g,t+1);
        if(s<0&&s>=-4){grid.known[s+6]=a;grid.black[s+6]=o;}
    }
    if(s>=0)grid.black[s+6]^=cell(x);
    colour[z]=old;
}

// A fixed six-row search, with arbitrary excursion reentries below s=-6.
struct Key {
    Board board; int x;
    bool operator==(const Key& k)const{
        return x==k.x && board.black==k.board.black && board.known==k.board.known;
    }
};
struct Hash {
    size_t operator()(const Key& k)const{
        U h=k.x;
        for(Row v:k.board.known)h=h*11995408973635179863ULL+U(v)+U(v>>64);
        for(Row v:k.board.black)h=((h^U(v))*11995408973635179863ULL+U(v>>64))*11400714819323198485ULL;
        return h;
    }
};
unordered_map<Key,int,Hash> best;
int patch_cost(int j){
    require(offset+j-3>=0&&offset+j+3<128);
    // s=-3,-2,-1,0,1. The two even rows contain five pixels each.
    const auto& a=grid.black;
    int m= (a[3]>>(offset+j-3)&15)
         |((a[4]>>(offset+j-3)&31)<< 4)
         |((a[5]>>(offset+j-2)&15)<< 9)
         |((a[6]>>(offset+j-2)&31)<<13)
         |((a[7]>>(offset+j-1)&15)<<18);
    return start.uncertain==4 ? Patch::partial[m>>4] : Patch::val[m];
}
bool feasible(int x,int t,int extra){
    int r=cap-t;
    if(r>=40+extra)return true;
    int d=2*x+6;
    for(int j=x+3-(r+4)/2;j<=x+3+(r+4)/2;j++){
        int dist=max(3+extra,abs(d-2*j)-4);
        if(dist<r && dist+patch_cost(j)<=r)return true;
    }
    return false;
}
void visit(int x,int s,int h,int t){
    if(t+2-s>cap)return;
    ++nodes;
    if(s==2){require(h==0);arrive(x,t);return;}
    if(s==-6 && h==0){
        if(!feasible(x,t,0))return;
        Key k{grid,x};
        auto [it,fresh]=best.emplace(k,t);
        if(!fresh){
            if(it->second<=t)return;
            it->second=t;
        }
        require(best.size()<=7400000);
    }
    Row mask=cell(x);
    int i=s+6;
    Row& row=grid.black[i];
    Row old=row;
    bool fixed=i>=4 || i>=start.uncertain || (grid.known[i]&mask);
    if(!fixed)grid.known[i]|=mask;
    for(int b=0;b<=1;b++){
        if(fixed && int(bool(old&mask))!=b)continue;
        row=b ? old&~mask : old|mask;
        int g=(h+1+2*b)&3;
        if(s==-6 && g>=2){
            require(g==3);
            if(!feasible(x,t,2))continue;
            // Total price includes reading and leaving the current site.
            visit(x-1,-6,0,t+2);
            for(int u=0;t+4+2*u+8<=cap;u++){
                if(u!=1)visit(x-u,-6,0,t+4+2*u);
                if(u!=0)visit(x+u,-6,0,t+4+2*u);
            }
        }else visit(x+(g==1)-(g==3),s+(g<2?1:-1),g,t+1);
    }
    row=old;
    if(!fixed)grid.known[i]^=mask;
}

int main(int argc,char** argv){
    int goal=argc>1 ? atoi(argv[1]) : 42;
    require(argc<=2&&(goal==40||goal==42||goal==44));
    Patch::build();
    cap=goal-2;
    for(int z=0;z<side*side;z++)
        colour[z]=(z/side+z%side>=128 || z==home-side)?1:0;
    first(home,0,0,0);
    cout<<"goal="<<goal<<" initial="<<initial<<" destinations="<<debt.size()<<'\n'<<flush;
    unsigned runs=0,peak=0;
    int high=0;
    while(!todo.empty()){
        auto it=prev(todo.end());int w=it->first;
        start=it->second.back();it->second.pop_back();
        if(it->second.empty())todo.erase(it);
        if(debt.at(start)!=w)continue;
        high=max(high,w);cap=goal+w-2;
        require(cap<=110&&++runs<=100000);
        best.clear();
        grid={};
        for(int i=0;i<6;i++){grid.black[i]=start.black[i];grid.known[i]=start.known[i];}
        visit(0,0,0,0);
        peak=max(peak,unsigned(best.size()));
    }
    cout<<"complete states="<<debt.size()<<" expansions="<<runs<<" max-debt="<<high
        <<" nodes="<<nodes<<" hits="<<hits<<" peak="<<peak<<'\n';
}
