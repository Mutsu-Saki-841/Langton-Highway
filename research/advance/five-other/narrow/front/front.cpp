// Record-height projection of Langton's ant. Standard C++17, one thread.
// The executable reads the lines of jobs.txt from standard input.
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstdlib>
#include <iostream>
#include <stdexcept>
#include <string>
#include <tuple>
#include <vector>

using std::array;
using std::string;
using std::vector;
using U = std::uint64_t;
using I = std::uint32_t;
constexpr int B = 7, stride = 8, trigger = 12, stop = 24;
constexpr int df[] = {1, 1, -1, -1}, dd[] = {-1, 1, 1, -1};

void require(bool b, const char* why) {
    if (!b) throw std::runtime_error(why);
}

struct State {
    U board;                // XOR with the specified background
    int token;              // 0 outside, 1+row+width*last_four inside
    unsigned char unseen;   // unassigned levels of a newly exposed row
    bool marked;
    auto key() const { return std::tie(board, token, unseen, marked); }
    bool operator==(const State& x) const { return key() == x.key(); }
    bool operator<(const State& x) const { return key() < x.key(); }
};

// Open addressing only indexes the vector. Collisions compare the whole key.
struct StateSet {
    vector<I> index;
    vector<State> items;

    static U mix(U x) {
        x = (x^(x>>30))*0xbf58476d1ce4e5b9ULL;
        x = (x^(x>>27))*0x94d049bb133111ebULL;
        return x^(x>>31);
    }
    bool place(const State& s, I pos) {
        U aux = s.token + 512U*s.marked + 1024U*s.unseen;
        size_t i = mix(s.board + 0xd65569d80135c22dULL*aux) & (index.size()-1);
        while (index[i]) {
            if (items[index[i]-1] == s) return false;
            i = (i+1) & (index.size()-1);
        }
        index[i] = pos+1;
        return true;
    }
    void add(State s) {
        if (10*(items.size()+1) > 7*index.size()) {
            require(index.size() < (1U<<25), "state allocation limit");
            index.assign(std::max(size_t(256), index.size()*2), 0);
            for (I i=0; i<items.size(); ++i) place(items[i], i);
        }
        if (place(s, I(items.size()))) items.push_back(s);
    }
    void reset() {
        if (index.size()>4096 && index.size()>8*items.size()) vector<I>().swap(index);
        else std::fill(index.begin(), index.end(), 0);
        items.clear();
    }
};

struct Scan {
    char mode;                 // V = virgin, E = eager lift, L = lazy lift
    int guard, direction, base;
    string mask;
    StateSet now, following;
    long long steps=0, visits=0, peak=0;
    int testrows=0;

    int d(int j) const { return base + direction*j; }
    static int pitch(int w) { return (w+1)/2; }
    static U flag(int w, int f, int j) { return U(1) << (f*pitch(w)+j/2); }
    static int code(int w, int j, int bits) { return 1+j+w*(bits&15); }

    // At a first hit of a level congruent to zero mod 4, two adjacent
    // transverse rows have one site per level. Allow any B lower colors.
    void initialize() {
        for (U x=0; x<(U(1)<<B); ++x) {
            following.add({x, 0, 0, false});
            following.add({x, code(2, base&1, 15), 0, false});
        }
    }

    void lift(int w) {
        std::swap(now, following);
        following.reset();
        int n = w-1;
        vector<U> variants{0};
        unsigned char unseen=0;
        for (int f=0; f<B; ++f) if ((f-B-d(n))%2 == 0) {
            if (mode=='L') unseen |= 1U<<f;
            else {
                int size=int(variants.size());
                for (int i=0; i<size; ++i) variants.push_back(variants[i]|flag(w,f,n));
            }
        }
        for (State s : now.items) {
            require(!s.unseen && !s.marked, "uncleared lift flags");
            U x=0;
            for (int f=0; f<B; ++f) for (int j=0; j<n; ++j)
                if ((f-B-d(j))%2 == 0 && (s.board & flag(n,f,j)))
                    x |= flag(w,f,j);
            int c=s.token;
            if (c) c=code(w, (c-1)%n, (c-1)/n);
            for (U v : variants) {
                following.add({x|v, c, unseen, false});
                // Exterior can mean level first reached upon re-entry.
                // Either the old edge or the new row may be the actual
                // arrival. Only the even one lies on this record level.
                if (!c) {
                    int j = d(n)%2 ? n-1 : n;
                    following.add({x|v, code(w,j,15), unseen, false});
                }
            }
        }
    }

    int advance(int w, int q, bool test) {
        std::swap(now, following);
        following.reset();
        int rows=0;
        long long work=0;
        struct Entry { int layer, heading; };
        vector<Entry> entries;
        U index[B+1][16]{};
        int old[B+1][16]{};

        // Layer f represents F=q-B+f. An exterior excursion can only
        // re-enter from the open side of this projection.
        for (int f=0; f<=B; ++f) for (int j=0; j<w; ++j) {
            if ((f-B+q-d(j))%2) continue;
            index[f][j]=flag(w,f,j);
            int parity=((q+f-B-d(j)+128)/2)%2;
            old[f][j]=((mask[j]-'0')>>parity)&1;
            if (j==w-1) {
                int h = direction==1 ? (d(j)%2 ? 3 : 0) : (d(j)%2 ? 1 : 2);
                int before=f-df[h];
                if (0<=before && before<=B) entries.push_back({f,h});
            }
        }
        auto carry=[&](State s, int c) {
            s.board >>= pitch(w);
            s.unseen >>= 1;
            s.token=c;
            following.add(s);
        };
        auto walk=[&](auto&& self, State s, int f, int j, int h, int bits)->void {
            for (int turn=0; ; ++turn) {
                require(turn<100000, "unfinished deterministic excursion");
                ++work;
                rows |= 1<<j;
                if (test && trigger<=q && q<trigger+4 && j==0) s.marked=true;
                U z=index[f][j];
                require(z!=0, "incorrect lattice parity");
                if (j==w-1 && (s.unseen & (1U<<f))) {
                    s.unseen &= ~(1U<<f);
                    State flipped=s;
                    flipped.board ^= z;
                    self(self,flipped,f,j,h,bits);
                }
                int bit=old[f][j] ^ int(bool(z & s.board));
                s.board ^= z;
                bits=(bits*2+bit)&31;
                if (guard && bits==10) break;
                h=(h+1-2*bit)&3;
                f+=df[h];
                j+=direction*dd[h];
                if (j<0 || f<0) break;
                if (f>B) {
                    carry(s, j==w ? 0 : code(w,j,bits));
                    break;
                }
                if (j==w) {
                    s.token=0;
                    now.add(s);
                    break;
                }
            }
        };

        for (size_t i=0; i<now.items.size(); ++i) {
            State s=now.items[i];
            if (test && q>=trigger+4 && !s.marked) continue;
            if (!s.token) {
                carry(s,0);
                for (auto e : entries) walk(walk,s,e.layer,w-1,e.heading,15);
            } else {
                int c=s.token-1;
                walk(walk,s,B,c%w,q&1,c/w);
            }
        }
        if (test && trigger<=q && q<trigger+4) testrows |= rows;
        steps+=work;
        visits+=static_cast<long long>(now.items.size());
        peak=std::max(peak,static_cast<long long>(now.items.size()));
        return rows;
    }

    int virgin(int w) {
        require(guard==0 && mask==string(w,'0'), "virgin input");
        following.add({0,0,0,false});
        vector<State> previous;
        for (int q=0; q<=64; ++q) {
            if (q%4==0) {
                auto snap=following.items;
                std::sort(snap.begin(),snap.end());
                if (snap==previous) return q;
                previous.swap(snap);
            }
            int rows=advance(w,q,false);
            testrows |= rows;
            require(!(rows&1), "virgin wall touched");
        }
        throw std::runtime_error("no four-level fixed point");
    }

    void run() {
        int n=int(mask.size());
        require(n>=2 && n<=16 && (direction==1 || direction==-1)
                && (guard==0 || guard==1) && (base==0 || base==1)
                && mask.find_first_not_of("0123")==string::npos, "bad input");
        int q=0;
        if (mode=='V') q=virgin(n);
        else {
            require(mode=='E' || mode=='L', "bad lift mode");
            initialize();
            for (int w=2; w<=n; ++w) {
                if (w>2) lift(w);
                for (q=0; q<(w==n?stop:stride) && !following.items.empty(); ++q)
                    advance(w,q,w==n);
            }
            require(following.items.empty(), "possible late visit");
        }
        std::cout<<mode<<" "<<guard<<" "<<direction<<" "<<base<<" "<<mask<<" "
                 <<q<<" "<<testrows<<" "<<visits<<" "<<steps<<" "<<peak<<std::endl;
    }
};
int main() {
    try {
        for (;;) {
            Scan s;
            if (!(std::cin>>s.mode)) break;
            require(bool(std::cin>>s.guard>>s.direction>>s.base>>s.mask), "incomplete job");
            s.run();
        }
    } catch (const std::exception& error) {
        std::cerr<<error.what()<<std::endl;
        return 1;
    }
}
