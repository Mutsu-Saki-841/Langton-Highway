// Recompute only the active sites. One CPU, C++17, no third-party libraries.
// Usage: profiles jobs.txt values.txt
#include <algorithm>
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>
using namespace std;

const string W =
    "1011000011011000011000011010000101111000010010000111"
    "1010000100001111010000101100111100110000110010110110";
constexpr int P=104, side=8192, half=side/2, center=half*(side+1);
constexpr int lim=1<<20;
int8_t phase[lim];
uint8_t length20[lim];
uint64_t last64;
int64_t steps=0;
void expect(bool b, const char *msg) { if(!b) throw logic_error(msg); }

int encode(int x, int y) {
    expect(abs(x)<half-1 && abs(y)<half-1, "seed outside plane");
    return center+x+side*y;
}
int X(int p) {return p%side-half;}
int Y(int p) {return p/side-half;}
int level(int p, int axis) {
    return (axis<0?-1:1)*(X(p)+(abs(axis)==1?Y(p):-Y(p)));
}
void language() {
    expect(W.size()==P, "word length");
    fill_n(phase,lim,-1);
    for(int k=1;k<=20;k++)for(int i=0;i<P;i++) {
        int u=0;
        for(int j=0;j<k;j++) u=2*u+W[(i+j)%P]-'0';
        int n=1<<(20-k);
        fill_n(length20+u*n,n,uint8_t(k));
        if(k==20) {
            expect(phase[u]<0, "nonunique phase");
            phase[u]=int8_t(i);
        }
    }
    for(char c:W) last64=last64*2+(c-'0');
}
struct Gate {
    int axis,mask,c;
    void validate(int p,int q,int m)const {
        if(!mask) { expect(!axis&&!c, "missing gate"); return; }
        expect((abs(axis)==1||abs(axis)==2) && c>=11, "gate");
        expect(mask>=1 && mask<(1<<m),"mask");
        for(int i=0;i<m;i++) {
            int h=level(i==0?p:q,axis);
            expect((mask>>i&1)?h>=c+4:h<=c-11, "non-outward gate");
        }
    }
    int at(int p)const {
        if(!mask)return 0;
        int h=level(p,axis);
        expect(h<=c-11||h>=c+14, "mark on gate");
        return int(h>c);
    }
};

struct Replay {
    vector<uint8_t> grid, bits;
    vector<int> pos, lengths[4];
    Replay():grid(side*side){}
    int entry(int p,int q,int m) {
        pos.clear();bits.clear();
        if(m>=1)grid[p]=1;
        if(m==2)grid[q]=1;
        int z=center,h=3,first=-1,second=-1,s=-1,cert=-1,last=-2*P;
        const int delta[]={1,-side,-1,side};
        uint64_t roll=0;
        for(int t=1;;t++) {
            expect(t<2000000 && z>side && z<side*side-side &&
                   z%side>0 && z%side<side-1, "open trajectory");
            if(m && z==p && first<0)first=t-1;
            if(m==2 && z==q && second<0)second=t-1;
            pos.push_back(z);
            int b=grid[z];grid[z]^=1;
            bits.push_back(uint8_t(b));
            h=(h+1+2*b)&3; z+=delta[h];
            roll=roll*2+b;
            if(t<P || roll!=last64)continue;
            bool word=true;
            for(int i=0;i<P-64;i++)if(bits[t-P+i]!=W[i]-'0'){word=false;break;}
            if(!word)continue;
            if(t!=last+P) {
                s=t-P;
                int dx=X(z)-X(pos[s]),dy=Y(z)-Y(pos[s]);
                expect(abs(dx)==2&&abs(dy)==2,"period shift");
                int a=(dx>0?1:-1)*(dx==dy?1:2);
                int old=0;
                if(m)old=max(old,level(p,a));
                if(m==2)old=max(old,level(q,a));
                for(int j=0;j<s;j++)old=max(old,level(pos[j],a));
                int u=level(pos[s],a);
                for(int j=s;j<t;j++)
                    expect(level(pos[j],a)>=u && level(pos[j],a)<=u+10,
                           "phase-zero footprint");
                // The first period entirely above the original field and
                // at least two periods into the run must itself be verified.
                int b=max(2,1+(old-u)/4);
                expect(u+4*b>old,"entry barrier");
                cert=s+(b+1)*P;
            }
            last=t;
            if(t>=cert)break;
        }
        expect(!m||first>=0,"missing first site");
        expect(m<2||second>first,"second site out of order");
        for(int u:pos)grid[u]=0;
        steps+=pos.size();
        int e=s;
        while(e && bits[e-1]==bits[e-1+P])--e;
        return e;
    }
    void process(ostream& out,int m,int x,int y,int u,int v, Gate a, Gate b) {
        int p=encode(x,y),q=encode(u,v);
        expect(m>=0 && m<=2 && (m<2||p!=q),"seed");
        a.validate(p,q,m);b.validate(p,q,m);
        expect(a.mask || !b.mask,"gate order");
        if(b.mask)expect(a.mask!=b.mask,"duplicate gate");
        int e=entry(p,q,m);
        int hist[21]={};
        for(auto& h:lengths)h.clear();
        int w=0;
        for(int i=0;i<20;i++)w=w*2+bits[i];
        int last=0,run=0,fault=-1;
        for(int i=0;i<e;i++) {
            int j=phase[w];
            ++hist[length20[w]];
            if(j>=0 && W[(j+20)%P]-'0'==bits[i+20]) ++run;
            else {
                fault=i;
                int next=a.at(pos[i+2]) + 2*b.at(pos[i+2]);
                int set=next^last;
                if(j>=0) {
                    int length=run+20;
                    expect(!set || length>=312,"too short");
                    lengths[set].push_back(length);
                } else expect(!set && !run,"crossing in a defect");
                run=0;
                last=next;
            }
            w=((w<<1)&(lim-1))|bits[i+20];
        }
        expect(fault==e-1 && !run, "nonminimal entry");
        int good=0;
        for(auto& h:lengths)for(int n:h)good+=n-19;
        expect(good==hist[20],"run histogram");
        if(a.mask)expect(lengths[1].size()+lengths[3].size()>0,"uncharged gate A");
        if(b.mask)expect(lengths[2].size()+lengths[3].size()>0,"uncharged gate B");
        out<<m<<" "<<x<<" "<<y<<" "<<u<<" "<<v;
        for(auto g:{a,b})out<<" "<<g.axis<<" "<<g.mask<<" "<<g.c;
        out<<" "<<e;
        int bad=0;
        for(int r=1;r<20;r++) {
            bad+=hist[r-1];
            if(r<5)expect(!bad,"short language");
            else out<<" "<<bad;
        }
        for(int j=1;j<=3;j++){
            out<<" "<<lengths[j].size();
            for(int n:lengths[j])out<<" "<<n;
        }
        auto& h=lengths[0];
        sort(h.begin(),h.end());
        for(size_t i=0,j;i<h.size();i=j) {
            j=i+1;
            while(j<h.size() && h[j]==h[i])++j;
            out<<" "<<h[i]<<" "<<j-i;
        }
        out<<"\n";
    }
};

int main(int argc,char**argv) {
    try {
        expect(argc==3,"profiles jobs.txt values.txt");
        language();
        ifstream in(argv[1]); ofstream out(argv[2],ios::binary);
        expect(bool(in)&&bool(out),"file");
        int m,x,y,u,v,n=0; Gate a{},b{};
        Replay r;
        while(in>>m) {
            expect(bool(in>>x>>y>>u>>v>>a.axis>>a.mask>>a.c>>b.axis>>b.mask>>b.c),
                   "job syntax");
            r.process(out,m,x,y,u,v,a,b);
            ++n;
        }
        out.close();expect(in.eof()&&bool(out),"stream error");
        cout<<"verified "<<n<<" profiles in "<<steps<<" steps\n";
    }catch(const exception& e){cerr<<e.what()<<"\n";return 1;}
}
