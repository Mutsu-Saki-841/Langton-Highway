// Independent verification of four contacts, and the E,N9 slopes.
// Input one or more complete record shards (P/C/end) or just the C
// lines of the successful residue probes (slot=-1, no shard footer).
// Cartesian coordinates. Standard word recovered from a blank board.
// No simulation, geometry, or transfer routines shared with bulk.cpp.
#include <array>
#include <algorithm>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <iostream>
#include <numeric>
#include <string>
#include <tuple>
#include <vector>
using namespace std;
namespace {
constexpr int K=32768,H=K/2,zero=H*(K+1);
constexpr int moves[]={1,K,-1,-K}; // E N W S
using Axes=array<int,4>;
using I64=long long;
int group=-1,child=-1;
void need(bool ok,const char *msg){
    if(!ok){cerr<<"group "<<group<<" child "<<child<<" "<<msg<<endl;exit(2);}
}
int site(int x,int y){
    need(abs(x)<H-1&&abs(y)<H-1,"point outside envelope");
    return zero+x+y*K;
}
int coord(int z,int a){
    int v=z%K-H+(abs(a)==1?1:-1)*(z/K-H);
    return a>0?v:-v;
}
struct Band{
    int a,mask,q,lo,time,hits,count,other,d9;
    uint64_t hash;
    int zone(int z) const{
        int d=coord(z,a)-lo;return d<0?-1:d>=4*q?1:0;
    }
};
using Plane=array<Band,4>;
struct Orbit{
    int n=0,m=0,E=0,N=0,dir=0,slot=0,rc=0;
    Axes start{},touch{};
    Plane g{};
};
uint8_t board[K*K];
vector<int> clear,points;
vector<uint8_t> first;
string word,W,big;
bool good[512];
I64 work=0,extra=0,lines=0,nmax=0;
int n9(const string& s,int pad=0){
    int n=int(s.size()),v=0,res=0;
    for(int i=0;i<n+pad;i++){
        v=(v*2+(s[i<n?i:i-n]-'0'))&511;
        res+=(i>=8&&!good[v]);
    }
    return res;
}
void literal(const Orbit& r){
    for(int z:clear)board[z]=0;
    clear.clear();
    for(int j=0;j<r.m;j++){
        int p=r.start[j];need(!board[p],"duplicate seed");
        board[p]=1;clear.push_back(p);
    }
    int n=r.n,count=0;
    need(0<n&&n<=5000000,"length");
    points.resize(n+1);word.resize(n);first.resize(n);
    int p=zero,h=1;
    for(int i=0;i<n;i++){
        need(0<p%K&&p%K<K-1&&p>K&&p<K*K-K,"guard");
        points[i]=p;
        int b=board[p];
        if(!b)clear.push_back(p);
        if(b==1){
            need(count<r.m&&r.start[count]==p&&r.touch[count]==i,"first contact");
            ++count;
        }
        word[i]=char('0'+(b&1));
        first[i]=b<2;
        h=(h+((b&1)?1:3))&3;
        board[p]=(b^1)|2;p+=moves[h];
    }
    need(count==r.m,"contacts");
    points[n]=p;work+=n;
}
int entry(const string& u){
    int n=int(u.size()),j=n;
    while(j>0&&u[j-1]==W[103-(n-j)%104])--j;
    return j;
}
void init(){
    Orbit a;a.n=9977+104*6;literal(a);
    // Find the rotation with the smallest value of its starting diagonal
    // coordinate and the same orientation as the published cyclic word.
    for(int t=9977;t<9977+104;t++){
        if(word.compare(t,16,"1011000011011000")==0){
            W=word.substr(t,104);
            need(word.substr(t+104,104)==W,"blank reference");
            break;
        }
    }
    need(W.size()==104,"phase");
    for(int t=0;t<104;t++){
        int k=0;
        for(int j=0;j<9;++j)k=2*k+W[(t+j)%104]-'0';
        good[k]=true;
    }
    work=0;
}
void terminal(const Orbit& r){
    const int n=r.n;
    need(abs(r.dir)==1||abs(r.dir)==2,"direction");
    need(n>=312&&word.compare(n-312,312,W+W+W)==0,"tail");
    int high=coord(points[n-104],r.dir);
    int step=points[n]-points[n-104];
    need(high+4==coord(points[n],r.dir)&&points[n]%K-points[n-104]%K==(r.dir>0?2:-2),"drift");
    for(int i=0;i<r.m;i++)need(coord(r.start[i],r.dir)<high,"seed barrier");
    for(int i=0;i<n-312;i++)need(coord(points[i],r.dir)<high,"prefix barrier");
    for(int i=n-104;i<=n;i++){
        int u=coord(points[i],r.dir);
        need(high<=u&&u<=high+10,"support");
        need(points[i-104]+step==points[i]&&points[i-208]+2*step==points[i],"orbit");
        need(i==n||points[i+1]-points[i]==points[i+1-104]-points[i-104],"direction recovered");
    }
    need(entry(word)==r.E,"earliest E");
    if(!r.rc)need(n9(word)==r.N,"N9");
}
struct Pick{int site,index,slot;};
vector<Pick> fourth;
Orbit pre;
int k=0;
[[maybe_unused]] void positions(const Orbit& z){
    if(z.m==3){
        need(k==int(fourth.size()),"last missing choice");
        fourth.clear();k=0;int out=0;
        pre=z;
        for(int i=z.touch[2]+1;i<z.n;i++)if(first[i]){
            for(int j=0;j<4;j++)if(!z.g[j].zone(points[i])){
                out+=int(j==3);fourth.push_back({points[i],i,j});
            }
        }
        need(out==22&&!z.rc&&z.g[3].a==z.dir&&z.g[3].q==1&&z.g[3].mask==0,"exterior");
        // The outer strip lies in a clean tail. No transient visit
        // and no earlier seed can obstruct any translated copy.
        for(int i=0;i<z.E;i++)need(coord(points[i],z.dir)+12<z.g[3].lo,"outer prefix");
        return;
    }
    if(z.slot<0)return;
    need(child==k&&k<int(fourth.size()),"child count");
    const auto p=fourth[k++];
    need(p.site==z.start[3]&&p.index==z.touch[3]&&p.slot==z.slot,"parent coordinates");
    int b=0;
    auto test=[&](const Band& u,int sign){
        auto& g=z.g[b++];
        need(g.a==u.a&&g.q==u.q&&g.mask==u.mask+sign,"mask split");
    };
    for(int i=0;i<4;i++){
        if(i<3)need(pre.start[i]==z.start[i]&&pre.touch[i]==z.touch[i],"prefix");
        auto& u=pre.g[i];int side=u.zone(p.site);
        if(!side)test(u,8);
        if(i<3)test(u,side==1?8:0);
    }
    need(b==4,"wrong mask number");
}
// Split at every entry/exit. Interior pieces linked at matched exits
// are used also for the top-dimensional growth coefficients.
struct Visit{
    int l,r,band,entry,high=0,link=-1,ring=-1,mark=-1;
    vector<char> seen;
    Visit(int start,int j,int a):l(start),r(0),band(j),entry(a){}
};
struct Join{int transverse,move,others,phase,piece;bool in;};
struct Cycle{int net=0,bottom=0,top=0,len=0,j=0,pos=-1;bool pure=false;};
using Border=array<vector<Join>,2>;
vector<Visit> parts;
vector<Cycle> wheels;
array<Border,4> pairs;
void cut(const Orbit& z){
    parts.clear();parts.emplace_back(0,-1,0);
    for(auto& b:pairs)for(auto& a:b)a.clear();
    Axes side,ct{},len{};
    side.fill(-1);
    for(int j=0;j<4;j++){
        auto& b=z.g[j];need(b.lo>0&&b.q>=1&&b.q<=512&&abs(b.a)>=1&&abs(b.a)<=2,"band");
        for(int i=0;i<z.m;i++)need(b.zone(z.start[i])==((b.mask>>i&1)?1:-1),"seed separation");
        for(int i=0;i<j;i++){
            auto& c=z.g[i];
            if(b.a==c.a)need(c.lo+4*c.q<b.lo||b.lo+4*b.q<c.lo,"parallel order");
        }
    }
    int all=0,phase=0;
    for(int i=1;i<=z.n;i++){
        int x=points[i]%K-H,y=points[i]/K-H;
        int cross=-1;
        for(int j=0;j<4;j++){
            auto& b=z.g[j];int v=(abs(b.a)==1?x+y:x-y);
            if(b.a<0)v=-v;
            int h=v<b.lo?-1:v>=b.lo+4*b.q?1:0;
            if(h==side[j])continue;
            need(cross<0&&i<=z.n-104,"joint crossing or late crossing");
            cross=j;
            int e=side[j]+h;
            need(abs(e)==1,"step across a boundary");
            bool in=!h;
            auto& p=parts.back();
            need(p.band==(in?-1:j)&&p.l<i,"overlap");
            int r=int(parts.size())-int(!in);
            auto& arr=pairs[j][e>0];
            arr.push_back({coord(points[i],3-abs(b.a)),points[i]-points[i-1],
                           all-ct[j],z.m==3?phase:0,r,in});
            ++all;++ct[j];p.r=i;
            if(!in){p.high=e;len[j]+=i-p.l;}
            parts.emplace_back(i,in?j:-1,e);
            side[j]=h;
        }
        if(phase<z.m&&i==z.touch[phase])++phase;
    }
    // A zero-time contact, if present, must not be a separator.
    need(z.touch[0]>0&&phase==z.m,"contact phase");
    parts.back().r=z.n;
    need(parts.back().band==-1,"tail overlaps a slab");
    for(int j=0;j<4;j++){
        const auto& b=z.g[j];
        need(len[j]==b.time&&ct[j]==b.hits&&ct[j],"time and border length");
        if(abs(b.a)==abs(z.dir))need(side[j]==(b.a==z.dir?1:-1),"outgoing ray");
        auto& a=pairs[j][0];auto& u=pairs[j][1];
        need(a.size()==u.size(),"border lengths");
        for(size_t l=0;l<a.size();l++){
            auto p=a[l],q=u[l];
            need(p.transverse==q.transverse&&p.move==q.move&&p.in!=q.in,"directed edges");
            need(p.others==q.others&&p.phase==q.phase,"edge interleaving");
            if(p.in)swap(p,q);
            parts[p.piece].link=q.piece;
        }
    }
}
Axes cap,de;
void graph(const Orbit& z){
    cap.fill(1);wheels.clear();de.fill(0);
    Axes num{},other{},rates{};
    array<uint64_t,4> hash{};
    const string ww=W+W;
    for(int i=0;i<int(parts.size());i++){
        auto& f=parts[i];int j=f.band;
        if(j<0||f.ring>=0)continue;
        auto& c=wheels.emplace_back();c.j=j;
        string text;
        int r=i;
        do{
            need(r>=0&&r<int(parts.size()),"invalid link");
            auto& w=parts[r];need(w.band==j&&w.ring<0,"cycle");
            w.ring=int(wheels.size()-1);
            c.bottom=min(c.bottom,c.net);c.top=max(c.top,c.net);
            text.append(word,w.l,w.r-w.l);
            c.net+=w.high;r=w.link;
        }while(r!=i);
        need(abs(c.net)==1&&text.size()>=20,"unbalanced or short cycle");
        c.len=int(text.size());++num[j];
        cap[j]=max(cap[j],c.top-c.bottom+5);
        c.pure=c.len==104*z.g[j].q&&ww.find(text.substr(0,104))!=string::npos;
        for(int h=104;h<c.len&&c.pure;h++)if(text[h]!=text[h-104])c.pure=false;
        int dr=n9(text,8);
        need((dr==0)==c.pure,"nonstandard nine-legal circle");
        if(!c.pure){
#ifdef EMIT_RINGS
            int h=0,u=0,v=0;
            for(char bit:text){
                h=(h+(bit=='1'?1:3))&3;
                u+=h==0?1:h==2?-1:0;v+=h==1?1:h==3?-1:0;
            }
            need(!h&&abs(u)==2*z.g[j].q&&abs(v)==abs(u),"physical cycle length");
            // Canonical rotation using the two candidate indices.
            string d=text+text;
            int a=0,b=1;
            while(a<c.len&&b<c.len){
                int r=0;
                while(r<c.len&&d[a+r]==d[b+r])++r;
                if(r==c.len)break;
                if(d[a+r]>d[b+r]){a+=r+1;if(a==b)++a;}
                else{b+=r+1;if(a==b)++b;}
            }
            cout<<"ring "<<j<<' '<<dr<<' '<<d.substr(min(a,b),c.len)<<'\n';
#endif
            other[j]+=c.len;rates[j]+=dr;
            hash[j]=hash[j]*1000003u+c.len;
            for(char t:text)hash[j]=hash[j]*1000003u+t;
        }
        f.mark=f.ring;
    }
    for(int j=0;j<4;j++){
        auto& b=z.g[j];
        need(num[j]==b.count&&other[j]==b.other&&rates[j]==b.d9&&hash[j]==b.hash,
             "cycle census disagrees");
    }
}
void size4(const Orbit& z){
    big.clear();int l=0,r=0,tot=0;
    for(auto& p:parts){
        int t=p.band<0?1:cap[p.band];
        p.seen.assign(t,0);tot+=t;
    }
    while(r<int(parts.size())){
        auto& p=parts[r];int j=p.band;
        need(tot-->0&&l>=0&&l<int(p.seen.size())&&!p.seen[l],"duplicated vertex");
        p.seen[l]=1;
        if(p.mark>=0){
            auto& c=wheels[p.mark];
            int place=c.net==1?2-c.bottom:cap[j]-3-c.top;
            if(l==place)c.pos=int(big.size());
        }
        big.append(word,p.l,p.r-p.l);
        if(j<0){
            if(++r<int(parts.size())){
                auto& g=parts[r];
                need(g.band>=0,"unpaired transition");
                l=g.entry>0?cap[g.band]-1:0;
            }
        }else{
            l+=p.high;
            if(l<0||l==cap[j]){l=0;++r;}
            else r=p.link;
        }
    }
    need(!tot,"missing vertex");
    auto e=entry(big);
    for(auto& c:wheels){
        int n=c.len,t=c.pos;
        need(t>=2*n&&t+3*n<=int(big.size()),"mark position");
        need(!big.compare(t-2*n,4*n,big,t-n,4*n),"five cyclic copies");
        need(t+n<=e||(t-n>=e&&c.pure),"unstable suffix at mark");
        if(t<e)de[c.j]+=n;
    }
    I64 length=z.n,h=z.N;
    for(int j=0;j<4;j++){
        length+=I64(cap[j]-1)*z.g[j].time;
        h+=I64(cap[j]-1)*z.g[j].d9;
        need(de[j]<=z.g[j].time&&de[j]>=z.g[j].other,"entry increment");
    }
    need(I64(big.size())==length,"expanded word");
    const int n=n9(big);
    // All newly long pieces are periodic already at these five-round
    // marks. The base at one layer may have different endpoint terms.
    ++lines;extra+=length;
    nmax=max(nmax,abs(h-n));
    cout<<group<<' '<<child<<' '<<e<<' '<<n;
    for(int v:cap)cout<<' '<<v;
    for(int v:de)cout<<' '<<v;
    cout<<'\n';
}
}
int main(){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    init();
    string c;
    while(cin>>c){
        if(c=="end"){
            I64 x;for(int j=0;j<7;j++)cin>>x;
            need(bool(cin)&&k==int(fourth.size()),"footer");
            k=0;fourth.clear();continue;
        }
        need(c=="P"||c=="C","row");
        Orbit z;
        cin>>group>>child>>z.slot>>z.rc;z.m=c=="P"?3:4;
        for(int j=0;j<z.m;j++){
            int x,y;cin>>x>>y;z.start[j]=site(x,y);
        }
        for(int j=0;j<z.m;j++)cin>>z.touch[j];
        cin>>z.E>>z.n>>z.dir>>z.N;
        for(auto& g:z.g)cin>>g.a>>g.mask>>g.q>>g.lo>>g.time>>g.hits;
        for(auto& g:z.g)cin>>g.count>>g.other>>g.d9>>g.hash;
        need(bool(cin),"fields");
        literal(z);terminal(z);
#ifndef EMIT_RINGS
        positions(z);
#else
        need(z.m==4&&!z.rc,"successful child only");
#endif
        if(z.rc)continue;
        cut(z);graph(z);
        if(z.m==4)size4(z);
    }
    need(cin.eof()&&k==int(fourth.size()),"end of file");
    cout<<"checked "<<lines<<' '<<work<<' '<<extra<<' '<<nmax<<'\n';
}
