// Nine-level horizontal sweep. C++17. No input, single thread.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <stdexcept>
#include <string>
#include <unordered_map>
#include <utility>
#include <vector>
using namespace std;

void require(bool ok, const char* message) {
    if (!ok) throw runtime_error(message);
}
constexpr int DF[] = {1,1,-1,-1}, DD[] = {-1,1,1,-1};  // N E S W
int heading(int oddD, int deltaD) {
    return deltaD == 1 ? (oddD ? 1 : 2) : (oddD ? 3 : 0);
}
// Horizontal edges (u,v,input,output). In stacked graphs input is unused.
using Arc = array<int,4>;
struct Graph {
    vector<int> label;
    vector<string> words;
    vector<Arc> edge;
    void normalize() {
        sort(edge.begin(),edge.end());
        edge.erase(unique(edge.begin(),edge.end()),edge.end());
    }
    // Synchronous pruning. Each round costs one spatial cut at either end.
    int trim() {
        int rounds=0;
        for (;;) {
            int n=int(label.size());
            vector<int> idx(n);
            vector<char> in(n),out(n);
            for (auto [i,j,x,y] : edge) in[j]=out[i]=1;
            int cnt=0;
            for (int i=0; i<n; ++i) if (in[i] && out[i]) {
                idx[i]=cnt;
                if (!words.empty() && cnt!=i) words[cnt]=std::move(words[i]);
                label[cnt++]=label[i];
            }
            if (cnt==n) return rounds;
            size_t k=0;
            for (auto [i,j,x,y] : edge)
                if (in[i] && out[j]) edge[k++]={idx[i],idx[j],x,y};
            label.resize(cnt);
            if (!words.empty()) words.resize(cnt);
            edge.resize(k);
            ++rounds;
        }
    }
    // Any quotient respecting label and keeping every arc is safe.
    // Refining by outgoing or incoming neighbors keeps the tables small.
    void quotient(bool reverse) {
        int n=int(label.size());
        vector<int> ids(n),cls=label,next(n);
        iota(ids.begin(),ids.end(),0);
        int count=0;
        for (;;) {
            vector<vector<int>> sig(n);
            for (auto [i,j,x,y] : edge) {
                if (reverse) swap(i,j);
                sig[i].push_back(32*cls[j]+y);
            }
            for (int i=0; i<n; ++i) {
                auto& a=sig[i];
                sort(a.begin(),a.end());
                a.erase(unique(a.begin(),a.end()),a.end());
                a.push_back(cls[i]);
            }
            sort(ids.begin(),ids.end(),[&](int i,int j){return sig[i]<sig[j];});
            int k=0;
            for (int i=0; i<n; ++i) {
                if (i==0 || sig[ids[i]]!=sig[ids[i-1]]) ++k;
                next[ids[i]]=k-1;
            }
            cls.swap(next);
            if (k==count || k==n) {
                count=k;
                break;
            }
            count=k;
        }
        vector<int> image(count,-1);
        for (int i=0; i<n; ++i) {
            int& a=image[cls[i]];
            require(a==-1 || a==label[i],"quotient label");
            a=label[i];
        }
        for (auto& e : edge) {
            e[0]=cls[e[0]];
            e[1]=cls[e[1]];
        }
        normalize();
        label.swap(image);
    }
    void fold() {
        for (int& x : label) x&=3;
        for (int i=0; i<12; ++i) {
            auto old=label.size();
            quotient(false);
            quotient(true);
            if (old==label.size()) break;
        }
    }
};

// One-layer construction for the nine-level sweep.
// Heights 1..9 for odd records, 2..9 for even ones.
using Mask = uint32_t;
using Set = vector<Mask>;
struct Returns {
    int next[10]={};                // 0 is the empty set
    bool outside=false;
};
struct Half {
    int lo,width,parity,dir;
    int pos[5][10]={};
    Mask ends=0,physical=0;
    vector<Set> bank;
    unordered_multimap<uint64_t,int> index;
    unordered_map<uint64_t,Returns> memo;
    vector<unsigned> seen;
    unsigned stamp=0;
    uint64_t count=0;

    // Extreme heights must reflect. At each such site a set bit means
    // unavailable. For equal interiors smaller sets contain more continuations.
    int intern(Set& a) {
        if (a.empty()) return 0;
        sort(a.begin(),a.end());
        size_t k=0,first=0;
        Mask prev=~Mask(0);
        for (Mask x : a) {
            if ((x^prev)&~ends) {
                first=k;
                prev=x;
            }
            bool dominated=false;
            for (size_t i=first; i<k; ++i) if ((a[i]&~x)==0) {
                dominated=true;
                break;
            }
            if (!dominated) a[k++]=x;
        }
        a.resize(k);
        uint64_t hash=0;
        for (Mask x : a) hash=(hash+x+1)*0x9e3779b97f4a7c15ULL;
        auto range=index.equal_range(hash);
        for (auto it=range.first; it!=range.second; ++it)
            if (bank[it->second]==a) return it->second;
        count+=a.size();
        require(count<180000000 && bank.size()<1000000,"board bank limit");
        int id=int(bank.size());
        index.emplace(hash,id);
        bank.emplace_back(a.begin(),a.end());
        return id;
    }

    Half(int low,int d,int direction):
        lo(low),width(low==1 ? 5 : 4),parity(d),dir(direction),bank(1) {
        int next=0;
        Mask free=0;
        for (int boundary=1; boundary>=0; --boundary) {
            for (int j=0; j<width; ++j) for (int f=lo; f<=9; ++f) {
                if ((j+parity+f)&1) continue;
                if ((f==lo || f==9)!=bool(boundary)) continue;
                pos[j][f]=next;
                Mask bit=1U<<next++;
                if (boundary) {
                    ends|=bit;
                    // Reflecting color is black only at an even bottom.
                    if (f==2) physical|=bit;
                } else if (lo==2 || f<=7) {
                    free|=bit;
                }
            }
        }
        require(next<=23,"packing");
        seen.resize(1U<<next);
        Set init;
        Mask x=0;
        do {
            init.push_back(x);
            x=(x-free)&free;
        } while (x);
        require(intern(init)==1,"initial boards");
    }
    Returns move(int id,int g) {
        uint64_t key=11*uint64_t(id)+g;
        auto it=memo.find(key);
        if (it!=memo.end()) return it->second;
        require(++stamp!=0,"stamp limit");
        Set todo,backs[10];
        Returns r;
        auto queue=[&](Mask x) {
            if (seen[x]!=stamp) {
                seen[x]=stamp;
                todo.push_back(x);
            }
        };
        auto run=[&](Mask x,int f,int j,int h) {
            for (int n=0;;++n) {
                require(n<50000,"walk limit");
                require(((f+j+parity)&1)==0,"lattice parity");
                Mask bit=1U<<pos[j][f];
                h=(h+(((x^physical)&bit) ? 3 : 1))&3;
                x^=bit;
                f+=DF[h];
                j+=dir*DD[h];
                if (f<lo || f>9) return;
                if (j<0) {
                    backs[f].push_back(x);
                    return;
                }
                if (j==width) {
                    r.outside=true;
                    queue(x);
                    return;
                }
            }
        };
        if (g==10) {
            for (Mask x : bank[id]) queue(x);
        } else {
            int h=heading(parity,dir);
            for (Mask x : bank[id]) run(x,g,0,h);
        }
        int j=width-1,d=(j+parity)&1,h=heading(d,-dir);
        for (size_t i=0; i<todo.size(); ++i)
            for (int f=lo; f<=9; ++f)
                if ((f&1)==d && f-DF[h]>=lo && f-DF[h]<=9)
                    run(todo[i],f,j,h);
        for (int f=lo; f<=9; ++f) r.next[f]=intern(backs[f]);
        memo.emplace(key,r);
        return r;
    }
};

struct Node {
    int id=-1,child[10]={};
};
using Trie=vector<Node>;

// Graph labels for individual tiles: bits 1,0 are parity,start.
// Bit 2 is finish and bit 3 signals a nonempty word.
struct Cuts {
    Half half[2];
    int parity,start,depth=0;
    Graph& graph;
    Trie& tree;
    string prefix;
    Cuts(int low,int b,int s,Graph& g,Trie& t):
        half{Half(low,b,-1),Half(low,b^1,1)},parity(b),start(s),
        graph(g),tree(t) {}
    int visit(int side,int a,int other,int f,int n) {
        require(n<=100,"prefix depth");
        depth=max(depth,n);
        auto r=half[side].move(a,f);
        int i=int(tree.size());
        require(i<2000000,"prefix count");
        tree.emplace_back();
        bool live=false;
        if (!n || r.outside) {
            require(graph.label.size()<1000000,"word limit");
            tree[i].id=int(graph.label.size());
            graph.words.push_back(prefix);
            graph.label.push_back(2*parity+start+4*side+8*(n>0));
            live=true;
        }
        for (int k=1; k<=9; ++k) if (r.next[k]) {
            prefix.push_back(char(48+k));
            int j=visit(1-side,other,r.next[k],k,n+1);
            prefix.pop_back();
            if (j) {
                live=true;
                tree[i].child[k]=j;
            }
        }
        if (!live) tree.pop_back();
        return live ? i : 0;
    }
};

// Pair two tries by moving the head through their shared column.
// Only the search for the cut language uses the optimistic extreme sites.
// Here all actual input colors are retained, including both extremes.
struct Column {
    Graph& graph;
    const Trie& left;
    const Trie& right;
    int d,low;
    void pair(int side,int initial,int x,int l,int r,int depth) {
        require(depth<=100,"column walk limit");
        auto& a=left[l];
        auto& b=right[r];
        if (a.id>=0 && b.id>=0) {
            for (int i : {a.id,b.id})
                require((graph.label[i]>>2&1)==side,"end side");
            int y=low==1 ? (x&30) : ((x>>1)&(d ? 15 : 14));
            graph.edge.push_back({a.id,b.id,initial,y});
        }
        int h=heading(d,side ? -1 : 1);
        for (int f=low; f<=9; ++f) if ((f&1)==d) {
            int i=l,j=r;
            if (side) j=right[j].child[f];
            else i=left[i].child[f];
            if (!(side ? j : i)) continue;
            int bit=1<<(f/2);
            int k=(h+((x&bit) ? 3 : 1))&3;
            int g=f+DF[k],next=DD[k]>0;
            if (g<low || g>9) continue;
            if (next) j=right[j].child[g];
            else i=left[i].child[g];
            if (!(next ? j : i)) continue;
            pair(next,initial,x^bit,i,j,depth+1);
        }
    }
};

Graph tile(int lo,int& cost) {
    Graph g;
    for (int s=0; s<2; ++s) {
        Trie tries[2];
        for (int b=0; b<2; ++b) {
            size_t before=g.label.size();
            Cuts search(lo,b,s,g,tries[b]);
            search.visit(s,1,1,10,0);
            cout<<"cuts "<<lo<<" "<<b<<" "<<s<<" "<<g.label.size()-before
                <<" "<<search.depth<<endl;
        }
        for (int b=0; b<2; ++b) {
            int d=b^1;
            Column col{g,tries[b],tries[d],d,lo};
            for (int x=0; x<(lo==1 ? 16 : 32); ++x) {
                if ((lo==2 || d==0) && (x&1)) continue;
                col.pair(s,x,x,0,0,0);
            }
        }
    }
    cout<<"tile "<<lo<<" "<<g.label.size()<<" "<<g.edge.size();
    int rounds=g.trim();
    cost=max(cost,rounds);
    cout<<" "<<rounds<<" "<<g.label.size()<<" "<<g.edge.size()<<endl;
    return g;
}

// The vertical product can have over a billion candidate vertices.
// Work separately for each start/finish pair and keep two bitmaps of
// live pairs. Step 1 checks compatibility of incoming and outgoing labels.
// Later steps also check the vertices on the other ends of the two arcs.
using U=uint64_t;
using Flags=uint32_t;
int firstBit(U x) {
    require(x!=0,"bit scan");
#ifdef __GNUC__
    return __builtin_ctzll(x);
#else
    int k=0;
    while (!(x&1)) {
        ++k;
        x>>=1;
    }
    return k;
#endif
}
int bitCount(U x) {
#ifdef __GNUC__
    return __builtin_popcountll(x);
#else
    int cnt=0;
    for (; x; x&=x-1) ++cnt;
    return cnt;
#endif
}
struct Link {
    int dst,match,post;
};
struct Vertex {
    vector<Link> arcs[2];              // 0 forward, 1 reverse
    Flags mask[2]={};
    int b,s,t,index;
    bool active;
    string word;
};
struct Layer {
    vector<Vertex> v;
    vector<int> group[2][2][2];
    Layer(const Graph& g,bool tile) {
        v.reserve(g.label.size());
        for (int code : g.label) {
            Vertex z;
            z.b=code>>1&1;
            z.s=code&1;
            z.t=tile ? (code>>2&1) : z.s;
            z.active=tile && (code&8);
            if (tile) z.word=g.words[v.size()];
            auto& a=group[z.b][z.s][z.t];
            z.index=int(a.size());
            a.push_back(int(v.size()));
            v.push_back(std::move(z));
        }
        for (auto [i,j,x,y] : g.edge) {
            require(v[i].b!=v[j].b && v[i].s==v[j].s && v[i].t==v[j].t,
                    "wrong horizontal labels");
            int k=tile ? x : y;
            require(k>=0 && k<32,"mask label");
            v[i].arcs[0].push_back({j,k,y});
            v[j].arcs[1].push_back({i,k,y});
            v[i].mask[0]|=1U<<k;
            v[j].mask[1]|=1U<<k;
        }
    }
};
struct Product {
    const Layer& upper;
    const Layer& lower;
    int s,t;
    vector<size_t> offset;
    vector<int> rows;
    size_t width[2]={};
    vector<U> live,next;
    vector<size_t> keys;

    Product(const Layer& u,const Layer& l,int start,int finish):
        upper(u),lower(l),s(start),t(finish),offset(u.v.size()) {
        for (int b=0; b<2; ++b) width[b]=(l.group[b][s][t].size()+63)/64;
        size_t n=0;
        for (int i=0; i<int(u.v.size()); ++i) {
            auto& x=u.v[i];
            if (x.s!=s || !width[x.b]) continue;
            rows.push_back(i);
            offset[i]=n;
            n+=width[x.b];
            require(n<=60000000,"product bitmap limit");
        }
        live.resize(n);
        next.resize(n);
    }
    void initialize() {
        // For each direction and each label, list the lower-layer
        // vertices supporting that label, as a row of bits.
        vector<U> incidence[2][2][32];
        for (int b=0; b<2; ++b) for (int side=0; side<2; ++side) {
            auto& g=incidence[b][side];
            for (auto& col : g) col.assign(width[b],0);
            for (int j : lower.group[b][s][t]) {
                auto& y=lower.v[j];
                for (Flags f=y.mask[side]; f; f&=f-1)
                    g[firstBit(f)][y.index>>6]|=U(1)<<(y.index&63);
            }
        }
        for (int i : rows) {
            auto& x=upper.v[i];
            for (int side=0; side<2; ++side) {
                auto& dest=side ? next : live;
                for (Flags f=x.mask[side]; f; f&=f-1) {
                    auto& col=incidence[x.b][side][firstBit(f)];
                    for (size_t k=0; k<col.size(); ++k)
                        dest[offset[i]+k]|=col[k];
                }
            }
        }
        for (size_t z=0; z<live.size(); ++z)
            if ((live[z]&=next[z])!=0) keys.push_back(z);
    }
    bool contains(int i,int j) const {
        int k=lower.v[j].index;
        return (live[offset[i]+(k>>6)]>>(k&63))&1;
    }
    bool supported(int i,int j,int side) const {
        auto& y=lower.v[j];
        for (auto a : upper.v[i].arcs[side]) {
            if (!((y.mask[side]>>a.match)&1)) continue;
            for (auto b : y.arcs[side])
                if (a.match==b.match && contains(a.dst,b.dst)) return true;
        }
        return false;
    }
    template<class F> void scan(F work) {
        size_t src=0;
        for (size_t z : keys) {
            while (src+1<rows.size() && offset[rows[src+1]]<=z) ++src;
            int i=rows[src];
            auto& ids=lower.group[upper.v[i].b][s][t];
            int base=int(64*(z-offset[i]));
            next[z]=0;
            for (U f=live[z]; f; f&=f-1) {
                int bit=firstBit(f);
                if (work(i,ids[base+bit])) next[z]|=U(1)<<bit;
            }
        }
    }
    int trim() {
        initialize();
        int rounds=1;
        for (;;) {
            scan([&](int i,int j) {
                return supported(i,j,0) && supported(i,j,1);
            });
            bool changed=false;
            size_t count=0;
            for (size_t z : keys) {
                if (live[z]!=next[z]) changed=true;
                live[z]=next[z];
                if (live[z]) keys[count++]=z;
            }
            if (!changed) return rounds;
            keys.resize(count);
            ++rounds;
        }
    }
    void append(Graph& g,bool terminal) {
        uint64_t n=0;
        for (size_t z : keys) n+=bitCount(live[z]);
        require(g.label.size()+n<10000000,"product vertex limit");
        unordered_map<U,int> id;
        auto key=[](int i,int j) { return (U(i)<<32)|U(j); };
        scan([&](int i,int j) {
            auto& y=lower.v[j];
            id.emplace(key(i,j),int(g.label.size()));
            g.label.push_back(2*y.b+t+4*y.active);
            if (terminal) g.words.push_back(y.word);
            return true;
        });
        require(id.size()==n,"vertex numbering");
        for (auto [ij,src] : id) {
            int i=int(ij>>32),j=int(ij&0xffffffffU);
            for (auto a : upper.v[i].arcs[0]) {
                for (auto b : lower.v[j].arcs[0]) {
                    if (a.match!=b.match || !contains(a.dst,b.dst)) continue;
                    int dst=id.at(key(a.dst,b.dst));
                    g.edge.push_back({src,dst,terminal ? b.match : 0,b.post});
                }
            }
            require(g.edge.size()<20000000,"product arc limit");
        }
    }
};


// In each terminal layer the graph is a disjoint union of simple cycles.
// Print each nonempty one, rooted at its lexicographically least even cut.
// Every token gives a crossing word and input/output of the column on its right.
void printCycles(const Graph& g,int r) {
    int n=int(g.label.size());
    vector<int> in(n),dst(n,-1),pre(n),post(n);
    for (auto [i,j,x,y] : g.edge) {
        require(dst[i]==-1 && !in[j],"terminal degree");
        dst[i]=j;
        in[j]=1;
        pre[i]=x;
        post[i]=y;
    }
    vector<bool> seen(n);
    vector<string> lines;
    int empty=0;
    for (int i=0; i<n; ++i) if (!seen[i]) {
        bool active=g.label[i]>=4;
        int top=-1,len=0;
        for (int j=i; !seen[j]; j=dst[j]) {
            require(in[j] && dst[j]>=0,"missing successor");
            require((g.label[j]>=4)==active,"activity changed");
            require(g.words[j].empty()!=active,"lost word");
            if (active) require(g.words[j].size()%2==1,"not a through passage");
            if ((g.label[j]&2)==0 && (top<0 || g.words[j]<g.words[top])) top=j;
            seen[j]=true;
            ++len;
        }
        require(top>=0,"cut parity");
        if (!active) {
            empty+=len;
            continue;
        }
        require(len==8,"terminal period");
        string line="cycle "+to_string(r)+" "+to_string(1-(g.label[top]&1));
        int j=top;
        for (int k=0; k<len; ++k) {
            require((g.label[j]&3)==((g.label[top]&3)^((k&1)<<1)),"cut labels");
            line+=" "+g.words[j]+","+to_string(pre[j])+","+to_string(post[j]);
            j=dst[j];
        }
        lines.push_back(line);
    }
    cout<<"terminal "<<r<<" "<<empty<<" "<<lines.size()<<"\n";
    sort(lines.begin(),lines.end());
    for (auto& line : lines) cout<<line<<"\n";
}

Graph stacked(const Graph& last,const Layer& row,int r,int& cost,int& active) {
    Layer upper(last,false);
    Graph g;
    int rounds=0;
    cout<<"stack "<<r;
    for (int s=0; s<2; ++s) for (int t=0; t<2; ++t) {
        Product p(upper,row,s,t);
        int k=p.trim();
        rounds=max(rounds,k);
        p.append(g,r>=22);
        cout<<" "<<k;
    }
    cost+=rounds;
    g.normalize();
    require(g.trim()==0,"unfinished product pruning");
    active=int(count_if(g.label.begin(),g.label.end(),[](int i){return i>=4;}));
    cout<<" "<<g.label.size()<<" "<<g.edge.size()<<" "<<active;
    if (r>=22) {
        cout<<endl;
        printCycles(g,r);
        g.words.clear();
        for (auto& a : g.edge) a[2]=0;
        cout<<"quotient "<<r;
    }
    g.fold();
    cout<<" "<<g.label.size()<<" "<<g.edge.size()<<endl;
    return g;
}

int main() {
    int cost=0;
    Layer rows[2]={Layer(tile(1,cost),true),Layer(tile(2,cost),true)};
    Graph g;
    g.label={0,1,2,3};
    for (int i : g.label)
        for (int x=0; x<16; ++x) g.edge.push_back({i,i^2,0,x});
    for (int i=1; i<=23; ++i) {
        int n=0;
        g=stacked(g,rows[(i-1)&1],i,cost,n);
        if (i>=22) require(n==(i==22 ? 8 : 24),"terminal activity");
    }
    cout<<"trim cost "<<cost<<"\n";
    require(cost+7+38<=580,"radius");
    cout<<"PASS\n";
}
