// One free gap on all fixed-pair far children (mode 0) and all
// off-slab near children of pair rays (mode 1).
#define INCLUDED_AS_LANE_LIB
#include "points.cpp"
#ifdef EDGE16
#include "edge16.h"
#endif

namespace {
constexpr int levels=2*R+4;
constexpr int LAST=64;
int dim,degree,nopen;
U roots=0,inspected=0,checks=0,across=0;
U hist[LAST+1];
bool good[1<<21];
// A certificate uses a complete chronological list across each of
// two individual cuts, including crossings in both directions.
struct Node{int edge,prev,t;};
int maxSlope=0,atG=0,atI=0,maxT=0;
struct Tape{int pos[levels];};
Node pool[HIGH+MAXN+400000];
Tape prelay[N],aux;
int which[COUNT];
struct Candidate{int z,t,mask;bool active;};
std::vector<Candidate> all;
std::vector<int> sorted;
void language(){
    for(int i=0;i<104;i++){
        int v=0;
        for(int j=0;j<21;j++)v=v*2+W[(i+j)%104]-'0';
        good[v]=true;
    }
}
void clear(Input s){
    for(int j=0;j<s.dim;j++){
        auto g=s.g[j];
        for(int z:{s.p,s.q}){
            int v=proj(z,g.a)-g.c;
            need(v>=14||v<=-11,"site margin");
        }
    }
    unsigned v=0;
    for(int i=0;i<pilot.n;i++){
        v=((v<<1)+(pilot.w[i]-'0'))&((1u<<21)-1);
        if(i>=20&&!good[v]){
            for(int j=0;j<s.dim;j++){
                auto g=s.g[j];
                int r=proj(pilot.z[i-18],g.a)-g.c;
                need(r<=-11||r>=14,"parent is not clear");
            }
        }
    }
    need(pilot.root+104==pilot.n&&pilot.root>104,"terminal suffix");
}
bool same(int l,int u,int dx){
    while(l&&u){
        if(pool[l].edge+dx!=pool[u].edge)return false;
        l=pool[l].prev;u=pool[u].prev;
    }
    return !l&&!u;
}
inline int label(int p,int q){
    return (p<<2)+((q>p?2:0)|(std::abs(q-p)>1));
}
inline int border(int p,int q,int h,int a){
    // Directed step in the (x,y) plane. h is its projected starting point.
    int d=q-p;
    return h+((d==1 || d==(std::abs(a)==1?WID:-WID))==(a>0));
}
inline void event(int l,int r,int a,int& n,int p,int q,int moment){
    int k=border(p,q,proj(p,a),a);
    if(k>=l&&k<=r){
        pool[++n]={label(p,q),aux.pos[k],moment};
        aux.pos[k]=n;
    }
}
int test(const Slot &s,const Tape& earlier,Input u,int a,int m,unsigned bits){
    int l=1,r=levels;
    for(int j=0;j<3;j++){
        int t=proj(j==0?u.p:j==1?u.q:s.loc,a);
        if(m>>j&1)r=std::min(r,t);
        else l=std::max(l,t+1);
    }
    need(l<=r&&r<levels,"gap");
    if(l+4>r)return 0;
    ++checks;
    int g=lut[bits&255];
    if(g==8)for(g=0;g<8&&probe[g][0].key!=bits;g++){}
    need(g>=0&&g<8,"phase");
    std::memcpy(aux.pos+l,earlier.pos+l,(r-l+1)*sizeof(int));
    int n=pilot.n;
#ifdef EDGE16
    need(s.t<=MAXN,"endpoint");
    s.trail[s.t]=s.z;
    strip16::scan(s.trail,s.t,a,l,r,[&](int j,int k){
        pool[++n]={label(s.trail[j-1],s.trail[j]),aux.pos[k],s.at+j};
        aux.pos[k]=n;
    });
#else
    for(int i=0;i<s.t;i+=16){
        int h=proj(s.trail[i],a);
        if(h+16<l||h-16>r)continue;
        int stop=std::min(i+16,s.t);
        for(int j=i;j<stop;j++){
            int p=s.trail[j],q=j+1<s.t?s.trail[j+1]:s.z;
            int k=border(p,q,h,a);
            h=2*k-h-1;
            if(k>=l&&k<=r){
                pool[++n]={label(p,q),aux.pos[k],s.at+j+1};
                aux.pos[k]=n;
            }
        }
    }
#endif
    // The certified infinite continuation must not cross either line
    // after the final recorded period.
    int h=s.v&2,y=s.z,dy=proj(O+probe[g][h].dh,a);
    int mn=proj(y,a),mx=mn,cut=s.at+s.t;
#ifdef INVENTORY
    static std::vector<int> tail;
    tail.clear();tail.push_back(s.z);
#endif
    if(dy==0){ // transverse period
        for(int i=0;i<104;i++){
            h=(h+1+2*(W[(i+g)%104]-'0'))&3;y+=move[h];
            mn=std::min(mn,proj(y,a));mx=std::max(mx,proj(y,a));
        }
    }else{
        while((dy>0?proj(y,a)-12<r:proj(y,a)+12>=l)){
            if(!inside(y,16)||n+105>=int(std::size(pool)))return 0;
            for(int i=0;i<104;i++){
                h=(h+1+2*(W[(i+g)%104]-'0'))&3;
                int q=y+move[h];event(l,r,a,n,y,q,++cut);y=q;
#ifdef INVENTORY
                tail.push_back(q);
#endif
            }
        }
        mn=dy>0?r:-levels;mx=dy<0?l-1:levels;
    }
    int dz=4*inc(a);
    for(int b=l;b+4<=r;b++)if(b+4<=mn||b>mx){
        if(same(aux.pos[b],aux.pos[b+4],dz)){
            long long cost=0;
            int v=aux.pos[b],w=aux.pos[b+4];
            while(v){
                int side=proj(pool[v].edge>>2,a);
                need(side==b||side==b-1,"exposure side");
                cost+=(side<b?1:-1)*(pool[w].t-pool[v].t);
#ifdef INVENTORY
                ledger::ledger.pair(pool[v].t,pool[w].t);
#endif
                v=pool[v].prev;w=pool[w].prev;
            }
            need(!w && 0<=cost && cost<=cut,"exposure");
#ifdef INVENTORY
            ledger::ledger.begin(cut);
            ledger::ledger.seal(int(cost),[&](int t){
                if(t<s.at)return pilot.z[t];
                if(t<s.at+s.t)return s.trail[t-s.at];
                need(t<=cut,"observation time");
                return tail[t-s.at-s.t];
            });
            int sites[]={u.p,u.q,s.loc};
            ledger::Slab gap{a,m,a>0?b:-b-3,int(cost)};
            ledger::ledger.end(cut,1,-1,sites,&gap);
#endif
            if(cost%104)std::printf("F %d %d %d %d %d %d %d %d %d %d %d %d\n",
                    group,s.at,a,m,X(u.p),Y(u.p),X(u.q),Y(u.q),X(s.loc),Y(s.loc),b,int(cost));
            if(cost>maxSlope){maxSlope=int(cost);atG=group;atI=s.at;}
            maxT=std::max(maxT,cut);
            return b;
        }
    }
    return 0;
}


int cur[N];
int baseA=0;
bool tryGap(int j){return j<=1||j==3||j==6||j==10||j==15||j==21||j==30||j==42||j==LAST;}
void assign(int lane,Slot& s){
    if(next_job>=(int)sorted.size()){s.at=-1;s.t=s.v=0;s.z=O;return;}
    cur[lane]=sorted[next_job++];
    auto& k=all[cur[lane]];
    int t=s.at=k.t;
    need(t>=s.head&&t>pilot.second&&t<pilot.n,"prefix length");
    int a=baseA;
    auto& tape=prelay[lane];
    while(s.head<t){
        int j=s.head++,p=pilot.z[j],q=pilot.z[j+1];
        s.c[p]^=-1;
        if(tryGap(degree)){
            int v=border(p,q,proj(p,a),a);
            if(v>0){
                pool[j+1]={label(p,q),tape.pos[v],j+1};
                tape.pos[v]=j+1;
            }
        }
    }
    s.loc=s.z=pilot.z[t];s.t=0;
    need(!s.c[s.z]&&k.z+((k.mask&4)?degree*inc(a):0)==s.z,"target");
    int h=pilot.h[t];
    s.c[s.z]=-1;
    if(h&1){
        s.trail[s.t++]=s.z;s.c[s.z]=0;
        h=(h+3)&3;s.z+=move[h];
    }
    s.v=-(h>>1);
}
void complete(int lane,Slot& s,Input orig,Input actual,bool valid,unsigned bits){
    cases++;work+=s.t;
    int no=cur[lane];auto& k=all[no];
    if(valid&&s.t+s.at>worst){
        worst=s.t+s.at;at=group;where=s.at;wz=s.loc;wlen=s.t;
    }
    int b=0;
#ifdef SMALLR
    shortword::context(s);
#endif
    if(valid&&tryGap(degree))b=test(s,prelay[lane],actual,baseA,k.mask,bits);
#ifdef INVENTORY
    if(valid&&!b&&degree<LAST)ledger::one(s.at+s.t,actual.p,actual.q,s.loc);
#endif
    if(!valid || (degree==LAST && !b)){
        ++unfinished;
        // This entire ray starting at the indicated increment is deferred.
        std::printf("U %d %d %d %d %d %d %d %d %d %d %d %d\n",group,no,degree,baseA,k.mask,
                    X(orig.p),Y(orig.p),X(orig.q),Y(orig.q),X(k.z),Y(k.z),int(valid));
        std::fflush(stdout);
    }
    if(b||!valid||degree==LAST){
        --nopen;k.active=false;
        if(b){hist[degree]++;across++;}
    }
    U cell=U(uint32_t(group))*1000037u+unsigned(no);
    digest+=((cell*1009+degree)*1000003+b)*1000033+unsigned(s.t);
    for(int j=0;j<s.t;j++)s.c[s.trail[j]]^=-1;
    s.c[s.loc]^=-1;
    assign(lane,s);
}
#ifdef OUTER_PREFIX
// For a fixed parent, all tested third sites have the same prefix up
// to the earliest contact at degree zero. The extension appends W only.
// test() writes indices strictly above pilot.n, so that this prefix of
// the crossing lists is immutable throughout the parent.
int sharedLength=0,sharedRadius=0;
Tape sharedTape;
void enterPrefix(Input o){
    need(!dim&&!all.empty(),"outer prefix");
    sharedLength=pilot.n;sharedRadius=0;
    for(auto c:all)sharedLength=std::min(sharedLength,c.t);
    need(sharedLength>pilot.second,"contact lower bound");
    std::fill_n(sharedTape.pos,levels,0);
    for(auto &c:ink)c[o.p]=c[o.q]=-1;
    for(int j=0;j<sharedLength;j++){
        int p=pilot.z[j],q=pilot.z[j+1];
        sharedRadius=std::max({sharedRadius,std::abs(X(p)),std::abs(Y(p))});
        for(auto &c:ink)c[p]^=-1;
        int k=border(p,q,proj(p,baseA),baseA);
        if(k>0){
            pool[j+1]={label(p,q),sharedTape.pos[k],j+1};
            sharedTape.pos[k]=j+1;
        }
    }
}
void leavePrefix(Input o){
    for(auto &c:ink){
        for(int j=0;j<sharedLength;j++)c[pilot.z[j]]=0;
        c[o.p]=c[o.q]=0;
    }
    sharedLength=sharedRadius=0;
}
#else
constexpr int sharedLength=0,sharedRadius=0;
#endif
void batch(Input orig,Input u){
#ifdef SMALLR
    shortword::parent(pilot);
#endif
    int r=sharedRadius;
    for(int i=sharedLength;i<pilot.n;i++)r=std::max({r,std::abs(X(pilot.z[i])),std::abs(Y(pilot.z[i]))});
    pilotRadius=r;
    next_job=0;
    Slot a[N]{};
    int remaining=int(sorted.size());
    for(int i=0;i<N;i++){
        a[i].c=ink[i];a[i].trail=history[i];
#ifdef OUTER_PREFIX
        if(!dim){
            a[i].head=sharedLength;
            if(tryGap(degree))prelay[i]=sharedTape;
        }else
#endif
        {
            ink[i][u.p]=ink[i][u.q]=-1;
            std::fill_n(prelay[i].pos,levels,0);
        }
        assign(i,a[i]);
    }
    while(remaining){
        for(int i=0;i<N;i++)while(a[i].at>=0&&(!inside(a[i].z,step+1)||a[i].t+step>MAXN)){
            complete(i,a[i],orig,u,false,0);--remaining;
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
#ifndef ROLL32
                for(int j=0;j<step;j++)x.c[x.trail[j]]^=-1;
#endif
                x.t=0;x.z=O;x.v=0;
            }else if(check(x,bits[i])){
                complete(i,x,orig,u,true,bits[i]);--remaining;
            }
        }
    }
    need(next_job==int(sorted.size()),"assignment");
    for(auto& x:a){
        need(x.at<0,"lane");
#ifdef OUTER_PREFIX
        if(!dim){
            for(int i=sharedLength;i<x.head;i++)x.c[pilot.z[i]]^=-1;
            continue;
        }
#endif
        for(int i=0;i<x.head;i++)x.c[pilot.z[i]]=0;
        x.c[u.p]=x.c[u.q]=0;
    }
}
void pilotTasks(Input o){
    ant::index=-1;
    pilot.run(o);
    all.clear();
    if(dim){
        clear(o);
        auto g=o.g[0];baseA=g.a;
        for(int t:pilot.near){
            int u=pilot.z[t],r=proj(u,baseA)-g.c;
            if(r<0||r>=4)all.push_back({u,t,g.m|(r<0?0:4),true});
        }
    }else{
        baseA=pilot.ax;
        for(int t:pilot.far)all.push_back({pilot.z[t],t,4,true});
    }
#ifdef OUTER_PREFIX
    if(!dim)enterPrefix(o);
#endif
    nopen=int(all.size());
    roots+=nopen;inspected+=pilot.near.size();
    pre+=pilot.n;
    for(degree=0;nopen&&degree<=LAST;degree++){
        Input u=o;
        if(degree){
            int d=degree*inc(baseA);
            if(!dim){
                // One more certified tail period than at the previous step.
                need(pilot.n+104<HIGH,"pilot extension");
                for(int j=0;j<104;j++){
                    int i=pilot.n++;
                    pilot.h[i+1]=pilot.h[i+1-104];pilot.z[i+1]=pilot.z[i+1-104]+inc(baseA);
                    need(inside(pilot.z[i+1],2),"outer grid");
                }
                for(auto& v:all)v.t+=104;
                pre+=104;
            }else{
                int mask=o.g[0].m;
                if(mask&1)u.p+=d;
                if(mask&2)u.q+=d;
                need(inside(u.p,1)&&inside(u.q,1),"shift");
                pilot.run(u);pre+=pilot.n;
                int limit=pilot.B+4;
                for(auto& v:all)if(v.active){
                    int place=v.z+((v.mask&4)?d:0);
                    need(inside(place,1),"target coord");
                    limit=std::max(limit,proj(place,pilot.ax)+1);
                }
                for(int i=0;i<pilot.nf;i++)which[pilot.z[pilot.f[i]]]=pilot.f[i]+1;
                while(proj(pilot.z[pilot.n],pilot.ax)<limit){
                    need(pilot.n+104<HIGH,"pilot extension inner");
                    for(int j=0;j<104;j++){
                        int i=pilot.n++;
                        if(!which[pilot.z[i]]){pilot.f[pilot.nf++]=i;which[pilot.z[i]]=i+1;}
                        pilot.h[i+1]=pilot.h[i+1-104];pilot.z[i+1]=pilot.z[i+1-104]+inc(pilot.ax);
                        need(inside(pilot.z[i+1],2),"inner grid");
                    }
                    pre+=104;
                }
                for(auto& v:all)if(v.active){
                    int p=v.z+((v.mask&4)?d:0);
                    need(inside(p,1),"moved target");
                    v.t=which[p]-1;
                    need(v.t>pilot.second,"order or missing target");
                }
                for(int i=0;i<pilot.nf;i++)which[pilot.z[pilot.f[i]]]=0;
            }
        }
        sorted.clear();
        for(int j=0;j<int(all.size());j++)if(all[j].active)sorted.push_back(j);
        need(!sorted.empty()&&int(sorted.size())==nopen,"active");
        std::sort(sorted.begin(),sorted.end(),[](int a,int b){return all[a].t<all[b].t;});
        batch(o,u);
    }
    need(!nopen,"unprocessed ray");
#ifdef OUTER_PREFIX
    if(!dim)leavePrefix(o);
#endif
}
}
int main(int argc,char** argv){
    if(argc!=6&&argc!=7)return 2;
    language();prepare();
    FILE*f=std::fopen(argv[1],"rb");
    int first=std::atoi(argv[2]),last=std::atoi(argv[3]),stride=std::atoi(argv[4]);
    dim=std::atoi(argv[5]);
    need(f&&0<=first&&first<last&&last<=(dim?82675:2274567)&&stride>0&&(dim==1||dim==0),"input");
    int n=0;
    for(group=first;group<last;group+=stride){
        need(!std::fseek(f,20*group,SEEK_SET),"file seek");
        Input s=read(f,dim);pilotTasks(s);n++;
        if(argc==7){
            for(auto& w:ink)for(int i=0;i<COUNT;i++)need(!w[i],"clean");
            std::printf("D %d %d %llu %llu %llu\n",group,int(all.size()),cases,work,digest);
        }
    }
    std::fclose(f);
    need(across+unfinished==roots,"counts");
#ifdef INVENTORY
    ledger::stat();
#endif
    std::printf("exposure %d %d %d %d\n",maxSlope,atG,atI,maxT);
    std::printf("hist");for(auto c:hist)std::printf(" %llu",c);std::printf("\n");
    std::printf("sweep %d %d %d %d rows=%d near=%llu roots=%llu cases=%llu pre=%llu work=%llu tests=%llu closed=%llu unresolved=%llu worst=%d at=%d,%d,%d,%d,%d hash=%llu\n",
        dim,first,last,stride,n,inspected,roots,cases,pre,work,checks,across,unfinished,worst,at,where,X(wz),Y(wz),wlen,digest);
}

