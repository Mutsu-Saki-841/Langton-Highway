// Hard-edge test with eight levels of permissible drawdown, white top.
// Standard C++17, one thread. Input: maximum number of rows and guard (0 or 5).
#include <algorithm>
#include <cstdint>
#include <iostream>
#include <memory>
#include <stdexcept>
#include <string>
#include <vector>
using namespace std;
using U=uint64_t;
using I=uint32_t;
constexpr int B=8, trigger=12, stop=20;
constexpr int df[]={1,1,-1,-1}, dd[]={-1,1,1,-1};
void need(bool ok,const char* s) { if(!ok) throw runtime_error(s); }

struct Filter {
    int edge[32][2]{};
    explicit Filter(int guard) {
        if(!guard) return;
        vector<string> bad={"00000","01010","01110","10001","11111"};
        vector<string> prefixes={""};
        for(auto s:bad) for(size_t n=1;n<s.size();++n) {
            string p=s.substr(0,n);
            if(find(prefixes.begin(),prefixes.end(),p)==prefixes.end()) prefixes.push_back(p);
        }
        int k=int(prefixes.size());
        need(k<=32,"filter size");
        for(int i=0;i<k;++i) for(int c=0;c<2;++c) {
            string text=prefixes[i]+char('0'+c);
            auto ends=[&](const string& s) {
                return text.size()>=s.size() && text.compare(text.size()-s.size(),s.size(),s)==0;
            };
            int p=0;
            for(auto s:bad) if(ends(s)) p=-1;
            if(p==0) for(int j=1;j<k;++j)
                if(prefixes[j].size()>prefixes[p].size() && ends(prefixes[j])) p=j;
            edge[i][c]=p;
        }
    }
};
struct State {
    U lo=0;
    I hi=0;
    uint16_t head=0;                   // 0 outside, 1+j+w*prefix inside
    uint8_t fresh=0;                   // unassigned cells of the newest row
    uint8_t flags=0;                   // bit 0 hit edge, bit 1 pending
    bool bit(int z) const { return z<64?(lo>>z)&1:(hi>>(z-64))&1; }
    void flip(int z) { if(z<64) lo^=U(1)<<z; else hi^=I(1)<<(z-64); }
    void slide(int pitch) {
        lo=(lo>>pitch)|(U(hi)<<(64-pitch));
        hi>>=pitch;
        fresh>>=1;
    }
    U upper() const { return hi|(U(head)<<32)|(U(fresh)<<48)|(U(flags&1)<<56); }
};

constexpr I chunkBits=17, chunkMask=(1U<<chunkBits)-1;
struct Chunk {
    State state[1U<<chunkBits];
    I link[1U<<chunkBits];
};
struct Pool {
    vector<unique_ptr<Chunk>> chunks;
    vector<I> index,todo;
    I size=0;
    U bottom=0;
    bool even=false;
    void reset(int w,bool qEven) {
        chunks.clear();
        size=0;
        vector<I>().swap(todo);
        index.assign(w<=7?1U<<18:w<=9?1U<<21:1U<<24,0);
        bottom=(1U<<((w+1)/2))-1;
        even=qEven;
    }
    static U mix(U x) {
        x=(x^(x>>30))*0xbf58476d1ce4e5b9ULL;
        x=(x^(x>>27))*0x94d049bb133111ebULL;
        return x^(x>>31);
    }
    State& get(I i) { return chunks[i>>chunkBits]->state[i&chunkMask]; }
    void schedule(State& s,I i) {
        if(!(s.flags&2)) { s.flags|=2; todo.push_back(i); }
    }
    State pop() {
        I i=todo.back();
        todo.pop_back();
        State& s=get(i);
        s.flags&=1;
        return s;
    }
    void add(State s) {
        // When f=0 is still undecided, white permits every successful
        // continuation at an odd record. Even records never use f=0.
        s.fresh&=254;
        if(even) s.lo&=~bottom;
        U m=s.lo&~bottom, aux=s.upper();
        I h=I(mix(m+0xd65569d80135c22dULL*aux))&(I(index.size())-1);
        for(I id=index[h];id;) {
            I i=id-1;
            Chunk& c=*chunks[i>>chunkBits];
            State& r=c.state[i&chunkMask];
            if((r.lo&~bottom)==m && r.upper()==aux) {
                if(r.lo & ~s.lo) {
                    r.lo&=s.lo;       // union of white bottom sites
                    schedule(r,i);
                }
                return;
            }
            id=c.link[i&chunkMask];
        }
        need(size<100000000,"table limit");
        if(!(size&chunkMask)) chunks.emplace_back(new Chunk);
        Chunk& c=*chunks[size>>chunkBits];
        I pos=size&chunkMask;
        c.link[pos]=index[h]; c.state[pos]=s;
        schedule(c.state[pos],size);
        index[h]=++size;
    }
};

struct Test {
    int limit,guard;
    Filter filter;
    Pool now,next;
    long long work=0,reads=0;
    I peak=0;
    Test(int w,int g):limit(w),guard(g),filter(g) {
        need(12<=w && w<=20 && (g==0 || g==5),"bad job");
    }
    static int pitch(int w) { return (w+1)/2; }
    static int spot(int w,int f,int j) { return pitch(w)*f+j/2; }
    static int token(int w,int j,int p) { return 1+j+w*p; }
    void start() {
        next.reset(2,true);
        for(I a=0;a<(1U<<B);++a) {
            State s;
            s.lo=a;
            next.add(s);
            s.head=token(2,0,0);
            next.add(s);
        }
    }
    void grow(int w) {
        swap(now,next);next.reset(w,true);
        int n=w-1;
        for(I i=0;i<now.size;++i) {
            State a=now.get(i), b;
            need(!a.fresh,"old undecided cells");
            for(int f=0;f<B;++f) {
                for(int j=f%2;j<n;j+=2) if(a.bit(spot(n,f,j))) b.flip(spot(w,f,j));
                if((f+n)%2==0) b.fresh|=1U<<f;
            }
            // Forget any hit tags from the preceding, smaller width.
            if(a.head) b.head=token(w,(a.head-1)%n,(a.head-1)/n);
            next.add(b);
            if(!a.head) {
                b.head=token(w,n-n%2,0);
                next.add(b);
            }
        }
    }
    void step(int w,int q) {
        swap(now,next);
        next.reset(w,q%2==1);
        auto rise=[&](State s,int j,int p) {
            s.slide(pitch(w));
            s.head=j==w?0:token(w,j,p);
            next.add(s);
        };
        auto walk=[&](auto&& self,State s,int f,int j,int h,int p)->void {
            for(int n=0;;++n) {
                need(n<100000,"walk cap");
                need((f+j+q)%2==0,"lattice parity");
                ++reads;
                if(trigger<=q && q<trigger+4 && j==0) s.flags|=1;
                int z=spot(w,f,j);
                if(j==w-1 && (s.fresh>>f&1)) {
                    s.fresh&=~(1U<<f);
                    State alt=s;alt.flip(z);
                    self(self,alt,f,j,h,p);
                }
                int c=s.bit(z);s.flip(z);
                p=filter.edge[p][c];
                if(p<0) return;
                h=(h+1-2*c)&3; f+=df[h]; j+=dd[h];
                if(f<0 || j<0) return;
                if(f>B) { rise(s,j,p);return; }
                if(j==w) { s.head=0;now.add(s);return; }
            }
        };
        while(!now.todo.empty()) {
            ++work;
            State s=now.pop();
            if(s.head) {
                int k=s.head-1;
                walk(walk,s,B,k%w,q%2,k/w);
            } else {
                rise(s,w,0);
                int j=w-1,h=j%2?3:0;
                for(int f=(q+j)%2;f<=B;f+=2) {
                    if(f-df[h]<0 || f-df[h]>B) continue;
                    if(!(q&1) && f<B) continue;
                    walk(walk,s,f,j,h,0);
                }
            }
        }
        peak=max(peak,now.size);
    }
    void run() {
        start();
        for(int w=2;w<=limit;++w) {
            if(w>2) grow(w);
            for(int q=0;q<(w<12?8:stop);++q) {
                step(w,q);
                if(q+1<trigger+4) continue;
                bool print=false;
                for(I i=0;i<next.size;++i) {
                    if(next.get(i).flags&1) { print=true;break; }
                }
                if(!print) {
                    cout<<limit<<" "<<guard<<" "<<w<<" "<<q+1<<" "<<work<<" "
                        <<reads<<" "<<peak<<endl;
                    return;
                }
            }
        }
        throw runtime_error("edge hit remains possible");
    }
};
int main() {
    try {
        for(int w,g;cin>>w;) {
            need(bool(cin>>g),"incomplete job");
            Test(w,g).run();
        }
    } catch(const exception& e) {
        cerr<<e.what()<<endl;
        return 1;
    }
}
