// All third contacts strictly below B on the isolated two-contact parents.
// c++ -O3 -std=c++17 points.cpp -o points
// usage: points d0.bin start end stride [digest-detail]
#include "common.h"
#ifdef INVENTORY
#include "../spectrum/census.h"
#endif
namespace {
using namespace ant;
#ifndef LANES
#define LANES 3
#endif
constexpr int step=32, MAXN=800000;
constexpr int N=LANES;
static_assert(N>0 && MAXN%step==0);
struct Check{
    unsigned key;
    std::vector<int> seeds,white,rays;
    int dh;
};
Check probe[8][4]; // phase, incoming direction
int lut[256];
void prepare(){
    std::fill(lut,lut+256,-1);
    for(int j=0;j<8;j++)for(int h=0;h<4;h++){
        auto& q=probe[j][h];int a=h,y=0;
        q.key=0;
        for(int i=72;i<104;i++)q.key=q.key*2+W[(i+j)%104]-'0';
        std::map<int,int> head,next;
        for(int i=0;i<104;i++){
            int b=W[(j+i)%104]-'0';
            if(head.count(y)) need(next[y]==b,"table");
            else head[y]=b;
            next[y]=1-b;
            a=(a+1+2*b)&3;
            y+=move[a];
        }
        q.dh=y;
        need(a==h&&head.size()==40,"word");
        need(std::abs(X(O+y))==2 && std::abs(Y(O+y))==2,"displacement");
        // The 22 end points to the right of a maximal consecutive
        // orbit interval.  Check the nesting of the 40 positions as well.
        for(auto [p,b]:head){
            if(b)q.seeds.push_back(p);
            else q.white.push_back(p);
            if(!head.count(p+y))q.rays.push_back(p+y);
            need(std::abs(std::abs(y)-WID*2)==2,"unit diagonal");
            need(inside(O+p,R-12),"small offsets");
            if(!head.count(p+y))
                for(int j=2;j<=12;j++)need(!head.count(p+j*y),"consecutive front");
            int bit=b;
            for(int k=1;k<=14;k++){
                int init=head.count(p+k*y)?head.at(p+k*y):0;
                for(int t=k;t>0;t--)if(head.count(p+t*y))init^=head[p+t*y]^next[p+t*y];
                need(init==bit,"white start mismatch");
            }
        }
        need(q.rays.size()==22&&std::abs(y/WID)>=1,"rays");
        int byte=q.key&255;
        if(lut[byte]!=-1&&lut[byte]!=j)lut[byte]=8;else lut[byte]=j;
    }
}

Pilot pilot;
U work=0,cases=0,unfinished=0,pre=0;
int worst=0,at=-1,where=-1,wz=0,wlen=0;
struct Slot{
    int head=0,at=0,loc=0,t=0;
    int z=0,v=0;
    int* trail=nullptr;
    signed char* c=nullptr;
};
#ifdef ROLL32
#ifndef DIRECT_LANES
#error "ROLL32 requires DIRECT_LANES"
#endif
constexpr int pad=66*WID;
#else
constexpr int pad=0;
#endif
alignas(64) signed char ink[N][COUNT+pad];
alignas(64) int history[N][MAXN+step];
int pilotRadius;
int next_job=0;
inline bool check(Slot &s,unsigned bits){
    int j=lut[bits&255];
    if(j<0)return false;
    if(j==8)for(j=0;j<8&&probe[j][0].key!=bits;j++){}
    if(j==8||probe[j][0].key!=bits)return false;
    int h=s.v&2;
    const Check& q=probe[j][h];
    int p=s.z;
    if(!inside(p,32))return false;
    for(int k:q.seeds)if(!s.c[p+k])return false;
    for(int k:q.white)if(s.c[p+k])return false;
    // Check every further first arrival whose address is representable.
    // Use the exact envelope in both coordinates, including the pilot.
    int r=std::max({std::abs(X(p))+32,std::abs(Y(p))+32,pilotRadius});
    for(int k=0;k<s.t;k+=step)
        r=std::max({r,std::abs(X(s.trail[k]))+step,std::abs(Y(s.trail[k]))+step});
    r=std::min(R,r);
    for(int k:q.rays){
        int y=p+k;
        while(std::abs(X(y))<=r&&std::abs(Y(y))<=r){
            if(s.c[y])return false;
            if(!inside(y,2))break; // from a 32-cell margin, outward only
            y+=q.dh;
        }
    }
    return true;
}
void put(Slot& s,const Input& par){
    if(next_job>=(int)pilot.near.size()){
        s.at=-1;s.z=O;s.v=0;s.t=0;
        return;
    }
    int t=s.at=pilot.near[next_job++];
    need(t>=s.head,"order");
    while(s.head<t)s.c[pilot.z[s.head++]]^=-1;
    s.loc=s.z=pilot.z[t];s.t=0;
    need(!s.c[s.z]&&t>pilot.second,"fresh");
    int h=pilot.h[t];
    s.c[s.z]=-1;
    if(h&1){ // first, turn left on the added black
        s.trail[s.t++]=s.z;s.c[s.z]=0;
        h=(h+3)&3;s.z+=move[h];
    }
    s.v=-(h>>1);
    (void)par;
}
void finish(Slot& s,bool ok,const Input& par){
    cases++;work+=s.t;
#ifdef INVENTORY
#ifdef SMALLR
    shortword::context(s);
#endif
    if(ok)ledger::one(s.at+s.t,par.p,par.q,s.loc);
#endif
    if(!ok){
        ++unfinished;
        std::printf("U %d %d %d %d %d %d %d %d %d\n",group,s.at,X(par.p),Y(par.p),X(par.q),Y(par.q),
                    X(s.loc),Y(s.loc),s.t);
        std::fflush(stdout);
    }else if(s.t+s.at>worst){
        worst=s.t+s.at;at=group;where=s.at;wz=s.loc;wlen=s.t;
    }
    // Commutative digest: a different number of lanes gives the same set.
    digest+=((U(uint32_t(group*57u+s.at))*1000003+unsigned(s.loc))*1000033+unsigned(s.t))*0x9e3779b97f4a7c15ull;
    for(int k=0;k<s.t;k++)s.c[s.trail[k]]^=-1;
    s.c[s.loc]^=-1;
    put(s,par);
}

template<int S> inline void play(Slot* a,unsigned* bits){
    constexpr int dir=S%4==0?1:S%4==1?-WID:S%4==2?-1:WID;
    #pragma GCC unroll 16
    for(int i=0;i<N;i++){
        auto& x=a[i];
        int p=x.z;
        int b=x.c[p];
        x.c[p]=static_cast<signed char>(~b);
        x.trail[x.t+S]=p;
        x.v^=b;bits[i]=bits[i]*2u-(unsigned)b;
        x.z+=dir+(x.v&(-2*dir));
    }
    if constexpr(S%4!=3)play<S+1>(a,bits);
}
#ifdef DIRECT_LANES
#ifdef ROLL32
#include "packed.h"
#else
#include "direct.h"
#endif
#endif
[[maybe_unused]] void run(Input s){
    pilot.run(s);
#ifdef SMALLR
    shortword::parent(pilot);
#endif
    pre+=pilot.n;
    int r=0;
    for(int i=0;i<pilot.n;i++)r=std::max({r,std::abs(X(pilot.z[i])),std::abs(Y(pilot.z[i]))});
    pilotRadius=r;
    next_job=0;
    Slot a[N]{};
    int remaining=int(pilot.near.size());
    for(int i=0;i<N;i++){
        a[i].c=ink[i];a[i].trail=history[i];
        ink[i][s.p]=ink[i][s.q]=-1;
        put(a[i],s);
    }
    while(remaining){
        for(auto& x:a)while(x.at>=0&&(!inside(x.z,step+1)||x.t+step>MAXN)){
            finish(x,false,s);--remaining;
        }
        if(!remaining)break;
        unsigned bits[N]={};
#ifdef DIRECT_LANES
        block(a,bits);
#else
        for(int j=0;j<step;j+=4){
            play<0>(a,bits);
            for(auto& x:a)x.t+=4;
        }
#endif
        for(int i=0;i<N;i++){
            Slot& x=a[i];
            if(x.at<0){
                // Temporary dummy turns, never read by another lane.
#ifndef ROLL32
                for(int j=0;j<step;j++)x.c[x.trail[j]]^=-1;
#endif
                x.t=0;x.z=O;x.v=0;
            }else if(check(x,bits[i])){
                finish(x,true,s);--remaining;
            }
        }
    }
    need(next_job==int(pilot.near.size()),"all points visited");
    for(auto& x:a){
        need(x.at<0,"lane");
        for(int i=0;i<x.head;i++)x.c[pilot.z[i]]=0;
        x.c[s.p]=x.c[s.q]=0;
    }
}
}
#ifndef INCLUDED_AS_LANE_LIB
int main(int argc,char**argv){
    if(argc<5||argc>6)return 2;
    prepare();
    FILE*f=std::fopen(argv[1],"rb");
    int first=std::atoi(argv[2]),last=std::atoi(argv[3]),stride=std::atoi(argv[4]);
    need(f&&0<=first&&first<last&&last<=2274567&&stride>0,"input");
    int n=0;
    for(group=first;group<last;group+=stride){
        need(!std::fseek(f,20*group,SEEK_SET),"file seek");
        Input s=read(f,0);run(s);n++;
        if(argc==6){
            for(auto& w:ink)for(int i=0;i<COUNT;i++)need(!w[i],"clean");
            std::printf("D %d %d %d %d %llu %llu\n",group,pilot.second,pilot.n,int(pilot.near.size()),work,digest);
        }
    }
    std::fclose(f);
#ifdef INVENTORY
    ledger::stat();
#endif
    std::printf("points %d %d %d rows=%d cases=%llu pre=%llu work=%llu unresolved=%llu worst=%d at=%d,%d,%d,%d,%d hash=%llu\n",
        first,last,stride,n,cases,pre,work,unfinished,worst,at,where,X(wz),Y(wz),wlen,digest);
}
#endif
