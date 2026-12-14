// C++17. Input: a list of Cartesian x y cells and a proposed entry time.
// Neither the template words nor the parameter formulas are imported.
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <limits>
#include <set>
#include <stdexcept>
#include <string>
#include <utility>
#include <vector>

using Cell = std::pair<int,int>;
using i64 = std::int64_t;

static void require(bool ok, const char* what) {
    if(!ok) throw std::runtime_error(what);
}

static const std::string W =
    "1011000011011000011000011010000101111000010010000111"
    "1010000100001111010000101100111100110000110010110110";

struct Grid {
    int fmin=-64, fmax=64, dmin=-64, dmax=64;
    std::size_t pitch=0;
    std::vector<unsigned char> black;
    explicit Grid(const std::set<Cell>& cells) {
        for(auto [x,y]: cells) {
            fmin=std::min(fmin,x+y-64);
            fmax=std::max(fmax,x+y+64);
            dmin=std::min(dmin,x-y-64);
            dmax=std::max(dmax,x-y+64);
        }
        pitch=fmax-fmin+1;
        std::size_t rows=dmax-dmin+1;
        require(rows<=(std::size_t(1)<<29)/pitch, "example outside dense replay limit");
        black.resize(pitch*rows);
        for(auto [x,y]: cells) black[index(x,y)]=1;
    }
    bool inside(int x,int y) const {
        return x+y>=fmin && x+y<=fmax && x-y>=dmin && x-y<=dmax;
    }
    std::size_t index(int x,int y) const {
        return (x-y-dmin)*pitch+(x+y-fmin);
    }
};

int main(int argc,char** argv) {
    require(argc==3, "usage: compact-replay board.txt E");
    i64 E=std::stoll(argv[2]);
    require(0<E && E<std::numeric_limits<i64>::max()-200, "invalid E");
    std::ifstream in(argv[1]);
    require(in.good(),"missing file");
    int x=0,y=0,R=0;
    std::set<Cell> cells;
    while(in>>x) {
        require(bool(in>>y), "missing y");
        require(std::abs(i64(x))<=100000000 && std::abs(i64(y))<=100000000,"coordinate too large");
        require(cells.emplace(x,y).second, "duplicate cell");
        R=std::max({R,std::abs(x),std::abs(y)});
    }
    require(in.eof() && !cells.empty(),"bad seed");
    Grid field(cells);
    std::array<int,32> ok5{};
    std::array<int,64> ok6{};
    std::set<std::string> prefixes;
    require(W.size()==104,"wrong W length");
    for(int i=0;i<104;++i) {
        std::string w=(W+W).substr(i,20);
        prefixes.insert(w);
        ok5[std::stoi(w.substr(0,5),nullptr,2)]=1;
        ok6[std::stoi(w.substr(0,6),nullptr,2)]=1;
    }
    require(prefixes.size()==104,"phases not separated");
    std::vector<unsigned char> before;
    Cell start,dir;
    std::set<Cell> seen;
    int u=0,v=1,z=0;
    x=y=0;
    i64 n5=0,n6=0;
    for(i64 t=0;t<E+106;++t) {
        if(t==E+2) {
            before=field.black;
            start={x,y};
            dir={u,v};
        }
        if(t>=E+2) seen.emplace(x,y);
        require(field.inside(x,y),"finite prefix leaves the checked grid");
        auto& site=field.black[field.index(x,y)];
        const int bit=site;
        site^=1;
        z=((z<<1)|bit)&63;
        if(t>=4 && t-4<E) n5+=1-ok5[z&31];
        if(t>=5 && t-5<E) n6+=1-ok6[z];
        if(t>=E-1) {
            const bool match=bit==W[(t-E+102)%104]-'0';
            require(match==(t>=E),"wrong predicted entry or phase");
        }
        int nu=bit ? -v : v;
        v=bit ? u : -u;
        u=nu;
        x+=u;
        y+=v;
    }
    int dx=x-start.first,dy=y-start.second;
    require(Cell(u,v)==dir && std::abs(dx)==2 && std::abs(dy)==2,"wrong displacement");
    // Since the footprint advances along a diagonal, it never comes
    // back to this finite box after crossing its boundary. All cells
    // outside have been white throughout the simulated prefix.
    i64 reads=0;
    for(auto [a,b]: seen) {
        while(field.inside(a,b)) {
            int s=before[field.index(a,b)];
            a+=dx;
            b+=dy;
            int r=field.inside(a,b)?field.black[field.index(a,b)]:0;
            require(s==r,"infinite-tail comparison failed");
            ++reads;
        }
    }
    std::cout<<"mass "<<cells.size()<<" radius "<<R<<" E "<<E
             <<" N5 "<<n5<<" N6 "<<n6<<" N6-7N5 "<<n6-7*n5
             <<" tail comparisons "<<reads<<" PASS\n";
}

