// Stand-alone Cartesian verifier for proposed finite triples and exact
// spectra at selected window lengths. No catalogue or seam code is linked.
// Input per line: six coordinates, proposed E, number of queries, lengths.
// Output: E, simulated steps, displacement, counts in the order requested.
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstdlib>
#include <iostream>
#include <vector>
#include <string>
#include <unordered_map>
#include <limits>
using namespace std;
namespace {
void check(bool p,const char* msg){
    if(!p){cerr<<"replay error: "<<msg<<'\n';exit(4);}
}
// Blocks use unsigned coordinates shifted by 2^31, including on negative axes.
struct Board{
    array<uint64_t,64> *current=nullptr;
    unordered_map<uint64_t,array<uint64_t,64>> paper;
    uint64_t old=0;
    int flip(int x,int y){
        uint32_t c=uint32_t(x)^0x80000000u,b=uint32_t(y)^0x80000000u;
        uint64_t key=uint64_t(c>>6)<<32 | (b>>6);
        if(!current||key!=old){current=&paper[key];old=key;}
        uint64_t &row=(*current)[b&63u],flag=uint64_t(1)<<(c&63u);
        int bit=!!(row&flag);row^=flag;return bit;
    }
};
struct P{
    int x=0,y=0;
    int on(int i) const{return (i&1?-x:x)+(i&2?-y:y);}
};
struct Run{
    Board board;
    P p,d{0,1};
    int peak[4]{};
    string w;
    void observe(P a){
        for(int h=0;h<4;h++)peak[h]=max(peak[h],a.on(h));
    }
    char step(){
        int b=board.flip(p.x,p.y);
        d=b?P{-d.y,d.x}:P{d.y,-d.x};
        p.x+=d.x;p.y+=d.y;
        return char('0'+b);
    }
};
constexpr int mask=(1<<20)-1;
int phase[1<<20],length[1<<20];
string W;
void prepare(){
    Run s;
    for(int i=0;i<9977+5*104;i++){
        char b=s.step();
        if(i<9977)continue;
        if(i<9977+104)W.push_back(b);else check(W[(i-9977)%104]==b,"reference");
    }
    fill_n(phase,1<<20,-1);
    for(int k=1;k<=20;k++)for(int j=0;j<104;j++){
        int v=0;
        for(int i=0;i<k;i++)v=2*v+W[(i+j)%104]-'0';
        int l=v<<(20-k),r=(v+1)<<(20-k);
        fill(length+l,length+r,k);
        if(k==20){check(phase[v]<0,"phase ambiguity");phase[v]=j;}
    }
}
uint64_t work=0;
void verify(array<P,3> seed,int e,const vector<int>& req){
    Run s;
    for(auto a:seed){
        check(abs((long long)a.x)<=200000000&&abs((long long)a.y)<=200000000,"large coordinate");
        check(!s.board.flip(a.x,a.y),"repeated site");s.observe(a);
    }
    check(0<=e&&e<=200000000,"entry cap");
    s.w.reserve(e+104);
    for(int t=0;t<e;t++){s.observe(s.p);s.w+=s.step();}
    // Measure the claimed first period and prove that its sufficiently
    // late translated copy cannot read any pre-tail color. The only
    // earlier periods then affecting a phase are a fixed finite set.
    P start=s.p,heading=s.d;
    array<P,104> block;
    for(P& p:block){p=s.p;s.w+=s.step();}
    auto index=(W+W).find(s.w.substr(e,104));
    check(index<104&&s.d.x==heading.x&&s.d.y==heading.y,"phase or heading at E");
    check(!e||s.w[e-1]!=W[(index+103)%104],"nonminimal entry");
    P shift{s.p.x-start.x,s.p.y-start.y};
    check(abs(shift.x)==2&&abs(shift.y)==2,"wrong displacement");
    int a=(shift.x<0)+2*(shift.y<0),low=block[0].on(a),hi=low;
    for(P p:block){low=min(low,p.on(a));hi=max(hi,p.on(a));}
    int k=max((hi-low)/4,(s.peak[a]>=low)?(s.peak[a]-low)/4+1:0);
    check(k<=3000000&&low+4*k>s.peak[a],"past not separated");
    for(int j=1;j<=k;j++)for(int i=0;i<104;i++)
        check(s.step()==s.w[e+i],"claimed permanent suffix broken");
    // Descend through starts. A 20-bit match can be prolonged only by
    // a matching next phase. At most 19 tail bits can participate in
    // a finite maximal match starting before E.
    vector<int> hist(e+22);
    int code=0,next=-1,h=0;
    for(int i=e+18;i>=0;i--){
        code=((s.w[i]-'0')<<19)|(code>>1);
        if(i>=e)continue;
        int ph=phase[code],q=length[code];
        h=(ph>=0&&next==(ph+1)%104)?h+1:q;
        check(h>=4&&h<=e-i+19,"longest match");
        hist[h]++;next=ph;
    }
    for(size_t i=1;i<hist.size();i++)hist[i]+=hist[i-1];
    check(hist.back()==e,"total starts");
    int n=e+104*(k+1);
    work+=n;
    cout<<e<<' '<<n<<' '<<shift.x<<' '<<shift.y;
    for(int r:req)cout<<' '<<hist[min(r-1,e+20)];
    cout<<'\n';
}
}
int main(){
    ios::sync_with_stdio(false);cin.tie(nullptr);prepare();
    int n=0;
    array<P,3> s;
    while(cin>>s[0].x){
        int e,m;
        cin>>s[0].y>>s[1].x>>s[1].y>>s[2].x>>s[2].y>>e>>m;
        check(cin&&0<=m&&m<20000,"queries");vector<int> r(m);
        for(int& k:r){cin>>k;check(cin&&k>0,"length");}
        verify(s,e,r);++n;
    }
    check(cin.eof(),"trailing bytes");
    cout<<"verified "<<n<<' '<<work<<'\n';
}
