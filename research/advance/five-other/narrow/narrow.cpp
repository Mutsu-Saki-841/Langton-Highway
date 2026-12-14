// Rising lower boundary and exact products of two half-board sets.
// C++17. Input: profile b t L split filter. See NARROW.md.
// Each A line describes a projection at a first upper arrival. A separate
// checker must verify every such line. The C line ends a single closure.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <limits>
#include <memory>
#include <set>
#include <stdexcept>
#include <string>
#include <tuple>
#include <unordered_set>
#include <utility>
#include <vector>
using namespace std;
using U=uint64_t;
using I=uint32_t;
using List=vector<I>;
using Mask=array<U,2>;
constexpr int df[]={1,1,-1,-1}, dd[]={-1,1,1,-1};
constexpr int ROWS=24, LEVELS=48, N=4*ROWS*LEVELS;
constexpr int PORTS=80, TOP=16*PORTS, SIDE=-1, BACK=-2, HIGH=-3;

void check(bool ok,const char* why){if(!ok)throw runtime_error(why);}
U mix(U x){
    x=(x^(x>>30))*0xbf58476d1ce4e5b9ULL;
    x=(x^(x>>27))*0x94d049bb133111ebULL;
    return x^(x>>31);
}

template<class T,int S> struct Arena{
    vector<unique_ptr<T[]>> pages;
    I n=0;
    T& operator[](I i){return pages[i>>S][i%(1u<<S)];}
    I add(){
        check(n<numeric_limits<I>::max(),"arena limit");
        if(n%(1u<<S)==0)pages.emplace_back(new T[1u<<S]());
        return n++;
    }
};

// Hashes are indices only. All mask and list comparisons are exact.
struct Masks{
    Arena<Mask,12> data;
    List slots;
    Masks():slots(256){data.add();}
    I find(Mask x){
        I m=I(slots.size()-1),j=I(mix(x[0]+0x9e3779b97f4a7c15ull*x[1]))&m;
        while(slots[j]&&data[slots[j]]!=x)j=(j+1)&m;
        return j;
    }
    I intern(Mask x){
        if(data.n*4ull>=slots.size()*3ull){
            check(slots.size()<(1u<<28),"mask table limit");
            slots.assign(2*slots.size(),0);
            for(I i=1;i<data.n;++i)slots[find(data[i])]=i;
        }
        I& a=slots[find(x)];
        if(!a){a=data.add();data[a]=x;}
        return a;
    }
};

struct Sets{
    struct Ref{U hash;I pos,n;};
    Arena<Ref,12> data;
    Arena<I,16> pool;
    List slots;
    Sets():slots(256){data.add();}
    bool equal(const Ref& r,const List& v){
        if(r.n!=v.size())return false;
        for(I j=0;j<r.n;++j)if(pool[r.pos+j]!=v[j])return false;
        return true;
    }
    I intern(List& v){
        check(!v.empty(),"empty product");
        sort(v.begin(),v.end());
        v.erase(unique(v.begin(),v.end()),v.end());
        if(data.n*4ull>=slots.size()*3ull){
            check(slots.size()<(1u<<28),"set table limit");
            slots.assign(2*slots.size(),0);
            for(I i=1;i<data.n;++i){
                I m=I(slots.size()-1),j=I(data[i].hash)&m;
                while(slots[j])j=(j+1)&m;
                slots[j]=i;
            }
        }
        U h=0;
        for(I x:v)h=(h+1+x)*0x9e3779b97f4a7c15ull;
        h=mix(h);
        I m=I(slots.size()-1),j=I(h)&m;
        while(slots[j]){
            Ref& r=data[slots[j]];
            if(r.hash==h&&equal(r,v))return slots[j];
            j=(j+1)&m;
        }
        check(v.size()<=numeric_limits<I>::max()-pool.n,"list arena limit");
        I id=data.add();
        data[id]={h,pool.n,I(v.size())};
        for(I x:v){I k=pool.add();pool[k]=x;}
        return slots[j]=id;
    }
    void read(I id,List& v){
        Ref& r=data[id];v.clear();v.reserve(r.n);
        for(I j=0;j<r.n;++j)v.push_back(pool[r.pos+j]);
    }
};

struct Local{
    Masks masks;
    Sets sets;
    List lower;
    vector<List> groups=vector<List>(TOP+ROWS);
    List cur,used,marks;
    I tag=0;
    bool fresh(I i){
        if(marks.size()<=i)marks.resize(i+1);
        if(marks[i]==tag)return false;
        marks[i]=tag;
        return true;
    }
};

struct Step{U bit;int part,next[2];};
struct Solver{
    string c;
    int b,t,L,split,filter,H;
    int lo[ROWS]{},num[LEVELS][ROWS]{};
    Step graph[N]{};
    I port_id[N]{},port_count=1;
    int start[PORTS]{},owner[PORTS]{};
    Local q[2];
    Mask ceiling[2]{};
    set<tuple<int,Mask,Mask>> upper;
    vector<array<I,3>> stack;
    unordered_set<U> seen;
    U products=0,lower_products=0,steps=0,epochs=1;

    int at(int f,int d,int h){return 4*(ROWS*f+d)+h;}
    I port(int v){
        I& p=port_id[v];
        if(!p){
            check(port_count<PORTS,"too many ports");
            p=port_count++;start[p]=v;owner[p]=(v/4)%ROWS>=split;
        }
        return p;
    }
    void prepare(){
        H=int(c.size())-1;
        check(H>0&&H<ROWS&&0<split&&split<=H,"lane bounds");
        check(0<=b&&b<2&&0<=t&&t<4&&0<=filter&&filter<2,"bad parameter");
        check(16+H/2<=L&&L<=LEVELS,"height bounds");
        for(int d=0;d<=H;++d){
            check(c[d]>='0'&&c[d]<='3',"bad profile");
            lo[d]=min(d,H-d);
        }
        Mask seed[2]{};
        int used[2]{};
        for(int d=0;d<=H;++d)for(int f=lo[d];f<L;++f)if((f+d+t+b)%2==0){
            int k=d>=split,m=used[k]++;
            check(m<128,"half-board too large");
            num[f][d]=m;
            U bit=U(1)<<(m%64);
            if(f>=L-16)ceiling[k][m/64]|=bit;
            if(((c[d]-'0')>>(((f+t-b-d+64)/2)%2))&1)seed[k][m/64]|=bit;
            for(int h=(f+t)%2;h<4;h+=2){
                int v=at(f,d,h),prev=d-dd[h];
                if(prev>=0&&prev<=H&&f-df[h]<lo[prev]){
                    check(h<2,"invalid entrance");
                    q[k].lower.push_back(port(v));
                }
                Step& r=graph[v];r.part=m/64;r.bit=bit;
                for(int color=0;color<2;++color){
                    int a=(h+1-2*color)&3,g=f+df[a],j=d+dd[a];
                    if(j<0||j>H)r.next[color]=SIDE;
                    else if(g<lo[j])r.next[color]=BACK;
                    else if(g==L)r.next[color]=HIGH-j;
                    else if((j>=split)!=k)r.next[color]=-100-int(port(at(g,j,a)));
                    else r.next[color]=at(g,j,a);
                }
            }
        }
        for(int k:{0,1}){
            List only{q[k].masks.intern(seed[k])};
            check(q[k].sets.intern(only)==1,"seed ID");
        }
    }

    // An upper event is fully identified for the independent replay
    // by the lane and the 16 complete levels below the arrival.
    void record(I left,I right,int d){
        vector<Mask> tops[2];
        for(int k:{0,1}){
            Local& a=q[k];
            auto r=a.sets.data[k?right:left];
            auto& v=tops[k];
            for(I j=0;j<r.n;++j){
                Mask m=a.masks.data[a.sets.pool[r.pos+j]];
                v.push_back({m[0]&ceiling[k][0],m[1]&ceiling[k][1]});
            }
            sort(v.begin(),v.end());
            v.erase(unique(v.begin(),v.end()),v.end());
        }
        for(Mask x:tops[0])for(Mask y:tops[1])upper.emplace(d,x,y);
    }
    void push(I left,I right,I code){
        if(code>=TOP){record(left,right,int(code)-TOP);return;}
        check(left<(1u<<26)&&right<(1u<<26),"state encoding");
        U key=(U(code)<<52)|(U(left)<<26)|right;
        if(seen.insert(key).second)stack.push_back({left,right,code});
    }

    // code=0 means that a new lower entry may be chosen. In this case
    // first close the local set under walks returning on this same side.
    // Otherwise propagate only the specified transfer into this side.
    I apply(int k,I id,I code){
        Local& a=q[k];
        a.sets.read(id,a.cur);
        check(++a.tag!=0,"marker overflow");
        if(!code)for(I i:a.cur)a.fresh(i);
        for(size_t j=0;j<a.cur.size();++j){
            Mask initial=a.masks.data[a.cur[j]];
            for(size_t i=0;i<(code?1:a.lower.size());++i){
                Mask z=initial;
                int v=start[code?code/16:a.lower[i]];
                int suffix=code?int(code%16):15;
                unsigned dur=0;
                do{
                    check(++dur<1000000,"unfinished local walk");
                    Step& r=graph[v];
                    U& u=z[r.part];int bit=bool(u&r.bit);u^=r.bit;
                    if(filter&&suffix==5&&!bit){v=SIDE;break;}
                    suffix=(2*suffix+bit)&15;
                    v=r.next[bit];
                }while(v>=0);
                steps+=dur;
                if(v==SIDE)continue;
                I m=a.masks.intern(z);
                if(v==BACK&&!code){
                    if(a.fresh(m))a.cur.push_back(m);
                    continue;
                }
                I key=v==BACK?0:v<=-100?I(16*(-100-v)+(filter?suffix:0)):I(TOP+HIGH-v);
                List& out=a.groups[key];
                if(out.empty())a.used.push_back(key);
                out.push_back(m);
            }
        }
        return code?0:a.sets.intern(a.cur);
    }
    void send(int k,I idle){
        Local& a=q[k];
        for(I code:a.used){
            List& v=a.groups[code];I id=a.sets.intern(v);
            if(k)push(idle,id,code);
            else push(id,idle,code);
            v.clear();
        }
        a.used.clear();
    }

    // Reclaim all storage for processed states. No pending product or
    // upper projection is lost. Reprocessing a state is harmless.
    void refresh(){
        struct Work{vector<Mask> masks[2];I code;};
        vector<Work> saved;
        for(auto task:stack){
            Work w;w.code=task[2];
            for(int k:{0,1}){
                Local& a=q[k];
                auto r=a.sets.data[task[k]];
                for(I j=0;j<r.n;++j)
                    w.masks[k].push_back(a.masks.data[a.sets.pool[r.pos+j]]);
            }
            saved.push_back(std::move(w));
        }
        stack.clear();seen.clear();++epochs;
        for(auto& a:q){
            List lower=std::move(a.lower);
            a=Local();a.lower=std::move(lower);
        }
        for(auto& w:saved){
            I id[2];
            for(int k:{0,1}){
                List v;
                for(Mask z:w.masks[k])v.push_back(q[k].masks.intern(z));
                id[k]=q[k].sets.intern(v);
            }
            push(id[0],id[1],w.code);
        }
    }
    void run(){
        prepare();
        push(1,1,0);
        while(!stack.empty()){
            auto [x,y,code]=stack.back();stack.pop_back();++products;
            if(code==0){
                ++lower_products;
                I left=apply(0,x,0),right=apply(1,y,0);
                send(0,right);send(1,left);
            }else{
                int k=owner[code/16];
                apply(k,k?y:x,code);
                send(k,k?x:y);
            }
            if(q[0].masks.data.n+U(q[1].masks.data.n)>12000000 ||
               q[0].sets.pool.n+U(q[1].sets.pool.n)>48000000 ||
               seen.size()>4000000)refresh();
        }
        for(auto [lane,left,right]:upper){
            cout<<"A "<<lane<<' ';
            for(int f=L-16;f<L;++f)for(int j=(f+t+b)%2;j<=H;j+=2){
                int m=num[f][j];
                cout<<(((j>=split?right:left)[m/64]>>(m%64))&1);
            }
            cout<<'\n';
        }
        cout<<"C "<<c<<' '<<b<<' '<<t<<' '<<L<<' '<<split<<' '<<filter<<' '
            <<products<<' '<<lower_products<<' '<<steps<<' '<<upper.size()<<' '<<epochs<<endl;
    }
};

int main(){
    for(;;){
        Solver job;
        if(!(cin>>job.c))return cin.eof()?0:2;
        if(!(cin>>job.b>>job.t>>job.L>>job.split>>job.filter))return 2;
        job.run();
    }
}
