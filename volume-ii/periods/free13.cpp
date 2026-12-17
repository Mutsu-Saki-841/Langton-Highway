// Free admissions. The highest level has only three first-contact patterns.
// Compile g++ -O3 -std=c++17 free13.cpp -o free13
// Example ./free13 13 H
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
#ifndef KEEP
#define KEEP 9
#endif
#ifndef CACHE_LEVEL
#define CACHE_LEVEL 14
#endif
#ifndef RING_BITS
#define RING_BITS 28
#endif
constexpr int X=256, Y=4096, A=X*Y, L=KEEP, M=14, R=300000;
constexpr int ENTRY=0, BLACK=1, PLANES=56;
int limit,deep;u64 zeroes,cycles;
int axis, budget, cap, frontier[M+1], farthest, longest;
u64 seen, joins, captures, returns, sent[M+1], high, blocked, paid;
inline void require(bool q,const char *why){if(!q){fprintf(stderr,"failed %s\n",why);exit(2);}}
struct Fingerprint {
    size_t operator()(const Set& a)const{
        size_t u=a.size();for(auto p:a){u^=(u<<7)+(u>>3)+size_t(p)*0x6eed0e9da4d94a4fULL;}return u;
    }
};
unordered_set<Set,Fingerprint> smallest;
struct Index {
    struct Anchor { int n,p; };
    vector<Anchor> slab[2*X];
    vector<const Set*> list;
} lib[L+1];
void archive(Set& painted,int k) {
    sort(painted.begin(),painted.end());
    int b=painted[0]&-int(2*X);
    for(auto &z:painted)z-=b;
    auto &s=lib[k];
    auto added=smallest.emplace(painted);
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
// In this bounded cache a fingerprint is a bucket index, never a proof of equality.
// A hit needs a complete membership check in the actual plane before any pruning.
constexpr u64 CAP=u64(1)<<RING_BITS, SLOTS=CAP>>5;
struct Cached {u64 pos; uint32_t key; uint16_t count,cost;};
Cached slots[SLOTS]; uint16_t ringBuffer[CAP]; u64 tail,matched[M+1];
uint32_t finger(const Set& set, int origin){
    uint32_t x=0;
    for(int u:set){uint32_t r=uint32_t(u-origin)*0x9e3779b1u; r^=r>>16; x+=r*0x85ebca6bu;}
    x^=x>>17; x*=0x27d4eb2du;return x^(x>>15);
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
    void last(const Set& g,int k);
    int reserveRight, head[2*X]; vector<int> links;
    void run(int z,int d,int k,u64 a=0,u64 b=0,const Set* waiting=nullptr);
    int anchor;
    bool required(int u) const{
        return (colour[u]&1)!=0;
    }
} area[PLANES];
// Called only from the next lower Plane, whose complete black set is g.
// With no budget left, a previously uncontacted group can be contacted only
// at a vertical x=0 cell (H charged), or at a horizontal x=0 or x=1
// one of the two sites visited from a free domino in the V-charged case.
void Plane::last(const Set& g,int k){
    require(this>area&&!size&&!used,"last initial");
    auto black=[&](int z){return (this-1)->colour[z]&1;};
    auto lay=[&](){
        if(!size)for(int u:g){support[size++]=u;colour[u]=1;}
    };
    for(int p:g){
        int u=p%(2*X);
        if(!axis){
            if(u!=X||black(p+X))continue;
            lay();++high;run(p+X,0,k);
        }else{
            if(!u){
                if(black(p+X))continue;
                lay();++high;run(p,0,k);
                continue;
            }
            if(u!=1&&u!=X+1)continue;
            int z=(u==1?p-1:p-X-1);
            if(black(z)||black(z-X)||black(z+X))continue;
            if(u==1&&black(z+X+1))continue;
            lay();int before=size;draw(z);draw(z-X);
            ++high;run(z,0,k);undraw(before);
        }
    }
    undraw(0);
}
void Plane::launch(const Set& g,int k){
    require(k>0&&k<=budget,"launch");
    reserveRight=-1;
    links.resize(g.size());
    for(int u:g){reserveRight=max(reserveRight,u%X);head[u%(2*X)]=-1;}
    for(int n=int(g.size())-1;n>=0;n--){int u=g[n]%(2*X); links[n]=head[u];head[u]=n;}
    run(A,0,k+ENTRY,0,0,&g);
    for(int u:g)head[u%(2*X)]=-1;
}
void Plane::returned(int k) {
    if(k==budget)++returns;
    if(budget<=L ? k!=budget : k<=L)return;
    temp.clear();
    for(int n=0;n<size;n++)if(required(support[n]))temp.push_back(support[n]);
    if(temp.empty())return;
    if(!k){
        // The only nonempty group reachable without black-read expense
        // is the compulsory isolated vertical domino. Do not extend lib[0].
        sort(temp.begin(),temp.end());
        int b=temp[0]&-int(2*X);
        require(temp.size()==2 && temp[0]-b==X && temp[1]-b==2*X,"zero closure");
    }
    else if(k<=L)archive(temp,k);
    else {
        ++sent[k];
        // Compute a safe translation envelope once, prior to indexing shifted sites.
        int lo=2*A,hi=0;
        for(auto u:temp){lo=min(lo,u);hi=max(hi,u);}
        require(hi-lo<A-16*X,"reserved component");
        const int base=lo&-int(2*X);
        anchor=base;
        int depth=this-area;
        // A return to an identical active component needs no second frame.
        // All children at this cost fit the older frame's allowance.
        for(int j=0;j<depth;++j)if(area[j].temp.size()==temp.size()){
            bool same=true;
            int jump=base-area[j].anchor;
            for(int y:area[j].temp){
                int u=y+jump;
                if(u>=2*A-X||u<=X||!required(u)){same=false;break;}
            }
            if(same){++cycles;return;}
        }
        require(depth+1<PLANES,"depth");
        deep=max(deep,depth+1);
        const bool cache=k<=CACHE_LEVEL && hi-base<65536 && temp.size()<65536;
        uint32_t hash=0;
        if(cache){
            hash=finger(temp,base);
            auto hit=slots[hash&(SLOTS-1)];
            if(hit.count==temp.size()&&hit.cost<=k&&hit.key==hash&&tail-hit.pos<=CAP){
                bool same=true;
                for(unsigned j=0;j<hit.count;j++){
                    int u=base+ringBuffer[(hit.pos+j)&(CAP-1)];
                    if(u>=2*A-X||u<=X||!required(u)){same=false;break;}
                }
                if(same){++matched[k];return;}
            }
        }
        if(k==budget)(this+1)->last(temp,k);
        else (this+1)->launch(temp,k);
        if(cache){
            require(tail<=UINT64_MAX-temp.size(),"cache pointer");
            slots[hash&(SLOTS-1)]={tail,hash,uint16_t(temp.size()),uint16_t(k)};
            for(int u:temp)ringBuffer[(tail++)&(CAP-1)]=uint16_t(u-base);
        }
    }
}
void Plane::run(int z,int d,int k,u64 a,u64 b,const Set* waiting){
    int base=used, pile=size, spare=min(budget-k,limit);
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
        // First contact with an old component forces a black read now.
        // Do not copy or even index a component if this read cannot be paid.
        const int extra=(!x&&(d&1)==axis)?BLACK:0;
        // Match the reserved large component exactly at its first contact.
        // Its price was paid before launch. It is never silently archived.
        if(waiting && !colour[z] && x<=reserveRight && k+extra<=budget){
            const Set& g=*waiting;
            for(int a0=head[z%(2*X)];a0>=0;a0=links[a0]){
                int p=g[a0];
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
        if(k==budget){
            if(!x&&!extra&&!colour[z]){
                int y=z+((z/X)&1?X:-X);
                if(!colour[y]){
                    int top=size;draw(z);draw(y);++joins;
                    run(z,d,k,a,b,waiting);
                    undraw(top);
                }
            }
        }
        else if(!colour[z]&&x<=frontier[spare]){
            for(int m=ENTRY;m<=min(spare,budget-k-extra);m++){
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
            spare=min(budget-k,limit);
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
    if((argc!=3&&argc!=4) || (argv[2][0]!='H' && argv[2][0]!='V') || argv[2][1]!=0)return 1;
    require(KEEP*2>=M && KEEP<=M && RING_BITS>=16 && RING_BITS<=29,"configuration");
    for(auto &layer:area)fill(layer.head,layer.head+2*X,-1);
    axis=argv[2][0]=='V';
    printf("free admission, x=0 black read, incoming %s, keep=%d\n",argv[2],L);
    cap=atoi(argv[1]);
    require(cap>=ENTRY&&cap<=M,"cap");sample();
    fill(frontier,frontier+M+1,-1);
    Set freePair{X,2*X};
    archive(freePair,0);
    for(budget=0;budget<=cap;budget++){
        if(budget>L)budget=cap;
        seen=joins=captures=returns=high=blocked=paid=0;farthest=longest=0;
        if(budget)frontier[budget]=frontier[budget-1];
        limit = budget<=L?max(budget-1,0):L;
        cycles=zeroes=0;deep=0;
        area[0].run(A,0,ENTRY);
        if(0<budget && budget<=L){
            // A same-cost component can only meet zero-cost components.
            // Process the newly discovered canonical sets to closure.
            for(size_t j=0;j<lib[budget].list.size();j++){
                if(lib[budget].list.size()>3000000){fprintf(stderr,"large library\n");return 2;}
                area[0].launch(*lib[budget].list[j],budget);
                ++zeroes;
            }
        }
        if(budget>L)for(int k=L+1;k<=budget;k++)printf("  feed %d %llu hits=%llu\n",k,sent[k],matched[k]);
        printf("k=%d closure=%llu depth=%d cycles=%llu nodes=%llu merge=%llu feeds=%llu exits=%llu terminal=%llu paid=%llu blocked=%llu x=%d t=%d archive=%zu sec=%.3f\n",budget,zeroes,deep,cycles,seen,joins,high,returns,captures,paid,blocked,farthest,longest,budget<=L?lib[budget].list.size():0,clock()*1./CLOCKS_PER_SEC);
        if(argc==4 && budget<=L){
            for(const Set *p:lib[budget].list){
                printf("G %d",budget);
                for(int z:*p)printf(" %d",z);
                putchar('\n');
            }
        }
        fflush(stdout);
    }
}
