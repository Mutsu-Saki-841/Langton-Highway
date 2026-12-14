// Independent C++17 check for the nine-window linear certificate.
// No inclusion of the ant enumerators or of the Python graph code.
// Run as nine_audit advance/local/nine-linear-scores.txt [reward=63] [bound=2044]
#include <algorithm>
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <map>
#include <queue>
#include <set>
#include <sstream>
#include <stdexcept>
#include <string>
#include <unordered_map>
#include <utility>
#include <vector>
using namespace std;
namespace {
using Point=pair<int,int>;
constexpr int dx[]={0,1,0,-1},dy[]={1,0,-1,0};
const string W="10110000110110000110000110100001011110000100100001111010000100001111010000101100111100110000110010110110";
const string T="000011011000011000011011";
const string U="0010111100001001000011110100";
void check(bool ok,const string& message){if(!ok)throw runtime_error(message);}
int parity(int x){return (x%2+2)%2;}

string cyclic(const string& w,int n){
    string z;
    while(int(z.size())<n)z+=w;
    return z.substr(0,n);
}
set<string> factors(const string& w,int n){
    string z=cyclic(w,n+int(w.size()));
    set<string> out;
    for(int j=0;j<int(w.size());++j)out.insert(z.substr(j,n));
    return out;
}
struct Pose {int x,y,d;};
Pose advance(Pose h,int b){
    h.d=(h.d+(b==0?1:3))%4;
    h.x+=dx[h.d];h.y+=dy[h.d];
    return h;
}
vector<Pose> route(const string& w){
    vector<Pose> path={{0,0,0}};
    for(char c:w)path.push_back(advance(path.back(),c-'0'));
    return path;
}
int rot(int s){
    int u=0;
    // Slow coordinate rotation about the centre of a 4-by-4 square.
    for(int y=0;y<4;++y)for(int x=0;x<4;++x)
        if((s>>(4*x+y))&1)u|=1<<(4*(3-y)+x);
    return u;
}
int key(int x){
    int z=x;
    for(int j=1;j<4;++j){x=rot(x);z=min(z,x);}
    return z;
}
struct Scores{
    int best;
    array<vector<int>,2> phi;
    explicit Scores(const string& filename,int bound):best(0){
        array<map<int,int>,2> raw;
        ifstream in(filename);
        string s;
        while(getline(in,s)){
            if(!s.size() || s[0]=='#')continue;
            istringstream z(s);
            int p,b,t;
            check(bool(z>>p>>b>>t),"invalid score");
            string extra;check(!(z>>extra),"trailing data");
            check((p==0||p==1) && b>0 && b<=65535 && b==key(b) && t>0 && t<=bound,"score range");
            check(raw[p].emplace(b,t).second,"duplicate score");
            best=max(best,t);
        }
        check(in.eof() && best==bound,"maximum score");
        cout<<"Score counts "<<raw[0].size()<<", "<<raw[1].size()<<" max="<<best<<'\n';
        for(int p=0;p<2;++p)for(int x=0;x<=65535;++x)phi[p].push_back(raw[p][key(x)]);
    }
    // For unknown cells build both completions from a list of bit positions.
    int change(int p,int known,int left,int right)const{
        array<int,16> free{};int n=0;
        for(int j=0;j<16;++j)if(!(known>>j&1))free[n++]=j;
        int ans=-best;
        for(int k=0;k<(1<<n);++k){
            int mask=0;
            for(int j=0;j<n;++j)if(k>>j&1)mask|=1<<free[j];
            ans=max(ans,phi[p][right|mask]-phi[p][left|mask]);
        }
        return ans;
    }
    void highway()const{
        // Evaluate thirteen literal W-blocks. A block starts at u=0, ell=2j
        // for u=x+y, ell=-x. No outside copy touches 7<=ell<=25.
        string w=cyclic(W,13*104);
        auto path=route(w);
        check(path[104].x==-2 && path[104].y==2 && path[104].d==0,"W displacement");
        int min_u=0,max_u=0,min_l=0,max_l=0;
        for(int j=0;j<104;++j){
            int u=path[j].x+path[j].y,l=-path[j].x;
            min_u=min(min_u,u);max_u=max(max_u,u);min_l=min(min_l,l);max_l=max(max_l,l);
        }
        check(min_u==-7&&max_u==3&&min_l==0&&max_l==8,"W support");
        map<Point,int> board,initial;
        for(int j=0;j<int(w.size());++j){
            Point z={path[j].x,path[j].y};
            int b=w[j]-'0';
            initial.emplace(z,b);
            if(board.count(z))check(board.at(z)==b,"impossible W word");
            board[z]=1-b;
        }
        for(int x=-25;x<=-7;++x)for(int u=-7;u<=3;++u)
            check(initial.at({x,u-x})==0,"missing or nonwhite W point");
        int cases=0,upper=-best;
        for(int x=-19;x<=-18;++x)for(int y=-13-x;y<=3-x;++y){
            int setbits=0,after=0,free=0;
            for(int i=0;i<4;++i)for(int j=0;j<4;++j){
                Point z={x+i,y+j};
                int b=1<<(4*i+j);
                if(!initial.count(z)){++free;continue;}
                check(initial.at(z)==0,"W starting colour");
                setbits+=b;
                if(board.at(z))after+=b;
            }
            upper=max(upper,change(parity(x+y),setbits,0,after));
            cases+=1<<free;
        }
        check(cases==168242 && upper<=0,"W square increase");
        cout<<"W exterior completions "<<cases<<" upper="<<upper<<'\n';
    }
};
constexpr int N=150;
struct Network{
    bool legal[512]{};
    int cells[2*N+3][2*N+3]{};
    string buf;
    vector<string> nodes;
    vector<vector<int>> out,back;
    unordered_map<string,int> id;
    int edges=0;
    int node(const string& x){
        auto p=id.emplace(x,int(id.size()));
        if(p.second){nodes.push_back(x);out.push_back({});back.push_back({});}
        return p.first->second;
    }
    void dfs(Pose z,int state){
        if(buf.size()==N){
            int i=node(buf.substr(0,N-1)),j=node(buf.substr(1));
            out[i].push_back(j);back[j].push_back(i);++edges;
            return;
        }
        // zero denotes an unassigned square, otherwise encoded next bit + 1.
        auto& c=cells[N+1+z.x][N+1+z.y];
        int prior=c;
        for(int b=1;b>=0;--b){
            if(prior && prior!=b+1)continue;
            int r=(state*2+b)%512;
            if(buf.size()>=8 && !legal[r])continue;
            buf.push_back(char('0'+b));c=2-b;
            dfs(advance(z,b),r);
            c=prior;buf.pop_back();
        }
    }
    Network(){
        check(W.size()==104,"reference");
        for(auto& s:factors(W,9))legal[stoi(s,nullptr,2)]=true;
        dfs({0,0,0},0);
        check(nodes.size()==157114 && edges==164283,"physical word graph");
        cout<<"9-legal vertices "<<nodes.size()<<" edges "<<edges<<'\n';
    }
    set<int> reachable(int start,bool reverse)const{
        const auto& a=reverse?back:out;
        set<int> seen={start};
        vector<int> todo={start};
        for(size_t j=0;j<todo.size();++j)for(int k:a[todo[j]])
            if(seen.insert(k).second)todo.push_back(k);
        return seen;
    }
    set<int> component(const string& word,bool simple)const{
        int i=id.at(cyclic(word,N-1));
        auto f=reachable(i,false),r=reachable(i,true);
        set<int> both;
        set<string> turns;
        for(auto u:f)if(r.count(u))both.insert(u);
        if(simple){
            for(int v:both)for(int u:out[v])if(both.count(u))
                turns.insert(nodes[v]+nodes[u].back());
            check(turns==factors(word,N) && both.size()==word.size(),"simple component");
        }
        return both;
    }
    void verify_classes(const set<int>& main,const set<int>& thin,const set<int>& large)const{
        vector<int> index(nodes.size(),-1);
        int n=0;
        for(auto c:{&main,&thin,&large}){
            for(int i:*c){check(index[i]<0,"overlapping classes");index[i]=n;}
            ++n;
        }
        for(int& i:index)if(i<0)i=n++;
        vector<int> degree(n),depth(n);
        vector<vector<int>> next(n);
        for(int i=0;i<int(nodes.size());++i)for(int j:out[i]){
            int a=index[i],b=index[j];
            if(a==b){check(a<3,"unrecognized self-loop");continue;}
            ++degree[b];next[a].push_back(b);
        }
        vector<int> todo;
        for(int i=0;i<n;++i)if(!degree[i])todo.push_back(i);
        for(size_t k=0;k<todo.size();++k){
            int i=todo[k];
            for(int j:next[i]){
                depth[j]=max(depth[j],depth[i]+1);
                if(--degree[j]==0)todo.push_back(j);
            }
        }
        check(n==122277 && int(todo.size())==n && large.size()==34712,"condensation not acyclic");
        check(*max_element(depth.begin(),depth.end())==362,"depth");
        auto pre=reachable(*main.begin(),true);
        auto good=factors(W,10);
        for(int i:pre){
            check(!large.count(i),"extra path to W");
            for(int k=0;k<=139;++k)check(good.count(nodes[i].substr(k,10)),"illegal W predecessor");
        }
        check(pre.size()==925,"reverse basin size");
        cout<<"SCCs "<<n<<" longest path 362. All "<<pre.size()<<" W predecessors are 10-legal.\n";
    }
};

struct GroupAudit{
    const Scores& score;
    int reward;
    map<array<int,4>,int> cache;
    int worst_edge(const string& w){
        constexpr int t=125;
        auto path=route(w);
        int sum=0;
        for(int x=path[t].x-3;x<=path[t].x;++x)
            for(int y=path[t].y-3;y<=path[t].y;++y){
                int last=-1,first=-1;
                int known=0,input=0,toggles=0,start_mask=0,end_mask=0;
                bool close=true;
                for(int k=0;k<N;++k){
                    auto z=path[k];
                    if(z.x<x||z.x-x>3||z.y<y||z.y-y>3)continue;
                    if(k>t&&k<=t+20){close=false;break;}
                    if(k<=t && (last<0 || k-last>20)){first=k;start_mask=toggles;}
                    last=k;
                    int bit=1<<(4*(z.x-x)+z.y-y);
                    if(!(known&bit)){
                        known|=bit;
                        if(w[k]=='1')input|=bit;
                    }
                    check(bool((input^toggles)&bit)==(w[k]=='1'),"colour replay");
                    toggles^=bit;
                    if(k==t)end_mask=toggles;
                }
                if(!close)continue;
                check(first>=20 && first<=t,"unseen initial cluster");
                int l=input^start_mask,r=input^end_mask;
                if(l==r)continue;
                array<int,4> z={parity(x+y),known,l,r};
                auto it=cache.find(z);
                if(it==cache.end())it=cache.emplace(z,score.change(z[0],known,l,r)).first;
                sum+=it->second;
            }
        return sum;
    }
    int check_internal(const Network& g,const set<int>& subset,int expect){
        cache.clear();
        map<int,int> compact;
        for(int i:subset)compact.emplace(i,int(compact.size()));
        vector<vector<Point>> edges(subset.size());
        int count=0;
        for(int i:subset)for(int j:g.out[i])if(subset.count(j)){
            string w=g.nodes[i]+g.nodes[j].back();
            int cost=worst_edge(w);
            edges[compact.at(i)].emplace_back(compact.at(j),cost+reward);++count;
        }
        check(count==expect,"internal edge count");
        // Compute bounds on path weights in the forward direction rather than
        // heights of paths leading INTO a vertex. Check every edge afterwards.
        vector<vector<Point>> incoming(edges.size());
        for(int i=0;i<int(edges.size());++i)for(auto [j,w]:edges[i])incoming[j].emplace_back(i,w);
        vector<int64_t> val(edges.size());
        vector<int> work(edges.size(),1);
        vector<int> todo;
        for(int i=0;i<int(edges.size());++i)todo.push_back(i);
        int pops=0;
        while(!todo.empty()){
            int j=todo.back();todo.pop_back();work[j]=0;
            for(auto [i,c]:incoming[j])if(val[i]<c+val[j]){
                val[i]=c+val[j];
                if(!work[i]){work[i]=1;todo.push_back(i);}
            }
            check(++pops<20000000,"positive cycle or relaxation guard");
        }
        for(int i=0;i<int(edges.size());++i)for(auto [j,w]:edges[i])
            check(val[i]>=val[j]+w,"failed edge inequality");
        auto high=*max_element(val.begin(),val.end());
        check(high<100000000,"height range");
        cout<<"Group "<<subset.size()<<" internal edges "<<count<<" box cases "<<cache.size()<<" max="<<high<<'\n';
        return int(high);
    }
};

void refine(const Scores& s,int t,int h){
    // Group a bit by its orbit under quarter turns about (3/2,3/2).
    array<int,16> cat={0,1,2,0,2,3,3,1,1,3,3,2,0,2,1,0};
    const int share[2][4]={{1064,1632,980,917},{0,741,741,741}};
    int upper[2]{};
    for(int p=0;p<2;++p){
        for(int z=0;z<65536;++z){
            int pay=0;
            for(int b=0;b<16;++b)if(z>>b&1)pay+=share[p][cat[b]];
            check(s.phi[p][z]<=pay,"allocation");
            upper[p]=max(upper[p],s.phi[p][z]);
        }
    }
    int start=0,growth=0;
    for(int p=0;p<2;++p){
        int paid=0,add=0,erase=0;
        for(int k=0;k<16;++k){
            int bp=parity(p+k/4+k%4);
            paid+=share[bp][cat[k]];
            int up=0,down=0;
            for(int z=0;z<65536;++z)if(!(z&(1<<k))){
                int d=s.phi[bp][z+(1<<k)]-s.phi[bp][z];
                up=max(up,d);down=max(down,-d);
            }
            add+=up;erase+=down;
        }
        cout<<"Parity "<<p<<" per cell "<<paid<<" add "<<add<<" erase "<<erase<<'\n';
        start=max(start,paid);growth=max({growth,add,erase});
    }
    int64_t sum=718LL*growth+20LL*(8*upper[0]+9*upper[1])+2LL*149*8*(upper[0]+upper[1])+2LL*149*63+t+h;
    cout<<"Cost numerator "<<sum<<" / 63 + 718.\n";
    check(start<=217*63 && sum<=int64_t(351000-718)*63,"refined bound");
}

} // namespace
int main(int argc,char**argv){
    try{
        check(argc>=2 && argc<=4,"usage: nine_audit scores.txt [reward] [bound]");
        int reward=argc>2?stoi(argv[2]):63;
        int bound=argc>3?stoi(argv[3]):2044;
        check(reward>0 && reward<=100000 && bound>0&&bound<=100000,"parameters");
        Scores s(argv[1],bound);s.highway();
        Network g;
        auto w=g.component(W,true),t=g.component(T,true),h=g.component(U,false);
        g.verify_classes(w,t,h);
        GroupAudit audit{s,reward,{}};
        int a=audit.check_internal(g,t,24);
        int b=audit.check_internal(g,h,36277);
        int64_t amount=(16LL*718+340+2*16*149)*bound+2*149*reward+a+b;
        if(reward==63&&bound==2044){
            check(a==2129&&b==15593&&amount==33958720,"certificate constants");
            refine(s,a,b);
        }
        cout<<"PASS nine-window certificate.\n";
        return 0;
    }catch(const exception& e){cerr<<e.what()<<'\n';return 1;}
}
