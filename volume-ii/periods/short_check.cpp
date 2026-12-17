// Independent short period check via low-cost prefixes and pairwise ranks.
// g++ -O3 -std=c++17 short_check.cpp -o short_check
#include <algorithm>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <ctime>
#include <set>
#include <unordered_map>
#include <unordered_set>
#include <vector>
#include <string>
using namespace std;
using u64=unsigned long long; static_assert(sizeof(u64)==8);
using Set=vector<int>;
constexpr int X=256, Y=4096, A=X*Y, L=12, M=16, R=300000;
int budget, cap, frontier[M+1], farthest, longest;
u64 seen, joins, captures, returns, sent[M+1], high;
inline void require(bool q,const char *why){if(!q){fprintf(stderr,"failed %s\n",why);exit(2);}}
struct Fingerprint {
    size_t operator()(const Set& a)const{
        size_t u=a.size();for(auto p:a){u^=(u<<7)+(u>>3)+size_t(p)*0x6eed0e9da4d94a4fULL;}return u;
    }
};
struct Index {
    struct Anchor { int n,p; };
    vector<Anchor> slab[2*X];
    unordered_set<Set,Fingerprint> images;
    vector<const Set*> list;
} lib[L+1];
void archive(Set& painted,int k) {
    sort(painted.begin(),painted.end());
    int b=painted[0]&-int(2*X);
    for(auto &z:painted)z-=b;
    for(int i=1;i<k;i++)if(lib[i].images.count(painted))return;
    auto &s=lib[k];
    auto added=s.images.emplace(painted);
    if(!added.second)return;
    int n=s.list.size();
    s.list.push_back(&*added.first);
    for(int z:painted){
        s.slab[z%(2*X)].push_back({n,z});
        frontier[k]=max(frontier[k],z%X);
    }
}
struct Starter {
    int z, d;
    vector<pair<int,int>> cover;
    vector<int> path;
};
vector<Starter> starters[4][2*X];
u64 trials;
set<string> survivors;
struct Plane {
    unsigned char colour[2*A];
    int writes[R], used, support[R], size;
    Set temp;
    void prepare(int z,int d,int k) {
        Starter mark{z,d,{},{}};
        for(int n=0;n<size;n++)mark.cover.emplace_back(support[n],colour[support[n]]);
        mark.path.assign(writes,writes+used);
        starters[k][z%(2*X)].push_back(mark);
    }
    void verify(int dy){
        ++trials;
        for(int i=0;i<used;i++) {
            int zi=writes[i]>>2;
            int b=0;
            for(int j=0;j<used;j++){
                int zj=writes[j]>>2;
                int dx=zj%X-zi%X;
                if(dx<0||dx%2||(!dx&&j>=i))continue;
                if((zj/X-zi/X)*2==dx*dy)b^=1;
            }
            if((writes[i]&1)!=b)return;
        }
        ++captures;
        string w;
        for(int i=0;i<used;i++)w+=char('0'+(writes[i]&1));
        if(survivors.insert(w).second)printf("accepted length=%d dy=%d word=%s\n",used,dy,w.c_str());
    }
    void draw(int z){
        require(size<R,"support");
        require(z>8*X&&z<2*A-8*X&&z%X<X-3,"incoming ink");
        require(!colour[z],"collision");
        support[size++]=z;colour[z]=1;
    }
    void undraw(int cut){while(size>cut)colour[support[--size]]=0;}
    void returned(int k);
    void expand(const Set& g,int k);
    void run(int z,int d,int k);
} area[4];
void Plane::expand(const Set& g,int k){
    for(auto u:g)for(int w=1;k+w<=cap;w++){
        for(const auto& mark:starters[w][u%(2*X)]){
            const int shift=mark.z-u;
            for(auto [z,c]:mark.cover){colour[z]=c;support[size++]=z;}
            bool fits=true;
            for(int v:g)if(colour[shift+v]){fits=false;break;}
            if(fits){
                for(int v:g)draw(shift+v);
                used=int(mark.path.size());
                copy(mark.path.begin(),mark.path.end(),writes);
                ++high;
                run(mark.z,mark.d,k+w);
                used=0;
            }
            undraw(0);
        }
    }
}
void Plane::returned(int k) {
    if(k==budget)++returns;
    if(budget<=L ? k!=budget : k<=L||k==budget)return;
    temp.clear();
    for(int n=0;n<size;n++)if(colour[support[n]]&1)temp.push_back(support[n]);
    if(temp.empty())return;
    if(k<=L)archive(temp,k);
    else {
        ++sent[k];
        // Compute a safe translation envelope once, prior to indexing shifted sites.
        int lo=2*A,hi=0;
        for(auto u:temp){lo=min(lo,u);hi=max(hi,u);}
        require(hi-lo<A-16*X,"reserved component");
        (this+1)->expand(temp,k);
    }
}
void Plane::run(int z,int d,int k){
    int base=used, pile=size, spare=min(budget-k,L);
    while(true){
        ++seen;
        int x=z%X;
        require(z>8*X&&z<2*A-8*X&&x<X-3&&used<R,"movement");
        farthest=max(farthest,x);longest=max(longest,used);
        if(!d&&used>=104&&!(used%4)&&x==2&&abs(z/X-Y)<=2)verify(z/X-Y);
        if(used==128)break;
        if(k==budget&&budget<=3&&!colour[z])prepare(z,d,k);
        if(!colour[z]&&x<=frontier[spare]){
            for(int m=1;m<=spare;m++){
                for(auto tag:lib[m].slab[z%(2*X)]){
                    auto &g=*lib[m].list[tag.n];
                    int jump=z-tag.p;
                    require(g.front()+jump>8*X&&g.back()+jump<2*A-8*X,"indexed component");
                    bool fits=true;
                    for(int u:g)if(colour[u+jump]){fits=false;break;}
                    if(!fits)continue;
                    int top=size;
                    for(int u:g)draw(u+jump);
                    ++joins;
                    run(z,d,k+m);
                    undraw(top);
                }
            }
        }
        int old=colour[z];
        if(!old){require(size<R,"walk support");support[size++]=z;}
        writes[used++]=4*z+old;
        colour[z]=2+!(old&1);
        
        d=(d+((old&1)?3:1))%4;
        if(!x&&d==2){if(used<128)returned(k);break;}
        z+=d==0?1:d==1?-X:d==2?-1:X;
    }

    while(used>base){
        int w=writes[--used];
        colour[w>>2]=w&3;
    }
    size=pile;
}
int main(int argc,char **argv){
    if(argc!=2)return 1;
    cap=atoi(argv[1]);
    require(cap>=1&&cap<=M,"cap");
    frontier[0]=-1;
    for(budget=1;budget<=cap;budget++){
        if(budget>L)budget=cap;
        seen=joins=captures=returns=high=trials=0;farthest=longest=0;
        frontier[budget]=frontier[budget-1];
        area[0].run(A,0,1);
        if(budget>L)for(int k=L+1;k<budget;k++)printf("  feed %d %llu\n",k,sent[k]);
        printf("check=%llu words=%zu ",trials,survivors.size());printf("k=%d nodes=%llu merge=%llu feeds=%llu exits=%llu terminal=%llu x=%d t=%d archive=%zu sec=%.3f\n",budget,seen,joins,high,returns,captures,farthest,longest,budget<=L?lib[budget].list.size():0,clock()*1./CLOCKS_PER_SEC);
        fflush(stdout);
    }
}
