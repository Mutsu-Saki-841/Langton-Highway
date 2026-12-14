// Enumerate translating eight-legal trajectories given upper bounds on
// transverse span and on the fall below any earlier height record.
// First colors in the virgin half-plane are constrained by the field.
// The opposite half-plane is left arbitrary subject to a short prehistory.
// C++17, one worker, exact equality of all saved states.
#include <algorithm>
#include <array>
#include <bitset>
#include <chrono>
#include <cstdint>
#include <iostream>
#include <string>
#include <stdexcept>
#include <unordered_map>
#include <vector>
#ifdef _WIN32
#define NOMINMAX
#include <windows.h>
#endif
using namespace std;
using U=uint64_t;
constexpr int MaxWidth=31, MaxLag=32, MaxSteps=4096;
const string W="10110000110110000110000110100001011110000100100001111010000100001111010000101100111100110000110010110110";
constexpr int row[2][11]={{3,2,2,1,1,1,2,0,1,2,3},{3,2,1,0,2,1,1,1,2,2,3}};
struct Key {
    U bits[4]{}; // forced white at even/odd ordinate, forced black at even/odd
    bool operator==(const Key& t)const {
        return bits[0]==t.bits[0] && bits[1]==t.bits[1] && bits[2]==t.bits[2] && bits[3]==t.bits[3];
    }
};
struct Hash {
    size_t operator()(const Key& k)const {
        U x=k.bits[0]*0x9e3779b185ebca87ULL + k.bits[1]*0xaf7634942416ab47ULL+
            k.bits[2]*0x7af34917560c115dULL+k.bits[3]*0x9efe045fb23a807dULL;
        x^=x>>29;x*=0x5851f42d4c957f2dULL;return x^(x>>30);
    }
};
struct FieldNode {
    Key k;
    array<int,4*(2*MaxWidth+1)> branch{};
};
struct History {
    int s,h,last,at,defects;
    array<U,MaxLag> changed;
};
struct Scan {
    int H,D,M;
    bool allFields=false;
    vector<FieldNode> fields;
    unordered_map<Key,int,Hash> index;
    History stack[MaxSteps/2+1];
    int top=0;
    using HistSet=bitset<512>;
    static constexpr int K=32;
    int reverseword[K];
    int8_t reverse_state[2*K+1][2*K+1],at_record[2*K+1][2*K+1];
    HistSet initial,old_history[MaxLag+1][2*MaxWidth+1][2],bridge[256],
            lower_bound[2*MaxWidth+1],upper_bound[2*MaxWidth+1],elig[MaxSteps+1];
    int traces=0;
    bool limited=false;
    int sumBound=0;
    bool controls=false;
    struct Back {int s;array<int,K> bits;};
    array<Back,512> before;
    array<HistSet,2*MaxWidth+1> landable;
    vector<int> arrival[2*MaxWidth+1][4];
    U joins=0,linked=0;
    int reach[MaxSteps+K+1];
    static constexpr int stepdim=128*4*(2*MaxWidth+1);
    vector<int16_t> forward;
    static constexpr int Near=24;
    int ntypes=0,code[128],gainmax=0;
    vector<HistSet> possible;
    int slot(int k,int h,int dir,int hist,int need)const{
        return ((((k*(2*MaxWidth+1)+h+MaxWidth)*2+dir/2)*ntypes+
                code[hist&127])*gainmax+need-1);
    }
    int state(int hist,int d,int h)const {
        return ((hist&127)*4+d)*(2*MaxWidth+1)+h+MaxWidth;
    }
    U pure=0,powersP=0,powersQ=0;
    int k8[9][256]{},k9[512]{},letter[MaxSteps];
    int8_t cells[MaxSteps+MaxLag+1][2*MaxWidth+1];
    U toggles[MaxSteps+MaxLag+1]{};
    U nodes=0,repeat=0,nonstandard=0,unresolved=0,certified=0;
    int longest=0,height=0;
    Scan(int h,int d,int m,bool all=false):H(h),D(d),M(m),allFields(all) {
        if(h<0||h>MaxWidth||d<0||d>MaxLag||m<20||m>MaxSteps)throw runtime_error("limits");
        for(int j=0;j<104;++j){
            int code=0;
            for(int i=1;i<=9;++i){
                code=code*2+W[(j+i-1)%104]-'0';
                if(i<=8)k8[i][code]=1;
                else k9[code]=1;
            }
        }
        for(auto& a:cells)fill(begin(a),end(a),int8_t(-1));
        cells[MaxLag-1][MaxWidth+1]=0; // last black read at (0,-1) flipped white
        for(auto& a:reverse_state)fill(begin(a),end(a),int8_t(-1));
        for(auto& a:at_record)fill(begin(a),end(a),int8_t(-1));
        reverse(0,0,0,0,0,0,0);
        if(!traces||traces>512)throw runtime_error("reverse size");
        elig[0]=initial;
        index.emplace(Key{},0);fields.push_back({});
    }
    void reverse(int s,int h,int dir,int n,int low,int high,int bottom){
        if(n==K){
            if(traces>=512)throw runtime_error("history overflow");
            int i=traces++;
            initial.set(i);
            before[i].s=s;
            for(int j=0;j<K;++j)before[i].bits[j]=reverseword[K-j-1];
            arrival[h+MaxWidth][dir].push_back(i);
            landable[h+MaxWidth].set(i);
            for(int j=-H;j<=H;++j){
                if(high-j<=H)lower_bound[MaxWidth+j].set(i);
                if(j-low<=H)upper_bound[MaxWidth+j].set(i);
                for(int a=1;a<=D;++a){
                    int c=at_record[K-a][K+j];
                    for(int b:{0,1})if(c<0||c==b)
                        old_history[a][MaxWidth+j][b].set(i);
                }
            }
            int tail=0;
            for(int k=6;k>=0;--k)tail=2*tail+reverseword[k];
            for(int k=1;k<=7;++k)for(int w=0;w<(1<<k);++w)
                if(k8[8][((tail<<k)|w)&255])bridge[(1<<k)|w].set(i);
            return;
        }
        int a=s-(dir<2?1:-1),j=h-(dir==1||dir==2?1:-1);
        if(a>=0 || a>bottom+D)return;
        low=min(low,j);high=max(high,j);
        if(high-low>H)return;
        auto& color=reverse_state[K+a][K+j];
        auto& saved=at_record[K+a][K+j];
        int old=color;
        for(int b:{0,1}){
            if(old>=0&&old==b)continue;
            int z=b;
            for(int k=n-1;k>=0&&n-k<=7;--k)z=2*z+reverseword[k];
            if(!k8[min(n+1,8)][z])continue;
            reverseword[n]=b;color=int8_t(b);
            if(old<0)saved=int8_t(1-b);
            reverse(a,j,(dir-1+2*b+4)&3,n+1,low,high,min(bottom,a));
            color=int8_t(old);
            if(old<0)saved=-1;
        }
    }
    bool fits(const Key& k){
        if(allFields)return true;
        bool yes[2*MaxWidth+32]{};
        int base=MaxWidth+10;
        yes[base-H-10]=true;
        for(int a=-H-10;a<=H;++a)if(yes[base+a]){
            U flag=a<-H?0:U(1)<<(a+MaxWidth);
            if(!(flag&(k.bits[2]|k.bits[3])))yes[base+a+1]=true;
            if(a%2)continue;
            for(int z=0;z<4;++z){
                bool ok=true;
                for(int i=0;i<11;++i){
                    int j=a+i;
                    if(j<-H || j>H)continue;
                    U hit=U(1)<<(j+MaxWidth);
                    int mask=row[z/2][i];
                    if((z&1)&&mask>0&&mask<3)mask=3-mask;
                    U disallowed=k.bits[(mask&1)?0:2]|k.bits[(mask&2)?1:3];
                    if(disallowed&hit){ok=false;break;}
                }
                if(ok){yes[base+a+11]=true;break;}
            }
        }
        for(int a=H+1;a<=H+11;++a)if(yes[base+a])return true;
        return false;
    }
    int extend(int f,int d,int parity,int b) {
        int col=parity+2*b;
        int q=d+MaxWidth;
        U flag=U(1)<<q;
        const auto& info=fields[f];
        if(info.k.bits[col]&flag)return f;
        if(info.k.bits[col^2]&flag)return -1;
        int at=col*(2*MaxWidth+1)+q;
        int z=info.branch[at];
        if(z)return z;
        Key k=info.k;
        k.bits[col]|=flag;
        auto it=index.find(k);
        if(it!=index.end())z=it->second;
        else {
            z=-1;
            if(fits(k)){
                z=int(fields.size());fields.push_back(FieldNode{k,{}});
            }
            index.emplace(k,z);
        }
        fields[f].branch[at]=z;
        return z;
    }
    string word(int a,int b)const{
        string w;for(int i=a;i<b;++i)w+='0'+letter[i];
        return w;
    }
    string marks(int f)const{
        string out;
        for(int j=-H;j<=H;++j)for(int p=0;p<2;++p){
            U bit=U(1)<<(j+MaxWidth);
            auto& k=fields[f].k;
            out+=bit&k.bits[p]?'0':bit&k.bits[p+2]?'1':'.';
        }
        return out;
    }
    void complete(int n,int i,int u) {
        // Test the complete cyclic trace on its quotient by (u,u).
        // The word array stores the prefix. The last K letters are a
        // shifted copy of the chosen reverse history.
        ++joins;
        int m=n+K;
        for(int j=0;j<K;++j)letter[n+j]=before[i].bits[j];
        int r=0,bad=0;
        for(int k=m-8;k<m;++k)r=2*r+letter[k];
        for(int k=0;k<m;++k){
            r=(2*r+letter[k])&511;
            if(!k8[8][r&255])return;
            bad+=!k9[r];
        }
        if(!bad&&!controls)return;
        ++linked;
        struct Event {int d,parity,y,k,b;};
        Event t[240];
        int s=0,h=0,dir=0;
        for(int k=0;k<m;++k){
            int b=letter[k];
            int y=(s-h)/2;
            t[k]={h,(y%u+u)%u,y,k,b};
            dir=(dir+1+2*b)&3;
            s+=dir<2?1:-1;
            h+=dir==1||dir==2?1:-1;
        }
        if(s!=2*u || h || dir)throw runtime_error("join mismatch");
        sort(t,t+m,[](const Event& a,const Event& b){
            if(a.d!=b.d)return a.d<b.d;
            if(a.parity!=b.parity)return a.parity<b.parity;
            if(a.y!=b.y)return a.y>b.y;
            return a.k<b.k;
        });
        Key required{};
        for(int k=0;k<m;++k){
            auto& a=t[k];
            if(k&&a.d==t[k-1].d&&a.parity==t[k-1].parity){
                if(a.b==t[k-1].b)return;
                continue;
            }
            U bit=U(1)<<(a.d+MaxWidth);
            for(int p=0;p<2;++p)if((u&1)||p==(a.y&1)){
                if(required.bits[(2*a.b+p)^2]&bit)return;
                required.bits[2*a.b+p]|=bit;
            }
        }
        if(!fits(required))return;
        if(!bad){
            if(pure++<2)cout<<"pure u="<<u<<" length="<<m<<" word="<<word(0,m)<<endl;
            return;
        }
        for(auto w:{string("0000111101"),string("0000101111")}){
            if(m%10)break;
            for(int q=0;q<10;++q){
                int k=0;
                while(k<m&&letter[k]==w[(k+q)%10]-'0')++k;
                if(k==m){if(w[5]=='1')++powersP;else ++powersQ;break;}
            }
        }
        if(nonstandard++<6)cout<<"candidate u="<<u<<" length="<<m<<" word="<<word(0,m)<<endl;
    }
    bool physical9(int w){
        int p[9]{},d=0;
        for(int k=0;k<9;++k){
            int b=(w>>(8-k))&1;
            for(int j=k-1;j>=0;--j)if(p[j]==p[k]){
                if(b==((w>>(8-j))&1))return false;
                break;
            }
            d=(d+1+2*b)&3;
            if(k<8)p[k+1]=p[k]+(d==0?1:d==1?32:d==2?-1:-32);
        }
        return true;
    }
    void bounds(){
        if(M<Near||M+K>240)throw runtime_error("finite length");
        // Envelope for paths with every cyclic eight-letter window legal
        // and every nine-letter window consistent with revisits.
        int prev[256][4],next[256][4];
        bool real[512];
        for(int i=0;i<512;++i)real[i]=physical9(i);
        for(int t=0;t<256;++t)for(int d=0;d<4;++d)prev[t][d]=k8[8][t]?0:-10000;
        reach[0]=0;
        for(int k=1;k<=M+K;++k){
            for(auto& v:next)fill(begin(v),end(v),-10000);
            for(int t=0;t<256;++t)for(int d=0;d<4;++d)for(int b:{0,1}){
                int r=2*t+b;
                if(!k8[8][r&255] || !real[r])continue;
                int nd=(d+1+2*b)&3;
                int& z=next[r&255][nd];
                z=max(z,prev[t][d]+(nd<2?1:-1));
            }
            reach[k]=reach[k-1];
            for(int t=0;t<256;++t)for(int d=0;d<4;++d){
                prev[t][d]=next[t][d];
                reach[k]=max(reach[k],next[t][d]);
            }
        }
        cout<<"whole-period limit="<<M+K<<" half-length reach="<<reach[(M+K)/2]<<endl;
        if(reach[(M+K)/2]>min(H,D))throw runtime_error("projection bound");
        for(int t=0;t<128;++t)if(k8[7][t])code[t]=ntypes++;
        gainmax=reach[Near+K];
        possible.resize((Near+1)*(2*MaxWidth+1)*2*ntypes*gainmax);
        forward.assign((M+1)*stepdim,int16_t(-10000));
        for(int h=-H;h<=H;++h)for(int d=0;d<4;++d)
            for(int i:arrival[h+MaxWidth][d])for(int t=0;t<128;++t){
                int a=t;bool ok=true;
                for(int j=0;j<7;++j){
                    int b=before[i].bits[j];
                    if(!k8[8][a*2+b]){ok=false;break;}
                    a=(a*2+b)&127;
                }
                if(ok){
                    auto& u=forward[state(t,d,h)];
                    u=int16_t(max(int(u),-before[i].s));
                    for(int g=1;g<=min(gainmax,-before[i].s);++g)
                        possible[slot(0,h,d,t,g)].set(i);
                }
            }
        for(int m=1;m<=M;++m){
            int I=m*stepdim,J=I-stepdim;
            for(int t=0;t<128;++t)for(int d=0;d<4;++d)for(int h=-H;h<=H;++h){
                int z=state(t,d,h);
                int best=forward[J+z];
                for(int b:{0,1})if(k8[8][2*t+b]){
                    int nd=(d+1+2*b)&3;
                    int q=h+(nd==1||nd==2?1:-1);
                    if(abs(q)>H)continue;
                    best=max(best,(nd<2?1:-1)+forward[J+state(2*t+b,nd,q)]);
                }
                forward[I+z]=int16_t(best);
            }
        }
        // For the final few steps, retain the identities of the permitted
        // suffixes. The gain must clear the previous record and every new one.
        for(int k=1;k<=Near;++k)for(int h=-H;h<=H;++h)
        for(int d=h&1;d<4;d+=2)for(int t=0;t<128;++t)if(k8[7][t])
        for(int g=1;g<=gainmax;++g){
            auto& here=possible[slot(k,h,d,t,g)];
            here=possible[slot(k-1,h,d,t,g)];
            for(int b:{0,1})if(k8[8][2*t+b]){
                int nd=(d+1+2*b)&3;
                int q=h+(nd==1||nd==2?1:-1);
                int ng=max(1,g-(nd<2?1:-1));
                if(abs(q)>H||ng>gainmax)continue;
                here|=possible[slot(k-1,q,nd,2*t+b,ng)];
            }
        }
    }
    void go(int s,int h,int dir,int n,int hist,int mx,int bad,int lower,int upper,int f,int lag){
        if(s<mx-D || h<-H || h>H)return;
        if(h<lower){lower=h;elig[n]&=lower_bound[h+MaxWidth];}
        if(h>upper){upper=h;elig[n]&=upper_bound[h+MaxWidth];}
        if(upper-lower>H)return;
        lag=max(lag,mx-s);
        int save=sumBound?min(D,sumBound-(upper-lower)):D;
        if(lag>save)return;
        if(elig[n].none())return;
        ++nodes;longest=max(longest,n);
        bool pushed=false;
        if(limited){
            int extent=reach[M+K-n];
            if(abs(h)>extent || mx-s+1>extent)return;
            if(n>=7 && s+forward[(M-n)*stepdim+state(hist,dir,h)]<=max(mx,0))return;
            if(n>=7 && M-n<=Near){
                int need=max(1,max(mx,0)-s+1);
                if(need>gainmax)return;
                elig[n]&=possible[slot(M-n,h,dir,hist,need)];
                if(elig[n].none())return;
            }
            if((elig[n]&landable[h+MaxWidth]).any()){
                for(int i:arrival[h+MaxWidth][dir])if(elig[n].test(i)){
                    int g=s-before[i].s;
                    if(g>max(mx,0) && !(g&1))complete(n,i,g/2);
                }
            }
            if(n==M)return;
        }
        if(s>mx){
            mx=s;
            height=max(height,s);
            if(!(s&1)){
                if(dir!=0)throw runtime_error("record orientation");
                if(h<0)return;
                if(!limited && s>=save && n>=9){
                    History& a=stack[top];
                    a.s=s;a.h=h;a.last=hist;a.at=n;a.defects=bad;
                    for(int i=0;i<save;++i)a.changed[i]=toggles[s-1-i+MaxLag];
                    for(int i=top-1;i>=0;--i){
                        auto& g=stack[i];
                        if(g.h!=h || (s-g.s)%4 || hist!=g.last ||
                           !equal(g.changed.begin(),g.changed.begin()+save,a.changed.begin()))continue;
                        ++repeat;
                        if(g.defects!=bad){
                            if(nonstandard++<8)cout<<"NONSTANDARD h="<<h<<" s="<<g.s
                                <<" field="<<marks(f)<<" word="<<word(g.at,n)<<endl;
                        }else ++certified;
                        return;
                    }
                    ++top;pushed=true;
                }
            }
        }
        if(n==M){
            if(unresolved++<4)cout<<"unresolved h="<<h<<" s="<<s<<" field="<<marks(f)
                <<" word="<<word(0,min(n,180))<<endl;
        }else{
            int8_t& c=cells[s+MaxLag][h+MaxWidth];
            int old=c;
            for(int b=0;b<=1;++b){
                if(old>=0&&old!=b)continue;
                int w=hist*2+b;
                if(!k8[min(8,n+2)][w&255])continue;
                elig[n+1]=elig[n];
                if(n<7)elig[n+1]&=bridge[w];
                if(old<0 && s<0)elig[n+1]&=old_history[-s][h+MaxWidth][b];
                if(elig[n+1].none())continue;
                int q=f;
                if(old<0&&s>=0){
                    q=extend(f,h,((s-h)/2)&1,b);
                    if(q<0)continue;
                }
                int d=(dir+1+2*b)&3;
                letter[n]=b;
                c=int8_t(1-b);
                toggles[s+MaxLag]^=U(1)<<(h+MaxWidth);
                go(s+(d<2?1:-1),h+(d==1||d==2?1:-1),d,n+1,w&255,mx,
                   bad+(n>=8&&!k9[w]),lower,upper,q,lag);
                toggles[s+MaxLag]^=U(1)<<(h+MaxWidth);
            }
            c=int8_t(old);
        }
        if(pushed)--top;
    }
    void run(bool candidate_limit,bool test){
        limited=candidate_limit;
        controls=test;
        if(limited)bounds();
        auto t=chrono::steady_clock::now();
        go(0,0,0,0,1,-1,0,0,0,0,0);
        cout<<"span="<<H<<" lag="<<D<<" maxsteps="<<M<<" arbitrary="<<int(allFields)
            <<" traces="<<traces<<" states="<<fields.size()<<" nodes="<<nodes<<" repeat="<<repeat
            <<" good="<<certified<<" bad="<<nonstandard<<" unresolved="<<unresolved
            <<" length="<<longest<<" height="<<height;
        if(sumBound)cout<<" sum="<<sumBound;
        if(limited)cout<<" joins="<<joins<<" linked="<<linked<<" pure="<<pure
                       <<" P="<<powersP<<" Q="<<powersQ;
        cout<<endl;
        cerr<<"elapsed "<<chrono::duration<double>(chrono::steady_clock::now()-t).count()<<endl;
    }
};
int main(int argc,char** argv){
#ifdef _WIN32
    SetPriorityClass(GetCurrentProcess(),BELOW_NORMAL_PRIORITY_CLASS);
#endif
    string mode=argc>4?string(argv[4]):"field";
    if(mode!="field"&&mode!="finite"&&mode!="controls"&&mode!="any"&&mode!="sum")
        throw runtime_error("mode");
    static Scan q(argc>1?stoi(argv[1]):12,argc>2?stoi(argv[2]):10,argc>3?stoi(argv[3]):1024,
                  mode=="any"||mode=="controls");
    if(mode=="sum"){
        if(q.H!=q.D||!q.H)throw runtime_error("sum requires identical positive input limits");
        q.sumBound=q.H;
    }
    q.run(mode=="finite"||mode=="controls",mode=="controls");
    return q.unresolved||(mode=="controls"?
        (!q.powersP||!q.powersQ||!q.pure):bool(q.nonstandard));
}

