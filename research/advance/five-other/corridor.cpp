/*
   A narrow diagonal corridor on a union of standard wakes. C++17.
   No input, solver or word-legality filter. Use --detail for all rows.
   An unfinished search is never accepted. Failure raises an exception.
*/
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <set>
#include <stdexcept>
#include <string>
#include <utility>
#include <vector>
using namespace std;
using U = uint64_t;
const string W = "10110000110110000110000110100001011110000100100001111010000100001111010000101100111100110000110010110110";
const string rows[] = {"32211120123", "31122210213", "32102111223", "31201222113"};
constexpr int df[] = {1, 1, -1, -1}, dd[] = {-1, 1, 1, -1};
using Cases = set<pair<int,string>>;

void fields(Cases& out, int b, int start, string colors) {
    out.emplace(b, colors);
    int hi = b + int(colors.size()) - 1;
    for (int a = start; a <= hi; a += 2)
        for (const auto& row : rows) {
            auto u = colors;
            for (int d = max(a,b); d <= min(a+10,hi); ++d) u[d-b] = row[d-a];
            fields(out, b, a+12, u);
        }
}

string exchanged(string s) {
    for (char& c : s) if (c == '1' || c == '2') c ^= 3;
    return s;
}

// A row has at most 6 lattice positions. The row parity is implicit.
// All bits outside the indicated box remain zero.
struct Board {
    U v[2]{};
    bool operator==(const Board& z) const { return v[0]==z.v[0] && v[1]==z.v[1]; }
    bool empty() const { return v[0]==0 && v[1]==0; }
    int bit(int f, int d) const {
        int i = 6*f + d/2;
        return int((v[i/64] >> (i%64)) & 1);
    }
    void flip(int f, int d) {
        int i = 6*f + d/2;
        v[i/64] ^= U(1) << (i%64);
    }
};

// Exact open addressing. A hash collision never identifies two boards.
class Table {
    vector<Board> a;
    bool zero = false;
    static size_t index(Board z, size_t mask) {
        U r = z.v[0] + z.v[1]*0x9e3779b97f4a7c15ULL;
        r = (r^(r>>30))*0xbf58476d1ce4e5b9ULL;
        r = (r^(r>>27))*0x94d049bb133111ebULL;
        return size_t(r^(r>>31)) & mask;
    }
    static bool add(vector<Board>& table, Board z) {
        size_t mask = table.size()-1, k = index(z,mask);
        while (!table[k].empty()) {
            if (table[k] == z) return false;
            k = (k+1)&mask;
        }
        table[k] = z;
        return true;
    }
public:
    size_t size = 0;
    Table() : a(256) {}
    bool insert(Board z) {
        if (z.empty()) {
            if (zero) return false;
            zero = true;
        } else {
            if (4*size >= 3*a.size()) {
                vector<Board> b(2*a.size());
                for (auto w : a) if (!w.empty()) add(b,w);
                a.swap(b);
            }
            if (!add(a,z)) return false;
        }
        ++size;
        return true;
    }
};

// Used ONLY when H=10, b=0, and all eleven lanes are initially white.
// The first arrival at relative height 20 is already on the unmarked side.
// Test the intervals between first arrivals at 20, 24, 28. No departure
// before each of these first arrivals has touched its row or any higher row.
int lock(Board z, int d, int head) {
    unsigned char grid[29][11]{}, before[12][11]{};
    for (int f=0; f<20; ++f)
        for (int i=(f+head)%2; i<=10; i+=2) grid[f][i] = z.bit(f,i);
    int f=20;
    for (int q : {20,24}) {
        int initial = d, dir = head, low = f;
        for (int j=1; j<=12; ++j)
            for (int i=0; i<=10; ++i) before[j-1][i] = grid[q-j][i];
        string w;
        while (f < q+4) {
            if (f<0 || d<0 || d>10 || w.size()>50000) return 0;
            int b=grid[f][d];
            grid[f][d]^=1;
            w += char('0'+b);
            head = (head+1-2*b)&3;
            d += dd[head]; f += df[head]; low = min(low,f);
        }
        if (d<0 || d>10) return 0;
        if (w.size()!=104 || d!=initial || head!=dir ||
            low<q-12 || (W+W).find(w)==string::npos) continue;
        bool ok=true;
        for (int j=1; j<=12; ++j)
            for (int i=0; i<=10; ++i) ok &= before[j-1][i] == grid[q+4-j][i];
        if (ok) return q;
    }
    return 0;
}

struct Result {
    U boards=0, steps=0, at20=0, at24=0;
    int top=0, phase=-1;
};

// An unsuccessful phase is inconclusive. We only use a completed closure.
Result attempt(int H, int b, const string& c, int t, size_t cap) {
    const int L = H==9 ? 12 : 20;
    bool blank10 = H==10 && b==0 && c==string(11,'0');
    Board start;
    for (int f=0; f<L; ++f) for (int d=(f+t+b)%2; d<=H; d+=2) {
        int p = ((f+t-b-d+64)/2)%2;
        if (((c[d]-'0')>>p)&1) start.flip(f,d);
    }
    Table seen;
    seen.insert(start);
    vector<Board> todo{start};
    Result s;
    while (!todo.empty()) {
        Board initial = todo.back();
        todo.pop_back();
        // i is the lower d-coordinate of the entry edge, relative to b.
        // Every upward crossing has even absolute edge label.
        for (int i=b; i<H; i+=2) {
            Board z=initial;
            int f=0, head=t%2, d=i+head, guard=0;
            for (;;) {
                if (++guard > 1000000) return {};
                ++s.steps;
                int bit=z.bit(f,d);
                z.flip(f,d);
                head=(head+1-2*bit)&3;
                f+=df[head]; d+=dd[head];
                if (d<0 || d>H) break; // violated the proposed width
                if (f<0) {
                    if (seen.insert(z)) {
                        if (seen.size>cap) return {};
                        todo.push_back(z);
                    }
                    break;
                }
                s.top=max(s.top,f);
                if (f==L) {
                    if (!blank10) return {};
                    int q=lock(z,d,head);
                    if (q==20) ++s.at20;
                    else if (q==24) ++s.at24;
                    else return {};
                    break;
                }
            }
        }
    }
    s.boards=seen.size;
    s.phase=t;
    return s;
}

Result certify(int H, int b, const string& c) {
    // The order and the resource limits are search hints only.
    for (size_t cap : {300000,12000000}) {
        for (int t=0; t<4; ++t) {
            auto s=attempt(H,b,c,t,cap);
            if (s.phase>=0) return s;
        }
    }
    throw runtime_error("unresolved field H="+to_string(H)+" b="+to_string(b)+" "+c);
}

int main(int argc, char** argv) {
    bool detail = argc>1 && string(argv[1])=="--detail";
    for (int H : {9,10,11}) {
        Cases a;
        for (int b=0;b<=1;++b) fields(a,b,-10+2*b,string(H+1,'0'));
        Result sum;
        int used=0;
        U largest=0;
        for (const auto& [b,c] : a) {
            if (H>9) {
                // Either odd extreme needs some black, either even extreme
                // some white. Swapping y parities changes the phase by two.
                if (c.front()==char('0'+3*(1-b)) ||
                    c.back()==char('0'+3*(1-(H+b)%2)) || exchanged(c)<c) continue;
            }
            auto s=certify(H,b,c);
            if (detail) cout << H << ' ' << b << ' ' << c << ' ' << s.phase << ' '
                << s.boards << ' ' << s.steps << ' ' << s.top << ' '
                << s.at20 << ' ' << s.at24 << '\n';
            ++used;
            sum.boards+=s.boards; sum.steps+=s.steps;
            sum.at20+=s.at20; sum.at24+=s.at24;
            largest=max(largest,s.boards);
            if (s.at20+s.at24==0) sum.top=max(sum.top,s.top);
        }
        cout << "H " << H << " profiles " << a.size() << " tested " << used
             << " boards " << sum.boards << " steps " << sum.steps
             << " largest " << largest << " blocked_peak " << sum.top
             << " locked_at_20 " << sum.at20 << " locked_at_24 " << sum.at24 << endl;
    }
    cout << "PASS" << endl;
}
