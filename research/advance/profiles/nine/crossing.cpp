// A finite nonintersection certificate for nine-legal stretches.
// Standard C++17, no input, caches, probabilistic checks or external libraries.
#include <algorithm>
#include <array>
#include <cstdlib>
#include <iostream>
#include <map>
#include <set>
#include <stdexcept>
#include <string>
#include <utility>
#include <vector>

using namespace std;

namespace {
void check(bool yes) {
    if (!yes) throw runtime_error("certificate check failed");
}

const string marker = "01000010";
const array<string,6> code = {{
    "000111101000010",
    "010000111101000010",
    "1111000010010000111101000010",
    "1100111100110000110010110110101100001101000010",
    "000011011000011000011011",
    "1011000011011000011000011010000101111000010010000111"
    "1010000100001111010000101100111100110000110010110110"
}};
const set<string> triples = {
    "AAB","ABA","ABB","ABC","BAA","BAB","BBA","BBB","BBC","BBD","BCA",
    "BCB","BCC","BCD","BDB","CAA","CAB","CBA","CBB","CBC","CBD","CCA",
    "CCB","CCC","CCD","CDB","CDC","DBA","DBB","DBC","DCA","DCB","DCC"
};

// A pose sends (x,y) to the clockwise rotation by h quarter turns
// followed by translation. The same type with h=0 represents a point.
struct Pose { int x=0, y=0, h=0; };
constexpr int dx[4]={0,1,0,-1}, dy[4]={1,0,-1,0};

Pose mul(Pose p, Pose q) {
    return {p.x + dy[p.h]*q.x + dx[p.h]*q.y,
            p.y - dx[p.h]*q.x + dy[p.h]*q.y, (p.h+q.h)%4};
}
Pose inverse(Pose p) {
    return mul({0,0,(4-p.h)%4},{-p.x,-p.y,0});
}
Pose rel(Pose p, Pose q) { return mul(inverse(p),q); }
bool admissible(Pose p) { return (p.x+p.y+p.h)%2==0; }
bool equal(Pose p, Pose q) { return p.x==q.x && p.y==q.y && p.h==q.h; }
void move_one(Pose &p, int bit) {
    p.h=(p.h+1+2*bit)%4;
    p.x+=dx[p.h]; p.y+=dy[p.h];
}

struct Block { int letter; Pose pose; };
struct Site { Pose point; int first, last; };
struct Relation { int a,b; Pose offset; };

using Loc = pair<int,int>;
using Board = map<Loc,pair<int,int>>;

// last is the color just after the final visit.
bool read_bits(Pose &p, Board &board, const string &s) {
    for (char ch:s) {
        int bit=ch-'0';
        auto put=board.emplace(Loc{p.x,p.y},make_pair(bit,bit));
        auto &colors=put.first->second;
        if (colors.second!=bit) return false;
        colors.second=1-bit;
        move_one(p,bit);
    }
    return true;
}
bool physical(const string &s) {
    Pose p; Board b;
    check(read_bits(p,b,marker));
    for (char ch:s) if (!read_bits(p,b,code[ch-'A'])) return false;
    return true;
}
array<Pose,6> motion;

// A five-block patch is expressed in the frame at the beginning of
// its middle block. The marker preceding the five is not in this board.
struct Patch {
    vector<Block> blocks;
    vector<Site> sites;
    enum { L=48 };
    vector<int> where;
    vector<vector<Block>> later, earlier, between;
    int index(Pose p) const {
        check(abs(p.x)<L && abs(p.y)<L);
        return (p.y+L)*2*L+(p.x+L);
    }
    int find(Pose p) const { return where[index(p)]; }
    explicit Patch(const string &s):where(4*L*L,-1) {
        check(s.size()==5);
        Pose p=inverse(mul(motion[s[0]-'A'],motion[s[1]-'A']));
        Board b;
        for (char ch:s) {
            int a=ch-'A';
            blocks.push_back({a,p});
            check(read_bits(p,b,code[a]));
        }
        check(equal(blocks[2].pose,{}));
        for (const auto &it:b) {
            Pose z{it.first.first,it.first.second,0};
            where[index(z)]=int(sites.size());
            sites.push_back({z,it.second.first,it.second.second});
        }
    }
};
array<vector<Patch>,6> patches;

// All poses of one block which switch the origin's bit from c to 1-c.
// A translation to the specified site and the parity test follow later.
array<vector<Block>,2> switches;

constexpr int R=11;
bool near_pose(Pose g) { return abs(g.x)<=R && abs(g.y)<=R; }
struct Table {
    enum { S=2*R+1 };
    vector<unsigned char> data;
    explicit Table(bool value=false):data(6*6*S*S*4,value) {}
    int index(int a,int b,Pose g) const {
        return (((a*6+b)*S+(g.x+R))*S+(g.y+R))*4+g.h;
    }
    bool contains(int a,int b,Pose g) const {
        return !near_pose(g) || data[index(a,b,g)];
    }
    bool contains(Relation w) const { return contains(w.a,w.b,w.offset); }
    void put(int a,int b,Pose g,bool val=true) {
        if (near_pose(g)) data[index(a,b,g)]=val;
    }
    void put(Relation w,bool val=true) { put(w.a,w.b,w.offset,val); }
};

vector<Relation> pairs;
Table internal; // relations at temporal gaps >=2 inside an H run
bool export_tables=false;
vector<string> exported;

// Optional output for the separate Python checker. One bit for each
// admissible pose, in the order in generate(), high bit first.
void emit(const Table &t,bool only_h) {
    if (!export_tables) return;
    string row;
    int number=0,value=0;
    for (auto w:pairs) {
        if (only_h && (w.a>=4 || w.b>=4)) continue;
        value=2*value+int(t.contains(w));
        if (++number%4==0) {
            row.push_back("0123456789abcdef"[value]);
            value=0;
        }
    }
    check(number%4==0);
    exported.push_back(row);
}

// Anchor coordinates are doubled to keep all tests integral.
Pose anchor(int k,Pose p) {
    const Pose delta = k<4 ? Pose{1,-5,0} :
                       k==4 ? Pose{-1,-1,0} : Pose{-4,0,0};
    return mul({2*p.x,2*p.y,p.h},delta);
}
int det(Pose a,Pose b,Pose c) {
    return (b.x-a.x)*(c.y-a.y)-(b.y-a.y)*(c.x-a.x);
}
bool crosses(Relation w) {
    Pose a=anchor(w.a,{}), b=anchor(w.a,motion[w.a]);
    Pose c=anchor(w.b,w.offset), d=anchor(w.b,mul(w.offset,motion[w.b]));
    if (max(a.x,b.x)<min(c.x,d.x) || max(c.x,d.x)<min(a.x,b.x) ||
        max(a.y,b.y)<min(c.y,d.y) || max(c.y,d.y)<min(a.y,b.y)) return false;
    return det(a,b,c)*det(a,b,d)<=0 && det(c,d,a)*det(c,d,b)<=0;
}

void generate() {
    for (int k=0;k<6;k++) {
        Board board;
        check(read_bits(motion[k],board,code[k]));
        for (const auto &it:board) if (it.second.first!=it.second.second) {
            for (int h=0;h<4;h++) {
                Pose g=mul({0,0,h},{-it.first.first,-it.first.second,0});
                switches[it.second.first].push_back({k,g});
            }
        }
        for (Pose p:{anchor(k,{}),anchor(k,motion[k])})
            check(max(abs(p.x),abs(p.y))<=8);
    }
    check(equal(motion[4],{0,-2,0}) && equal(motion[5],{-2,2,0}));
    cout<<"Short H words (3,4,5,6)";
    for (int length=3;length<=6;length++) {
        int total=0;
        for (int mask=0;mask<(1<<(2*length));mask++) {
            string s;
            for (int i=0;i<length;i++) s.push_back(char('A'+((mask>>(2*i))&3)));
            bool ok=true;
            for (int i=0;i+3<=length;i++)
                if (!triples.count(s.substr(i,3))) ok=false;
            if (!ok || !physical(s)) continue;
            total++;
            if (length==5) patches[s[2]-'A'].emplace_back(s);
            Pose end;
            for (int i=0;i<length-1;i++) end=mul(end,motion[s[i]-'A']);
            internal.put(s[0]-'A',s.back()-'A',end);
        }
        cout<<" "<<total;
    }
    cout<<"\n";
    for (int k=4;k<6;k++) patches[k].emplace_back(string(5,char('A'+k)));
    for (int a=0;a<6;a++) for (int b=0;b<6;b++)
        for (int x=-R;x<=R;x++) for (int y=-R;y<=R;y++) for (int h=0;h<4;h++)
            if (admissible({x,y,h})) pairs.push_back({a,b,{x,y,h}});
    check(pairs.size()==38088);
    cout<<"Near relations "<<pairs.size()<<", intersecting "
        <<count_if(pairs.begin(),pairs.end(),crosses)<<"\n";
}

// The unrestricted adjacency alternative deliberately allows every
// letter after a, irrespective of the actual dictionary.
bool same_run(int a,int b,Pose g) {
    if (a<4 && b<4) return equal(g,motion[a]) || internal.contains(a,b,g);
    if (a!=b || g.h!=0) return false;
    if (a==4) return g.x==0 && g.y<0 && g.y%2==0;
    return g.x==-g.y && g.y>0 && g.y%2==0;
}

enum class Task { Interior, Later, Earlier, Between };

// For each site of patch p, list single blocks m in p coordinates
// meeting the first half of the required relation tests.
void prepare(Patch &p,Task task,const Table &mid) {
    bool before=task==Task::Earlier;
    auto &lists=before?p.earlier:task==Task::Between?p.between:p.later;
    lists.assign(p.sites.size(),{});
    for (size_t i=0;i<p.sites.size();i++) {
        const Site &z=p.sites[i];
        for (Block m:switches[before?1-z.first:z.last]) {
            m.pose.x+=z.point.x; m.pose.y+=z.point.y;
            if (!admissible(m.pose)) continue;
            bool ok=true;
            int start=task==Task::Interior?2:0;
            for (int j=start;j<5;j++) {
                auto a=p.blocks[j];
                if (before) {
                    ok=same_run(m.letter,a.letter,rel(m.pose,a.pose));
                } else {
                    Pose g=rel(a.pose,m.pose);
                    ok=task==Task::Between?mid.contains(a.letter,m.letter,g):
                       same_run(a.letter,m.letter,g);
                }
                if (!ok) break;
            }
            if (ok) lists[i].push_back(m);
        }
    }
}

bool after_to(const vector<Block> &list,const Patch &t,Pose e,
              const Table &table,bool interior) {
    for (auto m:list) {
        bool ok=true;
        for (int j=0;j<(interior?3:5);j++) {
            auto a=t.blocks[j];
            Pose g=rel(m.pose,mul(e,a.pose));
            ok=interior?same_run(m.letter,a.letter,g):table.contains(m.letter,a.letter,g);
            if (!ok) break;
        }
        if (ok) return true;
    }
    return false;
}
bool before_from(const vector<Block> &list,const Patch &p,Pose e,const Table &live) {
    for (auto m:list) {
        bool ok=true;
        auto q=mul(e,m.pose);
        for (auto a:p.blocks) {
            if (!live.contains(a.letter,m.letter,rel(a.pose,q))) { ok=false; break; }
        }
        if (ok) return true;
    }
    return false;
}

// p is earlier than t. e is the middle pose of t in the frame of p.
// Each conflict requires at least one odd switch in the time gap.
bool possible(Relation w,bool interior,const Table &live,const Table *mid) {
    Pose e=w.offset;
    for (const Patch &p:patches[w.a]) for (const Patch &t:patches[w.b]) {
        bool ok=true;
        if (interior) {
            for (int i=2;i<5 && ok;i++) for (int j=0;j<=2;j++) {
                if (i==2 && j==2) continue;
                auto a=p.blocks[i], b=t.blocks[j];
                if (!same_run(a.letter,b.letter,rel(a.pose,mul(e,b.pose)))) {
                    ok=false; break;
                }
            }
            if (!ok) continue;
        }
        for (size_t j=0;j<t.sites.size();j++) {
            auto z=t.sites[j];
            int i=p.find(mul(e,z.point));
            if (i<0 || p.sites[i].last==z.first) continue;
            if (after_to(p.later[i],t,e,live,interior)) continue;
            if (!interior && before_from(t.earlier[j],p,e,live)) continue;
            if (mid && after_to(p.between[i],t,e,*mid,false)) continue;
            ok=false;
            break;
        }
        if (ok) return true;
    }
    return false;
}
void prove_interior() {
    vector<Relation> todo;
    for (auto w:pairs) if (w.a<4 && w.b<4 && !internal.contains(w)) todo.push_back(w);
    cout<<"Interior exclusions";
    for (;;) {
        cout<<" "<<todo.size()<<flush;
        for (int a=0;a<4;a++) for (auto &p:patches[a])
            prepare(p,Task::Interior,internal);
        vector<Relation> next,added;
        for (auto w:todo) {
            if (possible(w,true,internal,nullptr)) added.push_back(w);
            else next.push_back(w);
        }
        if (added.empty()) break;
        for (auto w:added) internal.put(w);
        todo.swap(next);
    }
    cout<<"\n";
    for (auto w:pairs) if (w.a<4 && w.b<4 && crosses(w)) check(!internal.contains(w));
    emit(internal,true);
}

// Remove positions which cannot occur between two distinct regular
// runs far from transitions. Updating is synchronous throughout.
Table reduce(const Table *mid) {
    Table live(true);
    for (auto &group:patches) for (auto &p:group) {
        prepare(p,Task::Later,internal);
        prepare(p,Task::Earlier,internal);
        if (mid) prepare(p,Task::Between,*mid);
    }
    cout<<(mid?"Arbitrary separation":"Candidate computation");
    for (int pass=0;pass<4;pass++) {
        Table next=live;
        for (auto w:pairs) {
            if (!live.contains(w) || (mid && mid->contains(w))) continue;
            if (!possible(w,false,live,mid)) next.put(w,false);
        }
        live=std::move(next);
        if (mid) emit(live,false);
        size_t n=0,c=0;
        for (auto w:pairs) if (live.contains(w)) {
            n++;
            if (crosses(w)) c++;
        }
        cout<<" "<<n<<"/"<<c<<flush;
    }
    cout<<"\n";
    return live;
}
} // namespace

int main(int argc,char **argv) {
    export_tables=argc==2 && string(argv[1])=="--tables";
    check(argc==1 || export_tables);
    generate();
    prove_interior();
    Table candidate=reduce(nullptr);
    Table result=reduce(&candidate);
    for (auto w:pairs) {
        check(!result.contains(w) || candidate.contains(w));
        if (crosses(w)) check(!candidate.contains(w));
    }
    for (const string &row:exported) cout<<"@"<<row<<"\n";
    cout<<"PASS\n";
}

