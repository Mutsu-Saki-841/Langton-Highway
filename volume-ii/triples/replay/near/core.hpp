// Independent near-class checker of all 2,275,879,588 essential points.
// The parent first contacts come from contact_check.cpp. The motion and
// continuation checks below use neither points.cpp nor its precomputed data.
namespace nearproof {
namespace {
using U32=std::uint32_t;
using Byte=std::int8_t;
constexpr int B=2160, S=2*B+1, side=S*S, zero=B*(S+1);
constexpr int strides[]={1-S,1+S,S-1,-1-S};
constexpr int time_bound=762164, max_steps=time_bound+100;
#ifndef NEAR_LANES
constexpr int lanes=4;
#else
constexpr int lanes=NEAR_LANES;
#endif
static_assert(lanes>=1 && lanes<=8 && ((-1)&7)==7);
inline int coord(Site p){
    check(std::abs(p.u)<=B && std::abs(p.v)<=B,"near site");
    return zero+p.u+S*p.v;
}
inline int u(int p){return p%S-B;}
inline int v(int p){return p/S-B;}
inline bool room(int p,int r=32){
    return std::abs(u(p))<=B-r && std::abs(v(p))<=B-r;
}
struct Demand { int i,j; Byte colour; };
struct Plan {
    int axis,sign,first_new,du,dv,low;
    std::vector<Demand> rounds[9];
    void build(int phase,int heading){
        Site z{};
        Direction d{heading==0?1:-1,heading==0?-1:1};
        auto initial=d;
        Site pos[period];
        for(int k=0;k<period;++k){
            pos[k]=z;
            d.advance(z,word[(phase+k)%period]);
        }
        check(d.du==initial.du && d.dv==initial.dv,"near cycle heading");
        du=z.u;dv=z.v;
        int a=orientation({},z);
        axis=std::abs(a);sign=a>0?1:-1;
        int high=0;low=0;
        for(auto p:pos){low=std::min(low,p.height(a));high=std::max(high,p.height(a));}
        check(low>=-9 && high<=23,"near drawdown");
        first_new=(high-low)/4;
        check(first_new<=8,"overlap count");
        std::map<std::pair<int,int>,int> colours;
        // List the required initial colour at the first visit of each
        // distinct cell in the hypothetical future. Beginning with round
        // first_new the local pattern of new cells repeats by translation.
        for(int j=0;j<=first_new;++j)for(int k=0;k<period;++k){
            int x=pos[k].u+j*du,y=pos[k].v+j*dv;
            int b=word[(phase+k)%period];
            auto it=colours.emplace(std::pair<int,int>{x,y},b);
            if(it.second){
                rounds[j].push_back({x,y,Byte(-b)});
                if(j==first_new)check(b==0,"nonwhite new-site requirement");
            }
            check(it.first->second==b,"future parity");
            it.first->second^=1;
        }
        check(rounds[first_new].size()==22,"steady advance");
    }
};
Plan tables[104][2];
int phase_after[65536];
U32 suffix[104];
bool prepared=false;
void prepare(){
    std::fill_n(phase_after,65536,-1);
    for(int phase=0;phase<104;phase++){
        U32 last=0;
        for(int i=-32;i<0;i++)last=last*2+word[(phase+104+i)%104];
        int h=int(last&65535u);
        phase_after[h]=phase_after[h]==-1?phase:-2;
        suffix[phase]=last;
        for(int j=0;j<2;j++)tables[phase][j].build(phase,2*j);
    }
    prepared=true;
}
struct Lane {
    int p,mask,root,n,tick,previous;
    int ceiling[2];
};
alignas(64) Byte ink[lanes][side];
alignas(64) int logpos[lanes][max_steps];
Byte pilot[side];
std::vector<int> prefix;
std::vector<int> face;
I roots_done=0, steps_done=0, proposals=0;
int latest=0, deepest=0, biggest=0;
// Separate step-by-step replay of the first case on every nonempty parent
// and of the particularly long tails. It starts from just three marks,
// without using any saved parent state or the lane's reversible updates.
I sampled=0,oracle_steps=0;
void sample(const Parent& p,const Root& r,const Lane& l,int i,int phase){
    check(first.empty(),"contact verifier was not reset");
    const auto& choice=tables[phase][-l.mask];
    int axis=choice.axis*choice.sign,old=0;
    for(Site x:{p.p,p.q,r.z}){
        check(!cell(x),"new sample");cell(x)=1;
        old=std::max(old,x.height(axis));
    }
    Direction d;
    Site a;
    int T=l.n+l.tick;
    for(int t=0;t<T;++t){
        old=std::max(old,a.height(axis));
        if(t>=l.tick)check(coord(a)==logpos[i][t-l.tick],"sample positions");
        int v=visit(a,t);
        if(t==r.tick)check(a==r.z && v==1,"sample third visit");
        d.advance(a,v&1);
    }
    check(coord(a)==l.p && d.du==1+2*l.mask && d.dv==-d.du,"sample endpoint");
    int j=choice.first_new;
    while(a.height(axis)+choice.low+4*j<=old)++j;
    for(int t=0;t<(j+1)*104;t++){
        int b=visit(a,T+t)&1;
        check(b==word[(t+phase)%104],"sample actual tail");
        d.advance(a,b);
    }
    clear_board();
    ++sampled;oracle_steps+=T+(j+1)*104;
}
struct Job{
    const std::vector<Root>& roots;
    int next=0,active=0;
    // Validate the parent again in the replay address convention.
    void init(const Parent& s,const End& e){
        check(roots.size()<3000000 && e.n<3000000,"parent size");
        int p=zero,h=0;
        int A=coord(s.p),C=coord(s.q);
        check(!pilot[A]&&!pilot[C],"restore pilot");
        pilot[A]=pilot[C]=-1;
        prefix.clear();face.clear();
        for(int k=0;k<e.n;k++){
            check(room(p,1),"pilot bounds");
            if(k==e.tp)check(p==A,"parent first");
            if(k==e.tq)check(p==C,"parent second");
            prefix.push_back(p);face.push_back(h);
            h=(h+(pilot[p]?3:1))&3;
            pilot[p]=Byte(~pilot[p]);p+=strides[h];
        }
        for(int z:prefix)pilot[z]=0;
        for(auto& row:ink){
            check(!row[A]&&!row[C],"seed restore");
            row[A]=row[C]=-1;
        }
    }
    void load(int i,Lane& l){
        if(next>=int(roots.size())){
            l.p=zero;l.mask=0;l.n=0;l.root=-1;
            return;
        }
        l.root=next++;
        const Root& r=roots[l.root];
        int m=r.tick;
        check(r.d==0 && l.previous<=m && m<int(prefix.size()) &&
              prefix[m]==coord(r.z),"near first read");
        for(;l.previous<m;l.previous++){
            int q=prefix[l.previous];
            ink[i][q]=Byte(~ink[i][q]);
            l.ceiling[0]=std::max(l.ceiling[0],std::abs(u(q)));
            l.ceiling[1]=std::max(l.ceiling[1],std::abs(v(q)));
        }
        int z=prefix[m],h=face[m];
        check(!ink[i][z] && room(z,1),"initial Z");
        // Consume an odd-time first read here. The cell is white after
        // that black read. At even time the main loop consumes it.
        if(h&1){
            h=(h+3)%4;
            z+=strides[h];++m;
        }else ink[i][z]=-1;
        l.n=0;l.p=z;l.tick=m;l.mask=-(h/2);
        check((m%2)==0,"phase parity");
        ++active;
    }
    void done(int i,Lane& l){
        ++roots_done;steps_done+=l.n+(l.tick-roots[l.root].tick);
        latest=std::max(latest,l.tick+l.n);
        biggest=std::max(biggest,l.n);
        for(int j=0;j<l.n;j++){
            int p=logpos[i][j];
            ink[i][p]=Byte(~ink[i][p]);
        }
        int z=prefix[roots[l.root].tick];
        check(bool(ink[i][z])==(l.tick==roots[l.root].tick),"third cell reset");
        ink[i][z]=0;--active;
        load(i,l);
    }
    void finish(const Parent& p,Lane* row){
        check(next==int(roots.size()) && active==0,"all near contacts");
        for(int i=0;i<lanes;i++){
            for(int k=0;k<row[i].previous;k++){
                int z=prefix[k];ink[i][z]=Byte(~ink[i][z]);
            }
            auto& t=ink[i];
            check(t[coord(p.p)]==-1 && t[coord(p.q)]==-1,"restore P,Q");
            t[coord(p.p)]=t[coord(p.q)]=0;
        }
    }
};
inline bool future(const Lane& l,int i,int phase){
    const auto& a=tables[phase][-l.mask];
    ++proposals;
    int x=u(l.p),y=v(l.p),h=(a.axis==1?x:y)*a.sign;
    if(h< -2098)return false;
    auto ok=[&](int j,int k){
        for(auto t:a.rounds[j]){
            int du=x+t.i+k*a.du,dv=y+t.j+k*a.dv;
            // Outside the guarded square all sites are still white.
            int b=(std::abs(du)<=B && std::abs(dv)<=B)?ink[i][zero+du+S*dv]:0;
            if(b!=t.colour)return false;
        }
        return true;
    };
    for(int j=0;j<a.first_new;j++)if(!ok(j,0))return false;
    // Prefix ceiling was computed exactly. In a 32-step subblock,
    // every point lies within 31 in either projection of the first.
    int top=l.ceiling[a.axis-1];
    for(int k=0;k<l.n;k+=32){
        int p=logpos[i][k];
        int d=a.axis==1?u(p):v(p);
        top=std::max(top,a.sign*d+31);
    }
    top=std::min(top,B);
    for(int j=a.first_new;h+a.low+4*j<=top;j++)
        if(!ok(a.first_new,j-a.first_new))return false;
    deepest=std::min(deepest,h);
    return true;
}
inline int matches(const Lane& l,int i,U32 last){
    int a=phase_after[last&65535u];
    if(a==-1)return -1;
    if(a>=0)return suffix[a]==last && future(l,i,a)?a:-1;
    for(int j=0;j<104;j++)if(suffix[j]==last)return future(l,i,j)?j:-1;
    return -1;
}
inline void batch(Lane* a,U32* w){
    // At even times the incoming direction is vertical. In diagonal
    // coordinates the next displacement is (+/-1,+/-1) with equal
    // signs. At odd times the signs are opposite. Read black reverses
    // both signs relative to the move under white.
    for(int b=0;b<32;b+=2){
        for(int i=0;i<lanes;i++){
            int p=a[i].p;int c=ink[i][p];
            logpos[i][a[i].n+b]=p;
            ink[i][p]=Byte(~c);
            w[i]=2*w[i]+U32(-c);
            a[i].mask^=c;
            a[i].p=p+1+S+(a[i].mask&(-2*(1+S)));
        }
        for(int i=0;i<lanes;i++){
            int p=a[i].p;int c=ink[i][p];
            logpos[i][a[i].n+b+1]=p;
            ink[i][p]=Byte(~c);
            w[i]=2*w[i]+U32(-c);
            a[i].mask^=~c;
            a[i].p=p+1-S+(a[i].mask&(-2*(1-S)));
        }
    }
}
} // namespace
void parent(const Parent& s,const End& e,const std::vector<Root>& roots,
            const std::map<int,std::vector<Region>>& pending){
    check(dim==0 && family==0 && pending.empty(),"unexpected near transfer");
    if(!prepared)prepare();
    Job j{roots};
    j.init(s,e);
    Lane row[lanes]{};
    for(int i=0;i<lanes;i++){
        row[i].ceiling[0]=std::max(std::abs(s.p.u),std::abs(s.q.u));
        row[i].ceiling[1]=std::max(std::abs(s.p.v),std::abs(s.q.v));
        j.load(i,row[i]);
    }
    while(j.active){
        U32 w[lanes]{};
        for(auto& l:row)check(room(l.p)&&l.n+32<=max_steps,"near step guard");
        batch(row,w);
        for(int i=0;i<lanes;i++){
            Lane& l=row[i];
            if(l.root<0){
                for(int b=0;b<32;b++){
                    int z=logpos[i][b];
                    ink[i][z]=Byte(~ink[i][z]);
                }
                l.p=zero;l.mask=0;
                continue;
            }
            l.n+=32;
            if(l.n+l.tick>time_bound){
                throw std::runtime_error("no certified tail for near root "+std::to_string(l.root));
            }
            int phase=matches(l,i,w[i]);
            if(phase>=0){
                if(l.root==0 || l.n>=280000)sample(s,roots[l.root],l,i,phase);
                j.done(i,l);
            }
        }
    }
    j.finish(s,row);
}
void report(std::ostream& o){
    o<<"roots "<<roots_done<<" points "<<roots_done<<" strips 0 deferred 0 base "<<latest
     <<" rate 0 steps "<<steps_done<<" minheight "<<deepest<<" longest "<<biggest
     <<" candidates "<<proposals<<" sampled "<<sampled<<" oracle "<<oracle_steps;
}
}
