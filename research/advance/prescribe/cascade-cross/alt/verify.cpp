// Stand-alone checker for the alternative-wave seeds. C++17, stdin/stdout.
// No word list or external trajectory engine is needed.
#include <algorithm>
#include <array>
#include <cstdlib>
#include <iostream>
#include <map>
#include <sstream>
#include <stdexcept>
#include <string>
#include <utility>
#include <vector>

using namespace std;
namespace {
const string W =
    "1011000011011000011000011010000101111000010010000111"
    "1010000100001111010000101100111100110000110010110110";
constexpr int MAXE=3000000, R=2048, B=2*R, M=(1<<20)-1;
int phase[M+1];
struct Point {
    int x=0, y=0;
    Point operator+(Point b) const {return {x+b.x,y+b.y};}
    Point operator-(Point b) const {return {x-b.x,y-b.y};}
    Point operator*(int q) const {return {x*q,y*q};}
    int dot(Point b) const {return x*b.x+y*b.y;}
    bool operator==(Point b) const {return x==b.x && y==b.y;}
    bool operator!=(Point b) const {return !(*this==b);}
};
const Point dir[]={{0,1},{1,0},{0,-1},{-1,0}};
const Point normal[]={{-1,-1},{-1,1},{1,1},{1,-1}};
struct Span {int a,b,P,p;};
void need(bool ok,const char* msg) {if(!ok) throw runtime_error(msg);}
int read_int(istringstream& in,int lo,int hi) {
    int v=0;
    need(bool(in>>v) && lo<=v && v<=hi,"input bound");
    return v;
}
int bits(const string& text,int i) {
    int z=0;
    for(int j=0;j<20;++j) z=2*z+text[i+j]-'0';
    return z;
}
void init() {
    need(W.size()==104,"W length");
    fill(phase,phase+M+1,-1);
    for(int j=0;j<104;++j) {
        int c=bits(W+W,j);
        need(phase[c]<0,"nonunique phase");
        phase[c]=j;
    }
}
// In a finite replay every visited site must be in this array. Board
// lookups for the infinite-tail test may use exterior sites, all white.
unsigned char ink[B][B];
bool fits(Point z) {return -R<=z.x && z.x<R && -R<=z.y && z.y<R;}
unsigned char& at(Point z) {
    need(fits(z),"replay outside array");
    return ink[z.x+R][z.y+R];
}
int color(Point z) {return fits(z)?at(z):0;}
struct Run {
    array<Point,3> sites;
    vector<Point> pos;
    vector<int> face;
    string word;
    vector<Span> spans;
    vector<pair<int,int>> finite;
    map<int,int> hist;
    int E,c,D,f,T,nonword=0;
    Point d;
    explicit Run(const string& line) {
        istringstream in(line);
        for(auto &z:sites) z={read_int(in,-R,R-1),read_int(in,-R,R-1)};
        E=read_int(in,1,MAXE);
        d=normal[read_int(in,0,3)];
        c=read_int(in,1,E);
        D=read_int(in,4,512);
        need(D%4==0,"height");
        f=read_int(in,0,103);
        spans.resize(read_int(in,1,64));
        T=E+26*D;
        need(26*D>=265,"standard macroperiod");
        int last=0;
        for(auto& s:spans) {
            s.a=read_int(in,last,E);
            s.b=read_int(in,s.a,E);
            s.P=read_int(in,265,E);
            s.p=read_int(in,20,s.P);
            need(s.b-s.a>=2*s.P && s.P%s.p==0,"period size");
            last=s.b;
        }
        string rest;
        need(!(in>>rest),"extra fields");
        for(int i=0;i<3;++i) {
            need(i==2?d.dot(sites[i])<c:d.dot(sites[i])>=c+D,"seed side");
            for(int j=0;j<i;++j) need(sites[i]!=sites[j],"repeated seed");
        }
    }
    void simulate() {
        for(Point z:sites) {need(at(z)==0,"dirty board");at(z)=1;}
        pos.resize(T+1);face.resize(T+1);word.resize(T);
        for(int t=0;t<T;++t) {
            auto& cell=at(pos[t]);
            word[t]=char('0'+cell);
            face[t+1]=(face[t]+(cell?3:1))%4;
            cell^=1;
            pos[t+1]=pos[t]+dir[face[t+1]];
        }
        for(Point z:sites)
            need(find(pos.begin(),pos.begin()+E,z)!=pos.begin()+E,"untouched before entry");
        need(word[E-1]!=W[(f+103)%104],"not the first matching suffix");
        for(int i=E;i<T;++i) need(word[i]==W[(f+i-E)%104],"terminal phase");
        const int u=T-104;
        const Point delta=pos[T]-pos[u];
        need(face[u]==face[T] && abs(delta.x)==2 && abs(delta.y)==2,"terminal drift");
        int limit=0;
        for(int i=0;i<T;++i) limit=max(limit,pos[i].dot(delta));
        for(Point z:sites) limit=max(limit,z.dot(delta));
        // C_before(z) and C_after(z+delta) must agree on F+N*delta.
        // Repeated visits within F count with their actual parity.
        vector<pair<Point,int>> checks;
        for(int i=u;i<T;++i)
            for(Point z=pos[i];z.dot(delta)<=limit;z=z+delta)
                checks.emplace_back(z,color(z+delta));
        for(int i=u;i<T;++i) at(pos[i])^=1;
        for(auto [z,b]:checks) need(color(z)==b,"permanence");
        for(int i=0;i<T;++i) at(pos[i])=0;
    }
    void matches() {
        // Right-to-left runs of unique 20-letter phases. No finite
        // matching interval may merge into the terminal phase at E.
        int code=bits(word,E), right=E, old=phase[code];
        need(old==f,"end phase");
        for(int i=E-1;i>=-1;--i) {
            int now=-1;
            if(i>=0) {
                code=(code>>1)|((word[i]-'0')<<19);
                now=phase[code];
            }
            if(now<0 || (now+1)%104!=old) {
                if(old>=0) {
                    if(right==E) need(i==E-1,"earlier tail");
                    else if(right+20-(i+1)>=46) finite.emplace_back(i+1,right+20);
                }
                right=i;
            }
            old=now;
        }
        reverse(finite.begin(),finite.end());
    }
    void side(int a,int b,bool upper) const {
        for(int i=a;i<b;++i)
            need(upper?d.dot(pos[i])>=c+D:d.dot(pos[i])<c,"non-strict end");
    }
    void nonstandard(const string& w,int k) {
        int p=int(w.size());
        string v=w;
        while(int(v.size())<p+265) v+=w;
        int bad=0;
        for(int i=0;i<p;++i) {
            int j=phase[bits(v,i)];
            if(j<0) {++bad;continue;}
            int l=20;
            while(l<265 && v[i+l]==W[(j+l)%104]) ++l;
            need(l<265,"cyclic standard factor too long");
            if(l>=46) hist[l]+=k;
            else ++bad;
        }
        need(bad>0,"nonpositive rate");
        nonword+=p*k;
    }
    void geometry() {
        bool upper=false;
        int last=0;
        for(auto [a,b,P,p]:spans) {
            side(last,a+P,upper);side(b-P,b,!upper);
            Point step=d*(upper?-(D/2):D/2);
            string w=word.substr(a,p);
            need((w+w).find(w,1)==size_t(p),"imprimitive");
            for(int i=a;i<=b-p;++i) {
                if(i<b-p) need(word[i]==word[i+p],"periodic letters");
                need(face[i]==face[i+p] && (pos[i+p]-pos[i])*(P/p)==step,
                     "primitive displacement");
            }
            if(p==104) {
                need((W+W).find(w)!=string::npos && P==26*D,"standard crossing");
                need(b-a+1>=1412 && binary_search(finite.begin(),finite.end(),make_pair(a,b)),
                     "maximal standard crossing");
            } else {
                nonstandard(w,P/p);
            }
            last=b;upper=!upper;
        }
        need(nonword>0,"only W");
        side(last,T,upper);
    }
    void print(int index) const {
        vector<int> L;
        for(auto [a,b]:finite) L.push_back(b-a);
        sort(L.begin(),L.end());
        cout<<index<<' '<<E<<' '<<f<<' '<<nonword<<' '<<L.size();
        for(int t:L) cout<<' '<<t;
        cout<<' '<<hist.size();
        for(auto [l,t]:hist) cout<<' '<<l<<' '<<t;
        cout<<'\n';
    }
};
}
int main() {
    int id=0;
    try {
        init();
        string line;
        while(getline(cin,line)) {
            Run row(line);
            row.simulate();
            row.matches();
            row.geometry();
            row.print(id++);
        }
        need(id>0 && cin.eof() && bool(cout),"file error");
    } catch (const exception& e) {
        cerr<<"row "<<id<<": "<<e.what()<<'\n';
        return 1;
    }
    return 0;
}
