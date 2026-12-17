// Cartesian implementation for two and three independent outward shifts.
// A proof for each sub-orthant consists of a certified standard tail, then
// a pair of matching complete edge lists for each indicated displacement.
#ifndef GRID
#define GRID 4097
#endif
#ifdef CACHE_PATH
#include <immintrin.h>
#ifdef SURFACE_AS_LIBRARY
#error CACHE_PATH must only be used by the standalone surface program
#endif
#endif
#include "common.h"
#ifdef EDGE16
#include "edge16.h"
#endif
#ifdef INVENTORY
#include "../spectrum/census.h"
int certOrder;
#endif
namespace {
using namespace ant;
constexpr int L0=2*R+4, SIZE=2*L0+1, DEFER=64;
#ifndef SURFACE_LIMIT
#define SURFACE_LIMIT 800000
#endif
constexpr int MaxTime=SURFACE_LIMIT;
struct Data{
    int z[3];
    int d;
    Gap g[3]; // a = signed axis, m = set of moved sites, c = steps already made
    void grow(int k,int times=1){
        auto &m=g[k];
        for(int i=0;i<3;i++)if(m.m>>i&1){
            int dx=(m.a>0?2:-2)*times;
            z[i]=point(X(z[i])+dx,Y(z[i])+(std::abs(m.a)==1?dx:-dx));
        }
        m.c+=times;
    }
    Data frozen(int i)const{
        Data s=*this;
        s.g[i]=s.g[--s.d];return s;
    }
};
struct Range{int a,b,low,high;}; // b is selected cut
Range G[3];
struct Tape{
    int last[SIZE],prev[MaxTime+1];
    int lo=L0,hi=-L0;
    int zmin,zmax;
    void reset(){lo=L0;hi=-L0;}
    void include(int k,int w){lo=std::min(lo,k);hi=std::max(hi,w);}
    int first(int v)const{return last[L0+v];}
} tape[2];
int t[MaxTime+1],e,terminal,idx;
unsigned char ink[COUNT],w[MaxTime+4];
bool good[1<<21];
unsigned sig;
Pilot pilot;
[[maybe_unused]] int dim;
struct Totals{
    U pre=0,inner=0,spl=0,outer=0,steps=0,bad=0,sim=0,memo=0;
    U compact[4]{},line[4]{},front[4]{},deferred[4]{};
    int top=0,pg=-1,pr=-1,z[3]{};
    void observe(Data s){
        if(e>top){
            top=e;pg=group;pr=idx;
            std::copy_n(s.z,3,z);
        }
    }
} cnt;
void emit(Data s,int why){
    std::printf("U %d %d %d %d",group,idx,why,s.d);
    for(int j:s.z)std::printf(" %d %d",X(j),Y(j));
    for(int j=0;j<s.d;j++)std::printf(" %d %d",s.g[j].a,s.g[j].m);
    std::printf("\n");
    std::fflush(stdout);cnt.bad++;cnt.deferred[s.d]++;
}
[[maybe_unused]] void prepare(){
    for(int i=0;i<104;i++){
        int v=0;
        for(int j=0;j<21;j++)v=v*2+W[(i+j)%104]-'0';
        good[v]=true;
    }
    for(int i=72;i<104;i++)sig=2*sig+W[i]-'0';
}
void parent(Input s){
    pilot.run(s);cnt.pre+=pilot.n;
    for(int j=0;j<s.dim;j++){
        auto g=s.g[j];
        for(int z:{s.p,s.q}){
            int v=proj(z,g.a)-g.c;
            need(v>=14||v<=-11,"site margin");
        }
    }
    unsigned code=0;
    for(int i=0;i<pilot.n;i++){
        code=((code<<1)+(pilot.w[i]-'0'))&((1u<<21)-1);
        if(i>=20&&!good[code])for(int j=0;j<s.dim;j++){
            auto g=s.g[j];int r=proj(pilot.z[i-18],g.a)-g.c;
            need(r<=-11||r>=14,"mark");
        }
    }
}
// A standard terminal is accepted only after three literally checked periods.
// The first point of the last period must be above everything older than
// this sequence, including all seeds.
#ifdef CACHE_PATH
// Retain a common prefix of the preceding simulation. No read of
// a changed cell, nor a test of the high-water condition, can occur
// in this prefix. Fixed-size vector search may stop one block early.
struct Trail {
    int length=0,limit=0,sites[3]{};
    U reused=0;
    int prepare(Data s){
        int n=limit&-32;
        for(int j=0;j<3;j++){
            if(s.z[j]==sites[j])continue;
            auto a=_mm256_set1_epi32(s.z[j]),b=_mm256_set1_epi32(sites[j]);
            for(int k=0;k<n;k+=8){
                auto y=_mm256_loadu_si256((const __m256i*)(t+k));
                auto c=_mm256_or_si256(_mm256_cmpeq_epi32(y,a),_mm256_cmpeq_epi32(y,b));
                if(!_mm256_testz_si256(c,c)){n=k&-32;break;}
            }
        }
        for(int j=n;j<length;j++)ink[t[j]]^=1;
        if(length)for(int x:sites)ink[x]^=1;
        for(int j=0;j<3;j++){
            sites[j]=s.z[j];ink[sites[j]]^=1;
            for(int k=0;k<j;k++)need(sites[k]!=sites[j],"collision");
        }
        limit=MaxTime;reused+=n;return n;
    }
} trail;
#endif
bool simulate(Data s){
    int p=O,h=0,limit=MaxTime;
    unsigned filter=0;
#ifdef CACHE_PATH
    e=trail.prepare(s);
    if(e){
        p=t[e];
        need(std::abs(t[e]-t[e-1])==WID,"cached heading");
        h=t[e]-t[e-1]>0?0:2;
        for(int i=e-32;i<e;i++)filter=2*filter+(w[i]-'0');
    }
#else
    for(int j:s.z){need(!ink[j],"collision");ink[j]=1;}
    e=0;
#endif
    bool ok=false;
    int best=0,next=-1;
#ifdef DIRECT_TURN
    int v=-(h>>1);
    constexpr int turn[4]={1,-WID,-1,WID};
#endif
    while(e<limit){
        if((e&31)==0&&!inside(p,33))break;
        int b=ink[p];
        t[e]=p;ink[p]^=1;w[e++]=(unsigned char)('0'+b);
        filter=2*filter+b;
#ifdef DIRECT_TURN
        // The original heading after e moves is (e + 2*#black) mod 4.
        // v is -1 if the black count is odd, 0 otherwise.
        int dir=turn[(e-1)&3];v^=-b;
        p+=dir+(v&(-2*dir));
#else
        h=(h+1+2*b)&3;p+=move[h];
#endif
        if(filter!=sig||e<312||std::memcmp(w+e-104,W,104)||
           std::memcmp(w+e-208,W,104)||std::memcmp(w+e-312,W,104))continue;
#ifdef DIRECT_TURN
        h=(e+(v&2))&3;
#endif
#ifdef CACHE_PATH
        trail.limit=std::min(trail.limit,e-1);
#endif
        terminal=axis[h];
        if(next!=e){
            best=0;
            for(int j:s.z)best=std::max(best,proj(j,terminal));
            for(int i=0;i<e-312;i++)best=std::max(best,proj(t[i],terminal));
        }
        next=e+104;
        if(proj(t[e-104],terminal)>best){ok=true;break;}
    }
    t[e]=p;
#ifdef CACHE_PATH
    trail.length=e;trail.limit=std::min(trail.limit,e);
#else
    for(int i=0;i<e;i++)ink[t[i]]=0;
    for(int j:s.z)ink[j]=0;
#endif
    cnt.steps+=e;cnt.sim++;
    if(ok)cnt.observe(s);
    return ok;
}

void fill(int a){
    Tape& f=tape[a-1];
    if(f.lo>f.hi)return;
    std::fill(f.last+L0+f.lo,f.last+L0+f.hi+1,0);
#ifdef EDGE16
    strip16::scan(t,e,a,f.lo,f.hi,[&](int j,int k){
        f.prev[j]=f.last[L0+k];f.last[L0+k]=j;
    });
#else
    for(int i=0;i<e;i+=16){
        int h=proj(t[i],a);
        if(h+16<f.lo||h-16>f.hi)continue;
        for(int j=i+1;j<=e&&j<=i+16;j++){
            int d=t[j]-t[j-1];
            int k=h+(d==1||d==(a==1?WID:-WID));
            h=2*k-h-1;
            if(k<f.lo||k>f.hi)continue;
            f.prev[j]=f.last[L0+k];f.last[L0+k]=j;
        }
    }
#endif
    if(a==std::abs(terminal)){
        f.zmin=terminal>0?proj(t[e],a):-L0;
        f.zmax=terminal<0?proj(t[e],a):L0;
    }else{
        f.zmin=L0;f.zmax=-L0;
        for(int j=e-104;j<e;j++){
            int x=proj(t[j],a);
            f.zmin=std::min(f.zmin,x);
            f.zmax=std::max(f.zmax,x);
        }
    }
}
// Matching along the positive normal. When required, check the two
// corresponding edges are in the very same uninterrupted x-region interval.
bool equal(int a,int b,int x=0){
    const Tape& f=tape[a-1];
    if(b+4>f.zmin&&b<=f.zmax)return false;
    int lo=f.first(b),hi=f.first(b+4),diff=inc(a);
    const Tape& other=tape[2-a];
    int p=x?other.first(x):0,q=x?other.first(x+4):0;
    // Strong separation: an x-boundary edge avoids every y slab,
    // a y-boundary edge avoids the x slab, even at both endpoints.
    if(x){
        for(int line:{p,q})for(int v=line;v;v=other.prev[v])
            for(int k:{v-1,v})if(unsigned(proj(t[k],a)-b)<4)return false;
    }
    while(lo&&hi){
        if(t[lo-1]+diff!=t[hi-1]||t[lo]+diff!=t[hi])return false;
        if(x){
            for(int k:{lo-1,lo,hi-1,hi})if(unsigned(proj(t[k],3-a)-x)<4)return false;
            int end=std::max(lo,hi);
            while(p>end)p=other.prev[p];
            while(q>end)q=other.prev[q];
            if(std::max(p,q)>=std::min(lo,hi))return false;
        }
        lo=f.prev[lo];hi=f.prev[hi];
    }
    return !lo&&!hi;
}
bool find(int j,int x=0){
    Range& f=G[j];
    for(int b=f.low;b<=f.high;b++)if(equal(f.a,b,x)){
        f.b=b;
        return true;
    }
    return false;
}
bool disjoint(int d){
    for(int i=1;i<d;i++)for(int j=0;j<i;j++)
        if(G[i].a==G[j].a)need(std::abs(G[i].b-G[j].b)>4,"separated slabs");
    return true;
}
int check(Data s){
#ifdef INVENTORY
    certOrder=-1;
#endif
    tape[0].reset();tape[1].reset();
    int cntA=0;
    for(int j=0;j<s.d;j++){
        auto g=s.g[j];
        int l=1,r=L0;
        for(int i=0;i<3;i++){
            int v=proj(s.z[i],g.a);
            if(g.m>>i&1)r=std::min(r,v);
            else l=std::max(l,v+1);
        }
        need(r<L0&&l<=r,"side order");
        if(r<l+4)return j;
        if(g.a<0){int w=1-r;r=1-l;l=w;}
        int a=std::abs(g.a);
        G[j]={a,0,l,r-4};
        tape[a-1].include(l,r);
        cntA+=a==1;
    }
    fill(1);fill(2);
    for(int j=0;j<s.d;j++)if(!find(j))return j;
    if(cntA==0||cntA==s.d){disjoint(s.d);return -1;}
    // The singleton axis goes first. In dimension two try both orders.
    for(int i=0;i<s.d;i++){
        if(s.d==3&&(G[i].a==1?cntA:s.d-cntA)!=1)continue;
        auto& f=G[i];
        for(int b=f.low;b<=f.high;b++)if(equal(f.a,b)){
            f.b=b;bool ok=true;
            for(int j=0;j<s.d&&ok;j++)if(i!=j)ok=find(j,b);
            if(ok){
#ifdef INVENTORY
                certOrder=i;
#endif
                disjoint(s.d);return -1;
            }
        }
    }
    int k=0;
    for(int j=1;j<s.d;j++)
        if(s.g[j].c<s.g[k].c)k=j;
    return k;
}
int maxSlope=0,atG=0,atI=0;
int volume(int axis,int b,int width){
    auto& r=tape[axis-1];
    int pos=r.first(b),end=r.first(b+width);long long a=0;
    while(pos&&end){
        // Positive crossing at time pos creates a high-side obligation
        // that is cancelled at the corresponding upper crossing.
        a+=proj(t[pos],axis)==b?end-pos:pos-end;
        pos=r.prev[pos];end=r.prev[end];
    }
    need(!pos&&!end&&0<=a&&a<=e,"exposure");
    return (int)a;
}
void prove(Data s,bool seen){
    cnt.front[s.d]++;
    for(;;){
        if(!seen&&!simulate(s)){emit(s,1);return;}
        if(seen)cnt.memo++;
#ifdef SMALLR
        shortword::context(w,e);
#endif
        int i=check(s);
        if(i<0){
            cnt.compact[s.d]++;
            int C=0;
            for(int j=0;j<s.d;j++)C+=volume(G[j].a,G[j].b,4);
            need(C<=e,"separation");
#ifdef INVENTORY
            ledger::Slab spec[3]{};
            ledger::ledger.begin(e);
            for(int j=0;j<s.d;j++){
                auto g=G[j];
                auto &r=tape[g.a-1];
                for(int x=r.first(g.b),w=r.first(g.b+4);x;x=r.prev[x],w=r.prev[w])
                    ledger::ledger.pair(x,w);
                int n=volume(g.a,g.b,4);
                ledger::ledger.seal(n,[](int at){need(at<=e,"read time");return t[at];});
                spec[j]={s.g[j].a,s.g[j].m,g.b,n};
            }
            ledger::ledger.end(e,s.d,certOrder,s.z,spec);
#endif
#ifdef SAVE_PASSAGES
            for(int j=0;j<s.d;j++){
                auto k=G[j];int v=volume(k.a,k.b,4);
                if(v%104){
                    std::printf("F %d %d %d %d",group,idx,s.g[j].a,s.g[j].m);
                    for(int z:s.z)std::printf(" %d %d",X(z),Y(z));
                    std::printf(" %d %d\n",s.g[j].a>0?k.b:-3-k.b,v);
                }
            }
#endif
            if(C>maxSlope){maxSlope=C;atG=group;atI=idx;}
            logint(s.d);
            for(int j=0;j<s.d;j++)logint(G[j].b);
            logint(e);return;
        }
        if(s.g[i].c>=DEFER){emit(s,2);return;}
        if(s.d>=2)prove(s.frozen(i),true);
        else{
            cnt.compact[0]++; // the representative was just certified
#ifdef INVENTORY
            ledger::one(e,s.z[0],s.z[1],s.z[2]);
#endif
        }
        cnt.line[s.d]++;s.grow(i);
        seen=false;
    }
}
[[maybe_unused]] void row(Input s){
    idx=0;parent(s);
    auto one=[&](int k,bool outer){
        int z=pilot.z[k];Data u{{s.p,s.q,z},0,{}};
        int hit=0;
        for(int j=0;j<s.dim;j++){
            Gap g=s.g[j];int v=proj(z,g.a)-g.c;
            if(0<=v&&v<4){
                need(!hit,"two bands at one grid point");
                // Choose which replica of this contact is turned black.
                u.g[u.d++]={g.a,g.m|4,0};
                u.g[u.d++]={g.a,g.m,0};
                ++hit;
            }else u.g[u.d++]={g.a,g.m|(v>=4?4:0),0};
        }
        need(hit<=1&&!(outer&&hit),"orthogonality");
        if(outer){
            u.g[u.d++]={pilot.ax,4,0};cnt.outer++;
        }else if(hit)cnt.spl++;
        else cnt.inner++;
        if(u.d>1){prove(u,false);++idx;}
    };
    for(int k:pilot.near)one(k,false);
    for(int k:pilot.far)one(k,true);
}
}
#ifndef SURFACE_AS_LIBRARY
int main(int argc,char**argv){
    if(argc!=6&&argc!=7)return 2;
    prepare();
    FILE*f=std::fopen(argv[1],"rb");
    int first=std::atoi(argv[2]),last=std::atoi(argv[3]),stride=std::atoi(argv[4]);
    dim=std::atoi(argv[5]);
    need(f&&0<=first&&first<last&&last<=(dim==1?82675:506)&&stride>0&&(dim==1||dim==2),"input");
    int n=0;
    for(group=first;group<last;group+=stride){
        need(!std::fseek(f,20*group,SEEK_SET),"file seek");
        row(read(f,dim));n++;
        if(argc==7){
            std::printf("D %d %llu %llu %llu %llu %llu %llu %llu\n",group,cnt.sim,cnt.steps,cnt.inner,cnt.spl,cnt.outer,cnt.bad,digest);std::fflush(stdout);
        }
    }
    std::fclose(f);
#ifdef CACHE_STATS
    std::fprintf(stderr,"prefix %llu of %llu steps\n",trail.reused,cnt.steps);
#endif
#ifdef INVENTORY
    ledger::stat();
#endif
    for(int i=0;i<=3;i++)std::printf("dim %d %llu %llu %llu %llu\n",i,cnt.front[i],cnt.line[i],cnt.compact[i],cnt.deferred[i]);
    std::printf("exposure %d %d %d\n",maxSlope,atG,atI);
    std::printf("surface %d %d %d %d rows=%d near=%llu slab=%llu outer=%llu pre=%llu work=%llu sims=%llu reuse=%llu unresolved=%llu worst=%d at=%d,%d",
        dim,first,last,stride,n,cnt.inner,cnt.spl,cnt.outer,cnt.pre,cnt.steps,cnt.sim,cnt.memo,cnt.bad,cnt.top,cnt.pg,cnt.pr);
    for(int j:cnt.z)std::printf(",%d,%d",X(j),Y(j));
    std::printf(" hash=%llu\n",digest);
}
#endif

