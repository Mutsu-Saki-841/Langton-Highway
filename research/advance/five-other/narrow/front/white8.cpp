// White front, drawdown allowance 8. C++17, one worker.
// Jobs: V w sign r for virgin closure, H w 1 r for a hard left edge.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>
using namespace std;
using U=uint64_t;
using I=uint32_t;
constexpr int B=8, test=12, stop=20;
constexpr int DF[]={1,1,-1,-1}, DD[]={-1,1,1,-1};

void need(bool ok,const char* s) { if(!ok) throw runtime_error(s); }

// Longest proper prefix of a prohibited word that is a suffix of the
// input so far. The empty history is index zero. A match goes to -1.
struct Filter {
    int edge[64][2]{};
    explicit Filter(int r) {
        vector<string> bad={"00000","01010","01110","10001","11111"};
        if(r==6) for(string s:{"010011","101001","110111","111011"}) bad.push_back(s);
        vector<string> prefixes={""};
        for(auto s:bad) for(size_t n=1;n<s.size();++n) {
            string p=s.substr(0,n);
            if(find(prefixes.begin(),prefixes.end(),p)==prefixes.end()) prefixes.push_back(p);
        }
        int k=int(prefixes.size());
        need(k<=64,"filter size");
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
    uint16_t head=0;               // 0 outside, 1+row+w*prefix inside
    uint8_t fresh=0;               // unchosen values on a newly exposed row
    uint8_t flags=0;               // parity of q and, for H, "hit" bit
    bool bit(int z) const { return z<64 ? (lo>>z)&1 : (hi>>(z-64))&1; }
    void flip(int z) { if(z<64) lo^=U(1)<<z; else hi^=I(1)<<(z-64); }
    void advance(int pitch) {
        lo=(lo>>pitch)|(U(hi)<<(64-pitch));
        hi>>=pitch;
        fresh>>=1;
        flags^=1;
    }
    U aux() const { return hi|(U(head)<<32)|(U(fresh)<<48)|(U(flags)<<56); }
    bool operator==(const State& t) const { return lo==t.lo && aux()==t.aux(); }
};

struct Pool {
    vector<I> index;
    vector<State> states;
    static U mix(U x) {
        x=(x^(x>>30))*0xbf58476d1ce4e5b9ULL;
        x=(x^(x>>27))*0x94d049bb133111ebULL;
        return x^(x>>31);
    }
    bool place(State s,I i) {
        size_t p=mix(s.lo+0xd65569d80135c22dULL*s.aux())&(index.size()-1);
        while(index[p]) {
            if(states[index[p]-1]==s) return false;
            p=(p+1)&(index.size()-1);
        }
        index[p]=1+i;
        return true;
    }
    void add(State s) {
        if(10*(states.size()+1)>7*index.size()) {
            need(index.size()<(1U<<26),"capacity");
            index.assign(max(size_t(256),2*index.size()),0);
            for(I i=0;i<states.size();++i) place(states[i],i);
        }
        if(place(s,I(states.size()))) states.push_back(s);
    }
    void clear() {
        states.clear();
        if(index.size()>4096) vector<I>().swap(index);
        else fill(index.begin(),index.end(),0);
    }
};

struct Job {
    bool virgin;
    int width,sign,filter;
    Filter machine;
    Pool now,later;
    long long reads=0,nodes=0,peak=0;
    int depth=0,when=0;
    Job(char mode,int w,int s,int r):virgin(mode=='V'),width(w),sign(s),filter(r),machine(r) {
        need((mode=='V' || mode=='H') && (r==5 || r==6) && w>=2 && w<=20 &&
             (s==1 || (virgin && s==-1)),"input");
    }
    static int pitch(int w) { return (w+1)/2; }
    static int spot(int w,int f,int j) { return pitch(w)*f+j/2; }
    static int code(int w,int j,int p) { return 1+j+w*p; }
    void grow(int w) {
        swap(now,later); later.clear();
        int n=w-1;
        for(State a:now.states) {
            need(!a.flags && !a.fresh,"phase of lift");
            State b;
            for(int f=0;f<B;++f) {
                for(int j=f%2;j<n;j+=2) if(a.bit(spot(n,f,j))) b.flip(spot(w,f,j));
                if((f+n)%2==0) b.fresh|=1U<<f;
            }
            if(a.head) b.head=code(w,(a.head-1)%n,(a.head-1)/n);
            later.add(b);
            if(!a.head) {
                b.head=code(w,n-n%2,0);
                later.add(b);
            }
        }
    }
    void close(int w,int q) {
        bool watch=!virgin && w==width;
        if(!virgin) { swap(now,later); later.clear(); }
        auto up=[&](State s,int j,int prefix) {
            s.advance(pitch(w));
            s.head=j==w?0:code(w,j,prefix);
            (virgin ? now : later).add(s);
        };
        auto excursion=[&](auto&& self,State s,int f,int j,int h,int p)->void {
            for(int t=0;;++t) {
                need(t<100000,"excursion cap");
                need((f+j+s.flags)%2==0,"wrong parity");
                depth=max(depth,w-j); ++reads;
                if(watch && q>=test && q<test+4 && j==0) s.flags|=2;
                int z=spot(w,f,j);
                if(j==w-1 && (s.fresh>>f&1)) {
                    s.fresh&=~(1U<<f);
                    State alt=s; alt.flip(z);
                    self(self,alt,f,j,h,p);
                }
                int a=s.bit(z);
                s.flip(z);
                p=machine.edge[p][a];
                if(p<0) return;
                h=(h+1-2*a)&3;
                f+=DF[h]; j+=sign*DD[h];
                if(j<0) {
                    need(!virgin,"virgin far edge crossed");
                    return;
                }
                if(f<0) return;
                if(f>B) { up(s,j,p); return; }
                if(j==w) { s.head=0; now.add(s); return; }
            }
        };
        for(size_t i=0;i<now.states.size();++i) {
            State s=now.states[i];
            int parity=s.flags&1;
            if(!virgin) need(parity==(q&1),"record mismatch");
            if(watch && q>=test+4 && !(s.flags&2)) continue;
            if(s.head) {
                int k=s.head-1;
                excursion(excursion,s,B,k%w,parity,k/w);
            } else {
                up(s,w,0);
                int j=w-1;
                int h=sign==1 ? (j%2?3:0) : (j%2?1:2);
                for(int f=(j+parity)%2;f<=B;f+=2) {
                    if(f-DF[h]<0 || f-DF[h]>B) continue;
                    // On a globally white record level, a first even
                    // record must be followed by another record at once.
                    if(!virgin && !parity && f!=B) continue;
                    excursion(excursion,s,f,j,h,0);
                }
            }
        }
        nodes+=now.states.size();
        peak=max(peak,static_cast<long long>(now.states.size()));
    }
    void run() {
        if(virgin) {
            now.add(State{});
            close(width,0);
        } else {
            for(int a=0;a<(1<<B);++a) {
                State s; s.lo=a; later.add(s);
                s.head=code(2,0,0); later.add(s);
            }
            for(int w=2;w<=width;++w) {
                if(w>2) grow(w);
                for(when=0;when<(w==width?stop:B) && !later.states.empty();++when) close(w,when);
            }
            need(later.states.empty(),"late hit not eliminated");
        }
        cout<<(virgin?'V':'H')<<" "<<width<<" "<<sign<<" "<<filter<<" "
            <<when<<" "<<depth<<" "<<nodes<<" "<<reads<<" "<<peak<<endl;
    }
};

int main() {
    try {
        for(;;) {
            char mode; int w,s,r;
            if(!(cin>>mode)) break;
            need(bool(cin>>w>>s>>r),"incomplete job");
            Job(mode,w,s,r).run();
        }
    } catch(const exception& e) {
        cerr<<e.what()<<endl;
        return 1;
    }
}
