// Weighted column check.  The full translated half-plane must match.
// g++ -O3 -std=c++17 coeff_seams.cpp -o coeff_seams
// ./coeff_seams 100 H    or    ./coeff_seams 100 V
// Charge 3 on entrance and 4 for each black read at x=0 on the selected incoming axis.
#include <algorithm>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <ctime>
#include <set>
#include <unordered_map>
#include <unordered_set>
#include <vector>
using namespace std;
using u64=unsigned long long; static_assert(sizeof(u64)==8);
using Set=vector<int>;
constexpr int X=256, Y=4096, A=X*Y, L=74, M=100, R=300000;
constexpr int ENTRY=3, BLACK=4;
int axis, budget, cap, frontier[M+1], farthest, longest;
u64 seen, joins, captures, returns, sent[M+1], high, blocked, paid;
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
struct Phase {
    u64 a,b;
    int shift;
};
vector<Phase> phases;
void sample(){
    // The homogeneous trajectory determines the standard cyclic word. No file input.
    unordered_set<int> ink; vector<int> bits;
    int z=0,h=1;
    for(int i=0;i<12000;i++){
        int b=ink.erase(z);if(!b)ink.insert(z);
        bits.push_back(b);
        h=(h+(b?3:1))%4;
        z+=h==0?1:h==1?-65536:h==2?-1:65536;
    }
    for(int i=9977;i+104<12000;i++)require(bits[i]==bits[i+104],"sample");
    for(int j=0;j<104;j++){
        int x=0,y=0,d=0,minimum=0;
        u64 aa=0,bb=0;
        for(int i=0;i<104;i++){
            int b=bits[9977+j+i];
            aa=(aa<<1)|(bb>>63);bb=(bb<<1)|b;
            d=(d+(b?3:1))%4;
            x+=(d==0)-(d==2);y+=(d==3)-(d==1);minimum=min(minimum,x);
        }
        if(!minimum&&x==2&&abs(y)==2&&!d)phases.push_back({aa,bb,x+X*y});
    }
    printf("standard cyclic test phases %zu\n",phases.size());
    require(!phases.empty(),"orientations");
}
struct Plane {
    unsigned char colour[2*A], odd[2*A];
    int writes[R], used, support[R], size;
    Set temp;
    bool symmetric(int left,int step) {
        for(int n=used-104;n<used;n++)odd[writes[n]>>2]^=1;
        bool ok=true;
        for(int n=0;n<size&&ok;n++){
            int z=support[n];
            if((z%X)>=left&&((colour[z]^odd[z])&1)&&!(colour[z+step]&1))ok=false;
            if((z%X)>=left+2&&(colour[z]&1)&&!((colour[z-step]^odd[z-step])&1))ok=false;
        }
        for(int n=used-104;n<used;n++)odd[writes[n]>>2]^=1;
        return ok;
    }
    void draw(int z){
        require(size<R,"support");
        require(z>8*X&&z<2*A-8*X&&z%X<X-3,"incoming ink");
        require(!colour[z],"collision");
        support[size++]=z;colour[z]=1;
    }
    void undraw(int cut){while(size>cut)colour[support[--size]]=0;}
    void returned(int k);
    void launch(const Set& g, int k);
    int reserveRight;
    void run(int z,int d,int k,u64 a=0,u64 b=0,const Set* waiting=nullptr);
} area[(M-L)/ENTRY+2];
void Plane::launch(const Set& g,int k){
    require(k>L&&k+ENTRY<=budget,"launch");
    reserveRight=-1;
    for(int u:g)reserveRight=max(reserveRight,u%X);
    run(A,0,k+ENTRY,0,0,&g);
}
void Plane::returned(int k) {
    if(k==budget)++returns;
    if(budget<=L ? k!=budget : k<=L||k+ENTRY>budget)return;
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
        (this+1)->launch(temp,k);
    }
}
void Plane::run(int z,int d,int k,u64 a,u64 b,const Set* waiting){
    int base=used, pile=size, spare=min(budget-k,L);
    while(true){
        ++seen;
        int x=z%X;
        require(z>8*X&&z<2*A-8*X&&x<X-3&&used<R,"movement");
        farthest=max(farthest,x);longest=max(longest,used);
        if(!d&&used>=104&&x>=frontier[spare]+3 && (!waiting || x>=reserveRight+3)){
            const int left=x-2;
            for(auto w:phases)if((a&((1ULL<<40)-1))==w.a&&b==w.b&&symmetric(left,w.shift)){
                if(!waiting && k==budget)++captures;
                goto undo;
            }
        }
        // Match the reserved large component exactly at its first contact.
        // Its price was paid before launch. It is never silently archived.
        if(waiting && !colour[z] && x<=reserveRight){
            const Set& g=*waiting;
            for(int p:g){
                if((z-p)%(2*X)!=0)continue;
                int jump=z-p;
                bool fits=true;
                for(int u:g){
                    require(u+jump>8*X&&u+jump<2*A-8*X,"reserved offset");
                    if(colour[u+jump]){fits=false;break;}
                }
                if(!fits)continue;
                int top=size;
                for(int u:g)draw(u+jump);
                ++high;
                run(z,d,k,a,b);
                undraw(top);
            }
        }
        if(!colour[z]&&x<=frontier[spare]){
            for(int m=ENTRY;m<=spare;m++){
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
                    run(z,d,k+m,a,b,waiting);
                    undraw(top);
                }
            }
        }
        int old=colour[z];
        if(x==0 && (old&1) && (d&1)==axis){
            if(k+BLACK>budget){++blocked;break;}
            ++paid;
            k+=BLACK;
            spare=min(budget-k,L);
        }
        if(!old){require(size<R,"walk support");support[size++]=z;}
        writes[used++]=4*z+old;
        colour[z]=2+!(old&1);
        a=(a<<1)|(b>>63);b=(b<<1)|(old&1);
        d=(d+((old&1)?3:1))%4;
        if(!x&&d==2){if(!waiting)returned(k);break;}
        z+=d==0?1:d==1?-X:d==2?-1:X;
    }
undo:
    while(used>base){
        int w=writes[--used];
        colour[w>>2]=w&3;
    }
    size=pile;
}
int main(int argc,char **argv){
    if(argc!=3 || (argv[2][0]!='H' && argv[2][0]!='V') || argv[2][1]!=0)return 1;
    axis=argv[2][0]=='V';
    printf("3*admissions + 4*x=0 black read, incoming %s, keep=%d\n",argv[2],L);
    cap=atoi(argv[1]);
    require(cap>=ENTRY&&cap<=M,"cap");sample();
    fill(frontier,frontier+M+1,-1);
    for(budget=ENTRY;budget<=cap;budget++){
        if(budget>L)budget=cap;
        seen=joins=captures=returns=high=blocked=paid=0;farthest=longest=0;
        frontier[budget]=frontier[budget-1];
        area[0].run(A,0,ENTRY);
        if(budget>L)for(int k=L+1;k<budget;k++)printf("  feed %d %llu\n",k,sent[k]);
        printf("k=%d nodes=%llu merge=%llu feeds=%llu exits=%llu terminal=%llu paid=%llu blocked=%llu x=%d t=%d archive=%zu sec=%.3f\n",budget,seen,joins,high,returns,captures,paid,blocked,farthest,longest,budget<=L?lib[budget].list.size():0,clock()*1./CLOCKS_PER_SEC);
        fflush(stdout);
    }
}
