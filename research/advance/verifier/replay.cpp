// Standalone replay for retained witnesses. Takes decimal m,x,y on stdin.
// No project source, first-contact table, branch log or claimed E is read.
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <iostream>
#include <map>
#include <stdexcept>
#include <string>
#include <utility>
#include <vector>
#ifdef _WIN32
#define NOMINMAX
#include <windows.h>
#endif
using namespace std;
const string word="10110000110110000110000110100001011110000100100001111010000100001111010000101100111100110000110010110110";
constexpr int W=104,K=20,H=1024,D=2*H,mask20=(1<<K)-1;
void need(bool x,const char* s){if(!x)throw runtime_error(s);}
struct Prefix {
    int len=0,phase=-1;
};
struct Grid {
    vector<uint8_t> cell;
    vector<pair<int,int>> trace;
    vector<uint8_t> bit;
    int minx,miny,maxx,maxy;
    Grid():cell(D*D){}
    static int addr(int x,int y){return (x+H)*D+y+H;}
    void mark(int x,int y) {
        need(x>=-H&&x<H&&y>=-H&&y<H,"outside finite replay array");
        minx=min(minx,x);maxx=max(maxx,x);
        miny=min(miny,y);maxy=max(maxy,y);
    }
    void clear(){
        for(auto [x,y]:trace)cell[addr(x,y)]=0;
        trace.clear();bit.clear();
        minx=miny=maxx=maxy=0;
    }
    void seed(int m,int x,int y){
        clear();
        need(m>0 && m<65536 && (m&15) && (m&0x1111),"unnormalized");
        for(int i=0;i<16;i++)if(m>>i&1){
            int a=x+i%4,b=y+i/4;
            mark(a,b);
            cell[addr(a,b)]=1;
        }
    }
    void remove(int m,int x,int y){
        for(int i=0;i<16;i++)if(m>>i&1)cell[addr(x+i%4,y+i/4)]=0;
    }
    bool inside(int x,int y)const{
        return x>=minx && y>=miny && x<=maxx && y<=maxy;
    }
    // Encode board at t in bit 0 and flips over the last period in bit 1.
    bool cert(int s,int x,int y){
        int dx=x-trace[s].first,dy=y-trace[s].second;
        need(abs(dx)==2 && abs(dy)==2,"drift");
        auto parity=[&](){
            for(int t=s;t<s+W;++t)cell[addr(trace[t].first,trace[t].second)]^=2;
        };
        parity();
        bool result=true;
        for(int t=s;t<s+W&&result;++t){
            auto [a,b]=trace[t];
            while(inside(a,b)){
                int old=cell[addr(a,b)];
                a+=dx;b+=dy;
                int now=inside(a,b)?cell[addr(a,b)]&1:0;
                if(((old&1)^(old>>1))!=now){result=false;break;}
            }
        }
        parity();
        return result;
    }
};
struct Reader {
    Grid g;
    vector<Prefix> dict;
    int last=0;
    int64_t work=0;
    Reader():dict(1<<K){
        need(word.size()==W && count(word.begin(),word.end(),'1')==46,"standard word");
        string loop=word+word;
        int rotation=0;
        for(char b:word){
            last=((last<<1)|(b-'0'))&mask20;
            rotation+=(b=='0'?1:-1);
        }
        need(rotation%4==0,"period does not preserve heading");
        for(int i=0;i<W;++i){
            int code=0;
            for(int j=1;j<=K;++j){
                code=code*2+(loop[i+j-1]-'0');
                for(int z=code<<(K-j);z<((code+1)<<(K-j));++z)dict[z].len=max(dict[z].len,j);
            }
            need(dict[code].phase<0,"ambiguous 20-letter phase");
            dict[code].phase=i;
        }
        for(auto c:dict)need(c.len>=4,"missing four-letter word");
    }
    bool exact(int s)const{
        for(int j=0;j<W;++j)if(g.bit[s+j]!=(word[j]-'0'))return false;
        return true;
    }
    int play(){
        // 0=N, 1=W, 2=S, 3=E
        constexpr int vx[]={0,-1,0,1},vy[]={1,0,-1,0};
        int d=0,x=0,y=0,r=0;
        for(int t=0;t<600000;++t){
            g.mark(x,y);
            auto& c=g.cell[g.addr(x,y)];
            g.trace.emplace_back(x,y);
            g.bit.push_back(c);
            d=(d+3+2*c)&3;
            r=((r<<1)+c)&mask20;c^=1;
            x+=vx[d];y+=vy[d];
            int s=t+1-W;
            if(s<0 || r!=last || !exact(s))continue;
            if(s>=W && exact(s-W))continue;
            if(!g.cert(s,x,y))continue;
            work+=s+W;
            return s;
        }
        throw runtime_error("no standard tail in replay guard");
    }
    void check(int mask,int a,int b){
        g.seed(mask,a,b);
        int s=play(),e=s;
        while(e>0 && g.bit[e-1]==g.bit[e-1+W])--e;
        array<int,K+1> defects{};
        map<int,int> lengths;
        int prev=-1,begin=-1,c=0;
        for(int t=0;t<K-1;++t)c=(c<<1)+g.bit[t];
        for(int t=0;t<=e;++t){
            c=((c<<1)+g.bit[t+K-1])&mask20;
            auto [u,j]=dict[c];
            if(t==e)need(j>=0,"onset phase");
            else ++defects[u];
            if(prev>=0 && (prev+1)%W!=j) {
                ++lengths[t-begin+K-1];
                begin=-1;
            }
            if(j>=0&&begin<0)begin=t;
            prev=j;
        }
        // A phase match reaching E from the left contradicts minimality.
        need(begin==e,"backward onset");
        cout<<mask<<','<<a<<','<<b<<','<<s<<','<<e;
        int bad=0;
        for(int r=5;r<=K;++r) {
            bad+=defects[r-1];cout<<','<<bad;
        }
        int count=e;
        for(auto [l,n]:lengths){
            cout<<','<<l<<','<<n;
            count-=(l+1-K)*n;
        }
        need(bad==count,"twenty count");
        cout<<'\n';
        g.remove(mask,a,b);
    }
};
int main(){
    int m=0,x=0,y=0;
    try{
#ifdef _WIN32
        need(SetPriorityClass(GetCurrentProcess(),BELOW_NORMAL_PRIORITY_CLASS),"priority");
#endif
        ios::sync_with_stdio(false);cin.tie(nullptr);
        Reader replay;
        int cases=0;
        while(cin>>m>>x>>y){
            replay.check(m,x,y);
            ++cases;
        }
        cout.flush();
        need(cin.eof() && cases>0 && bool(cout),"invalid I/O");
        cerr<<"PASS direct permanent-tail replay: "<<cases<<" placements, "<<replay.work<<" steps\n";
    }catch(const exception& e){
        cerr<<"ERROR "<<m<<" "<<x<<" "<<y<<" "<<e.what()<<'\n';return 1;
    }
}
