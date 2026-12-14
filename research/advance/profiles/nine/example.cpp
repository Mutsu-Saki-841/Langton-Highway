// Optional independent literal replay of the large example.
// Usage: python spiral.py --program | ./example
//        python spiral.py --short | ./example --short
#include <algorithm>
#include <cstdint>
#include <iostream>
#include <set>
#include <stdexcept>
#include <string>
#include <unordered_map>
#include <vector>

using namespace std;
namespace {
const string w="1011000011011000011000011010000101111000010010000111"
               "1010000100001111010000101100111100110000110010110110";
void check(bool ok) {
    if (!ok) throw runtime_error("example replay failed");
}
struct Square {
    uint64_t seen=0, black=0;
};
struct Ant {
    // For the alternate seam, use westward progress instead of north.
    int h=0,x=0,y=0,t=0,mass=0,high=0,n9=0,last_bad=-1;
    bool alternate=false;
    int progress() const { return alternate?-x:y; }
    unordered_map<uint64_t,Square> board;
    vector<unsigned char> good21,good9;
    vector<int> lengths;
    int tail=0;
    unsigned mask=0;
    Ant():good21(1<<21), good9(1<<9) {
        set<int> prefixes;
        for (size_t j=0;j<104;j++) {
            int u=0;
            for (int k=1;k<=21;k++) {
                u=u*2+w[(j+k-1)%104]-'0';
                if (k==9) good9[u]=1;
                if (k==20) prefixes.insert(u);
                if (k==21) good21[u]=1;
            }
        }
        check(prefixes.size()==104);
    }
    void feed(int b) {
        // A 64-bit word per bit plane in each occupied 8 by 8 square.
        uint32_t a=uint32_t(x), d=uint32_t(y);
        auto &s=board[(uint64_t(a>>3)<<32)+(d>>3)];
        uint64_t bit=uint64_t(1)<<((a&7)+8*(d&7));
        if (!(s.seen&bit)) {
            s.seen|=bit;
            if (b) { s.black|=bit; mass++; }
        }
        check(bool(s.black&bit)==bool(b));
        s.black^=bit;
        high=max(high,progress());
        h=(h+1+2*b)%4;
        x+=(h==1)-(h==3);
        y+=(h==0)-(h==2);
        t++;
        mask=(2*mask+b)&((1<<21)-1);
        if (t>=9 && !good9[mask&511]) n9++;
        if (t<21) return;
        if (good21[mask]) { tail++; return; }
        last_bad=t-21;
        if (tail+20>=149) lengths.push_back(tail+20);
        tail=0;
    }
    void run(const string &s) {
        for (char c:s) {
            check(c=='0'||c=='1');
            feed(c-'0');
        }
    }
};
} // namespace

int main(int argc,char **argv) {
    string s;
    int count,n=0;
    Ant a;
    const bool alt=argc==2 && string(argv[1])=="--short";
    check(alt || argc==1);
    // Start east before the deletion. The main cut omits one bit,
    // the alternate example omits exactly sixteen.
    a.alternate=alt;
    a.h=1;
    for (int i=0;i<(alt?16:1);i++) a.h=(a.h+1+2*(w[i]-'0'))%4;
    while (cin>>s>>count) {
        check(count>0);
        ++n;
        while (count--) a.run(s);
    }
    check(cin.eof() && n==(alt?24:35) && a.h==(alt?3:0));
    const int initial_y=a.progress(), max_y=a.high;
    int size=0;
    for (int j=0;j<17;j++) {
        int old_x=a.x,old_y=a.y;
        if (j==16) {
            check(a.progress()-1>max_y);
            size=a.mass;
        }
        a.run(w);
        check(a.x==old_x-2 && a.y==old_y+(alt?-2:2) && a.h==(alt?3:0));
    }
    // W has relative y range [-1,4], so future copies only need the
    // preceding two. Independently recover that range by a bare replay.
    Ant unit;
    unit.run(w);
    check(unit.high==4 && a.mass==size);
    int h=0,y=0,low=0;
    for (char c:w) {
        low=min(low,y);
        h=(h+1+2*(c-'0'))%4;
        y+=(h==0)-(h==2);
    }
    check(low==-1 && initial_y+32-1>max_y);
    check(a.n9==(alt?1:3) && a.last_bad+1==(alt?5000000:18937323) && a.tail>=104*16);
    if (alt) check(a.lengths==vector<int>({149}));
    else check(a.lengths==vector<int>({1724,1782,1893}));
    cout<<"Literal replay "<<a.t<<" steps, initial black cells "<<a.mass<<"\n";
    cout<<"N9 "<<a.n9<<", E "<<a.last_bad+1<<", finite lengths";
    for (int len:a.lengths) cout<<" "<<len;
    cout<<"\nPASS\n";
}

