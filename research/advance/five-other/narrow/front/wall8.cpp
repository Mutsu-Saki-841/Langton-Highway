// Virgin transverse panels with an eight-level drawdown allowance.
// Standard C++17, one thread. Read jobs (sign, opening-row parity, guard).
#include <algorithm>
#include <cstdint>
#include <iostream>
#include <memory>
#include <stdexcept>
#include <vector>
using namespace std;
using U=uint64_t;
using I=uint32_t;
constexpr int width=22, pitch=width/2, B=8;
constexpr int df[]={1,1,-1,-1}, dd[]={-1,1,1,-1};
constexpr U bottom=(U(1)<<pitch)-1;
constexpr int top=9*pitch-64;
static_assert(top==35 && pitch==11,"layout");
void need(bool test,const char* why) { if(!test) throw runtime_error(why); }

struct Board {
    U lo=0, hi=0;
    int read(int f,int j) {
        int pos=pitch*f+j/2;
        U& u=pos<64?lo:hi;
        U bit=U(1)<<(pos%64);
        int c=bool(u&bit);
        u^=bit;
        return c;
    }
    void slide() {
        lo=(lo>>pitch)|(hi<<(64-pitch));
        hi>>=pitch;
    }
};

// An entry stores a complete key except for the 24 bits recoverable
// from the bucket number, and the currently enabled bottom positions.
// Mark bit 15 of 'high' means the entry awaits processing.
struct Page {
    U low[4];
    uint16_t high[4];
    I link;                    // upper three bits count the occupied slots
};
constexpr int logbucket=24, logchunk=17;
constexpr I bucketMask=(1U<<logbucket)-1, linkMask=(1U<<29)-1;
constexpr int pageLimit=90000000;
struct Table {
    vector<I> first;
    vector<unique_ptr<Page[]>> chunks;
    vector<U> pending;
    I pages=0,count=0;
    long long upgrades=0;
    Table():first(bucketMask+1) {}
    Page& page(I index) { return chunks[index>>logchunk][index&((1U<<logchunk)-1)]; }
    I makePage(I previous) {
        need(pages<pageLimit,"page limit");
        if(!(pages&((1U<<logchunk)-1))) chunks.emplace_back(new Page[1U<<logchunk]);
        page(pages).link=previous;
        return pages++;
    }
    static U mix(U x) {
        x=(x^(x>>30))*0xbf58476d1ce4e5b9ULL;
        x=(x^(x>>27))*0x94d049bb133111ebULL;
        return x^(x>>31);
    }
    // Bits 11..34 are XORed with a function of bits 35..98.
    // The phase bit 99 is stored separately with the upper data.
    static I address(Board x) {
        U tail=(x.lo>>35)|(x.hi<<29);
        return I((x.lo>>11)^mix(tail))&bucketMask;
    }
    void schedule(I p,int j,I i) {
        Page& u=page(p);
        if(u.high[j]&0x8000) return;
        u.high[j]|=0x8000;
        pending.push_back((U(i)<<32)|(p<<2)|j);
    }
    void add(Board b,int parity) {
        need(!(b.hi>>top),"board overflow");
        b.hi|=U(parity)<<top;
        I i=address(b);
        U lo=((b.lo>>24)|(b.hi<<40))&~bottom;
        uint16_t hi=uint16_t(b.hi>>24);
        U color=b.lo&bottom;
        for(I id=first[i];id;) {
            I p=id-1;
            Page& u=page(p);
            for(int j=0;j<int(u.link>>29);j++) {
                if((u.high[j]&0x7fff)!=hi || (u.low[j]&~bottom)!=lo) continue;
                // A surviving arrival on f=0 must reflect. It needs
                // white if q is odd and black if q is even.
                U old=u.low[j];
                U joined=parity?(old&(lo|color)):(old|color);
                if(old!=joined) {
                    u.low[j]=joined;
                    schedule(p,j,i);
                    ++upgrades;
                }
                return;
            }
            id=u.link&linkMask;
        }
        I p;
        if(!first[i] || (page(first[i]-1).link>>29)==4) {
            p=makePage(first[i]);first[i]=p+1;
        } else p=first[i]-1;
        Page& u=page(p);
        int j=u.link>>29;
        u.link+=1U<<29;
        u.low[j]=lo|color;
        u.high[j]=hi;
        schedule(p,j,i);
        ++count;
    }
    Board pop(int& parity) {
        U a=pending.back();
        pending.pop_back();
        I i=I(a>>32),p=I(a)>>2,j=I(a)&3;
        Page& u=page(p);
        u.high[j]&=0x7fff;
        U lo=u.low[j];
        Board b{((lo&~bottom)<<24)|(lo&bottom),(U(u.high[j])<<24)|(lo>>40)};
        b.lo|=U(i^address(b))<<11;
        need(i==address(b),"recovered key");
        parity=int(b.hi>>top);
        b.hi&=(U(1)<<top)-1;
        return b;
    }
};

void closeWall(int sign,int d0,int guard) {
    need((sign==1 || sign==-1) && (d0==0 || d0==1) && (guard==0 || guard==5),"job");
    Table table;
    table.add(Board{},0);
    long long work=0,reads=0;
    int depth=0;
    while(!table.pending.empty()) {
        ++work;
        int phase;
        Board original=table.pop(phase);
        Board wait=original; wait.slide();
        table.add(wait,phase^1);
        int h0=sign==1?(d0?1:2):(d0?3:0);
        for(int start=d0^phase;start<=B;start+=2) {
            if(start-df[h0]<0 || start-df[h0]>B) continue;
            Board b=original;
            int j=0,q=phase,f=start,h=h0,suffix=15;
            for(int t=0;;++t) {
                need(t<1000000,"excursion cap");
                if(f<0) break;
                need(j<width,"crossing reached the far side");
                if(f>B) { b.slide(); --f; q^=1; }
                if(j<0) { table.add(b,q); break; }
                need((q+f+j+d0)%2==0,"wrong parity");
                depth=max(depth,j+1);
                ++reads;
                int c=b.read(f,j);
                suffix=((suffix<<1)|c)&31;
                if(guard && suffix==10) break;
                h=(h+1-2*c)&3;
                f+=df[h];
                j+=dd[h]*sign;
            }
        }
    }
    cout<<sign<<" "<<d0<<" "<<guard<<" "<<work<<" "<<table.count<<" "
        <<table.pages<<" "<<table.upgrades<<" "<<reads<<" "<<depth<<endl;
}
int main() {
    try {
        int sign,d0,g;
        while(cin>>sign) {
            need(bool(cin>>d0>>g),"incomplete job");
            closeWall(sign,d0,g);
        }
    } catch(const exception& e) {
        cerr<<e.what()<<endl;
        return 1;
    }
}
