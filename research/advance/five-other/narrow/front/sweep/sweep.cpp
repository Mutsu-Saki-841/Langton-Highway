// A finite horizontal cut proof for the eight-level strip, B=7.
// Build with c++ -O3 -std=c++17 sweep.cpp -o sweep. No external inputs.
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
using Board = uint32_t;
using Boards = vector<Board>;
using Key = uint64_t;
constexpr int DF[] = {1,1,-1,-1}, DD[] = {-1,1,1,-1};  // N E S W
int heading(int oddD, int deltaD) {
    return deltaD == 1 ? (oddD ? 1 : 2) : (oddD ? 3 : 0);
}
struct Returns {
    int next[8] = {};                  // 0 denotes the empty set
    bool outside = false;
};

// One side of a cut, j=0 at the cut. The entrance at j=width is open.
// Heights are 0..7 for odd records, 1..7 for even records.
struct Half {
    int width, lo, first, sign;
    vector<Boards> bank;
    unordered_multimap<Key,int> index;
    unordered_map<Key,Returns> memo;
    vector<unsigned> seen;
    unsigned stamp = 0;
    int intern(Boards& xs) {
        if (xs.empty()) return 0;
        sort(xs.begin(),xs.end());
        xs.erase(unique(xs.begin(),xs.end()),xs.end());
        Key hash = 0;
        for (auto x : xs) hash = (hash+x+1)*0x9e3779b97f4a7c15ULL;
        auto range = index.equal_range(hash);
        for (auto it=range.first; it!=range.second; ++it)
            if (bank[it->second] == xs) return it->second;
        require(bank.size() < 1000000, "set limit");
        int id = int(bank.size());
        index.emplace(hash,id);
        bank.emplace_back();
        bank.back().swap(xs);
        return id;
    }
    Half(int low, int parity, int dir):
        width(low ? 4 : 5), lo(low), first(parity), sign(dir),
        bank(1), seen(1U<<(4*width)) {
        Board allowed = 0;
        for (int j=0; j<width; ++j) {
            int odd = (first+j)&1;
            int mask = lo == 0 ? 7 : (odd ? 15 : 14);
            allowed |= Board(mask)<<(4*j);
        }
        Boards init;
        Board x=0;
        do {
            init.push_back(x);
            x=(x-allowed)&allowed;
        } while (x);
        require(intern(init)==1,"initial set");
    }
    Returns step(int id, int g) {
        Key key = Key(id)*9+g;
        auto it=memo.find(key);
        if (it!=memo.end()) return it->second;
        require(++stamp != 0,"stamp limit");
        Boards todo, backs[8];
        Returns r;
        auto queue = [&](Board x) {
            if (seen[x]!=stamp) {
                seen[x]=stamp;
                todo.push_back(x);
            }
        };
        auto run = [&](Board x, int f, int j, int h) {
            for (int n=0;;++n) {
                require(n<50000,"walk limit");
                require(((f+j+first)&1)==0,"wrong arrival");
                Board bit=1U<<(4*j+f/2);
                h=(h+((x&bit) ? 3 : 1))&3;
                x^=bit;
                f+=DF[h];
                j+=DD[h]*sign;
                if (f<lo || f>7) return;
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
        if (g==8) {                    // start the entire word outside
            for (auto x : bank[id]) queue(x);
        } else {
            int h=heading(first,sign);
            for (auto x : bank[id]) run(x,g,0,h);
        }
        int j=width-1, odd=(first+j)&1, h=heading(odd,-sign);
        for (size_t i=0; i<todo.size(); ++i)
            for (int f=lo; f<=7; ++f)
                if ((f&1)==odd && lo<=f-DF[h] && f-DF[h]<=7)
                    run(todo[i],f,j,h);
        for (int f=lo; f<=7; ++f) r.next[f]=intern(backs[f]);
        memo.emplace(key,r);
        return r;
    }
};
struct Vertex {
    int parity, start, finish;
    string word;
};
struct Cuts {
    Half half[2];
    vector<Vertex>& result;
    int parity, start, depth=0;
    string word;
    Cuts(int low, int b, int s, vector<Vertex>& v):
        half{Half(low,b,-1),Half(low,b^1,1)},result(v),parity(b),start(s) {}
    void visit(int side,int id,int other,int g) {
        require(word.size()<=100,"prefix depth");
        depth=max(depth,int(word.size()));
        auto r=half[side].step(id,g);
        if (g==8 || r.outside) {
            require(result.size()<100000,"word limit");
            result.push_back({parity,start,side,word});
        }
        for (int f=0; f<=7; ++f) if (r.next[f]) {
            word.push_back(char('0'+f));
            visit(1-side,other,r.next[f],f);
            word.pop_back();
        }
    }
};

// Horizontal edges (u,v,input,output). In stacked graphs input is unused.
using Arc = array<int,4>;
struct Graph {
    vector<int> label;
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
                label[cnt++]=label[i];
            }
            if (cnt==n) return rounds;
            size_t k=0;
            for (auto [i,j,x,y] : edge)
                if (in[i] && out[j]) edge[k++]={idx[i],idx[j],x,y};
            label.resize(cnt);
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
                sig[i].push_back(16*cls[j]+y);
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

// Reconcile the two cut words of the column D=d, with mask initial.
// side=0 means on the left. First consume an arrival, then a departure.
int reconcile(int lo, const Vertex& left, const Vertex& right, int initial) {
    const string* a[2]={&left.word,&right.word};
    size_t pos[2]={};
    int d=right.parity,side=left.start,x=initial;
    while (pos[side]<a[side]->size()) {
        int f=(*a[side])[pos[side]++]-'0';
        require((f&1)==d,"column parity");
        int h=heading(d,side ? -1 : 1);
        int bit=1<<(f/2);
        h=(h+((x&bit) ? 3 : 1))&3;
        x^=bit;
        f+=DF[h];
        side=DD[h]>0;
        if (f<lo || f>7 || pos[side]>=a[side]->size()) return -1;
        if ((*a[side])[pos[side]++]!='0'+f) return -1;
    }
    if (pos[1-side]!=a[1-side]->size() || side!=left.finish) return -1;
    return lo ? (x>>1) : (x&(d ? 15 : 14));
}

// Tile labels encode 2*b+s in bits 0,1, t in bit 2, active in bit 3.
Graph tile(int lo, int& cost) {
    vector<Vertex> v;
    for (int b=0; b<2; ++b) for (int s=0; s<2; ++s) {
        Cuts search(lo,b,s,v);
        auto k=v.size();
        search.visit(s,1,1,8);
        cout<<"cuts "<<lo<<" "<<b<<" "<<s<<" "<<v.size()-k
            <<" "<<search.depth<<"\n";
    }
    Graph g;
    vector<int> bucket[2][2][2];
    for (int i=0; i<int(v.size()); ++i) {
        auto& a=v[i];
        g.label.push_back(2*a.parity+a.start+4*a.finish+8*(!a.word.empty()));
        bucket[a.parity][a.start][a.finish].push_back(i);
    }
    for (int i=0; i<int(v.size()); ++i) {
        auto& a=v[i];
        for (int j : bucket[1-a.parity][a.start][a.finish]) {
            for (int x=0; x<(lo ? 16 : 8); ++x) {
                if (lo && v[j].parity==0 && (x&1)) continue;
                int y=reconcile(lo,a,v[j],x);
                if (y>=0) g.edge.push_back({i,j,x,y});
            }
        }
    }
    cout<<"tile "<<lo<<" "<<g.label.size()<<" "<<g.edge.size();
    int rounds=g.trim();
    cost=max(cost,rounds);
    cout<<" "<<rounds<<" "<<g.label.size()<<" "<<g.edge.size()<<"\n";
    return g;
}

Graph stacked(const Graph& old, const Graph& t) {
    Graph g;
    vector<int> group[4],offset,first;
    vector<Arc> extension[4][16];
    for (int i=0; i<int(t.label.size()); ++i) {
        auto& ids=group[t.label[i]&3];
        offset.push_back(int(ids.size()));
        ids.push_back(i);
    }
    for (auto e : t.edge) extension[t.label[e[0]]&3][e[2]].push_back(e);
    for (int k : old.label) {
        first.push_back(int(g.label.size()));
        for (int i : group[k]) {
            int x=t.label[i];
            g.label.push_back((x&2)+(x>>2 & 1)+((x&8) ? 4 : 0));
        }
        require(g.label.size()<10000000,"product vertex limit");
    }
    for (auto [i,j,z,x] : old.edge) {
        for (auto [k,l,p,q] : extension[old.label[i]][x]) {
            require((t.label[l]&3)==old.label[j],"side mismatch");
            g.edge.push_back({first[i]+offset[k],first[j]+offset[l],0,q});
        }
        require(g.edge.size()<10000000,"product edge limit");
    }
    return g;
}

int main() {
    int cost=0;
    Graph t[2]={tile(0,cost),tile(1,cost)};
    Graph last;
    last.label={0,1,2,3};
    for (int i : last.label)
        for (int x=0; x<8; ++x) last.edge.push_back({i,i^2,0,x});
    for (int r=1; r<=9; ++r) {
        Graph g=stacked(last,t[(r-1)&1]);
        cout<<"stack "<<r<<" "<<g.label.size()<<" "<<g.edge.size();
        g.normalize();
        int rounds=g.trim();
        cost+=rounds;
        int active=int(count_if(g.label.begin(),g.label.end(),
                                [](int x){return x>=4;}));
        cout<<" "<<rounds<<" "<<g.label.size()<<" "<<g.edge.size()
            <<" "<<active;
        require(r<8 || active==0,"active terminal cut");
        g.fold();
        cout<<" "<<g.label.size()<<" "<<g.edge.size()<<"\n";
        last=std::move(g);
    }
    cout<<"trim cost "<<cost<<"\n";
    require(cost+5+4<=160,"insufficient radius");
    cout<<"PASS\n";
}
