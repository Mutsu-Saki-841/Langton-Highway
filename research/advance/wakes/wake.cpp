// Search for the first nonstandard periodic motion on disjoint standard wakes.
// C++17. Records use s=x+y, d=x-y. A rigorously bounded overapproximation
// is sufficient. Written independently of any translation census.
#include <algorithm>
#include <array>
#include <atomic>
#include <bitset>
#include <chrono>
#include <cstdint>
#include <iostream>
#include <memory>
#include <mutex>
#include <stdexcept>
#include <string>
#include <thread>
#include <unordered_map>
#include <vector>
#ifdef _WIN32
#define NOMINMAX
#include <windows.h>
#endif
using namespace std;
using U=uint64_t;
constexpr int H=24, L=2048, N=2*H+1;
const string W="10110000110110000110000110100001011110000100100001111010000100001111010000101100111100110000110010110110";
const string V="01111001000011110100001011000011000011010000100101011000011010010110000110101111000010000100001111011110100001111010";
constexpr int row[2][11]={{3,2,2,1,1,1,2,0,1,2,3},{3,2,1,0,2,1,1,1,2,2,3}};
struct Key{
    U b[4]{}; // b[p+2*c], bit d+H, is prescribed color c at ordinate parity p
    bool operator==(const Key& r)const{
        return b[0]==r.b[0] && b[1]==r.b[1] && b[2]==r.b[2] && b[3]==r.b[3];
    }
};
struct Hash{
    size_t operator()(const Key& a) const{
        U x=a.b[0]*0x9e3779b185ebca87ULL+a.b[1]*0xaf7634942416ab47ULL+
            a.b[2]*0x7af34917560c115dULL+a.b[3]*0x9efe045fb23a807dULL;
        x^=x>>29; x*=0x5851f42d4c957f2dULL; return x^(x>>30);
    }
};
struct Node{
    Key k;
    struct Slot{int pt, value;};
    int last=0;
    Slot next[8]{};
};
struct Record{
    int s,d,t;
    U changes[H];
};
int S,K,maxH,maxD,legal,depthCut,nThreads,maxsteps;
atomic<U> jobs{0};
mutex lockOut;
struct Result{
    U nodes=0, repeats=0, roads=0, turns=0, others=0, unfinished=0;
    int duration=0, height=0;
    void join(const Result& q){
        nodes+=q.nodes; repeats+=q.repeats; roads+=q.roads; turns+=q.turns;
        others+=q.others; unfinished+=q.unfinished;
        duration=max(duration,q.duration); height=max(height,q.height);
    }
} total;
chrono::steady_clock::time_point started;
double timer(){return chrono::duration<double>(chrono::steady_clock::now()-started).count();}
int dirS(int d){return d<2?1:-1;}
int dirD(int d){return d==1||d==2?1:-1;}
struct Search{
    using Hist=bitset<512>;
    Hist history[L+1],initial;
    Hist old[H+1][N][2],joinable[256],dims[H+1][H+1][H+1];
    int8_t reverse[2*H+1][N],finalOld[2*H+1][N],cells[L+H+1][N];
    int bits[H],traces=0, path[L];
    int ok[9][256]{};
    U changed[L+H+1]{};
    Record stack[L/2+2];
    vector<Node> fields;
    unordered_map<Key,int,Hash> index;
    int top=0;
    U task=0,want=0;
    Result census;
    Search(){
        for(int l=1;l<=8;l++){
            for(int i=0;i<104;i++){
                int z=0;
                for(int j=0;j<l;j++)z=2*z+W[(i+j)%104]-'0';
                ok[l][z]=1;
            }
            if(!legal)fill(ok[l],ok[l]+(1<<l),1);
            else if(l>legal)for(int i=0;i<(1<<l);i++)
                ok[l][i]=ok[l-1][i>>1]&&ok[legal][i&((1<<legal)-1)];
        }
        for(auto& r:reverse)fill(begin(r),end(r),-1);
        for(auto& r:finalOld)fill(begin(r),end(r),-1);
        for(auto& r:cells)fill(begin(r),end(r),-1);
        back(0,0,0,0,0,0,0,0);
        if(!traces)throw runtime_error("histories");
        history[0]=initial;
        index.emplace(Key{},0);fields.push_back(Node{});
    }
    void back(int s,int d,int a,int n,int lo,int hi,int bottom,int fall){
        if(n==K){
            if(traces>=512)throw runtime_error("too many histories");
            int i=traces++;
            initial.set(i);
            for(int q=1;q<=maxD;q++)for(int b=-maxH;b<=maxH;b++){
                for(int c=0;c<2;c++){
                    int z=finalOld[H-q][H+b];
                    if(z<0||z==c)old[q][H+b][c].set(i);
                }
            }
            int p=0;
            for(int j=6;j>=0;j--)p=2*p+bits[j];
            for(int l=1;l<=7;l++)for(int w=0;w<(1<<l);w++)
                if(ok[8][((p<<l)|w)&255])joinable[(1<<l)+w].set(i);
            for(int l=0;l<=maxH;l++)for(int u=0;u<=maxH-l;u++){
                int span=max(u,hi)-min(-l,lo);
                if(span>maxH||span+fall>S)continue;
                for(int q=0;q<=min(maxD,S-span);q++)dims[l][u][q].set(i);
            }
            return;
        }
        int x=s-dirS(a), y=d-dirD(a);
        if(x>=0)return;
        fall=max(fall,x-bottom);
        lo=min(lo,y);hi=max(hi,y);
        if(fall>maxD||hi-lo>maxH||hi-lo+fall>S)return;
        auto &z=reverse[x+H][y+H], &b=finalOld[x+H][y+H];
        int v=z;
        for(int c=0;c<2;c++)if(c!=v){
            int w=c;
            for(int j=n-1;j>=0 && n-j<=7;j--)w=2*w+bits[j];
            if(!ok[min(n+1,8)][w])continue;
            bits[n]=c;z=int8_t(c);if(v<0)b=int8_t(1-c);
            back(x,y,(a+3+2*c)&3,n+1,lo,hi,min(bottom,x),fall);
            z=int8_t(v);if(v<0)b=-1;
        }
    }
    bool fits(const Key& k)const{
        bool dp[N+32]{};
        int B=H+10;
        dp[B-maxH-10]=true;
        for(int i=-maxH-10;i<=maxH;i++)if(dp[B+i]){
            if(i < -maxH || !((k.b[2]|k.b[3])&(U(1)<<(i+H))))dp[B+i+1]=true;
            if(i%2)continue;
            for(int j=0;j<4;j++){
                bool good=true;
                for(int l=0;l<=10;l++){
                    int d=i+l;
                    if(d<-maxH||d>maxH)continue;
                    int col=row[j/2][l];
                    if((j&1) && (col==1||col==2))col=3-col;
                    if((k.b[col&1?0:2]|k.b[col&2?1:3]) & (U(1)<<(H+d))){good=false;break;}
                }
                if(good){dp[B+i+11]=true;break;}
            }
        }
        for(int i=1;i<=11;i++)if(dp[B+maxH+i])return true;
        return false;
    }
    inline int extend(int f,int d,int parity,int c){
        Node& p=fields[f];
        int col=2*c+parity;
        U bit=U(1)<<(d+H);
        if(p.k.b[col]&bit)return f;
        if(p.k.b[col^2]&bit)return -1;
        int at=1+4*(d+H)+col;
        for(auto z:p.next)if(z.pt==at)return z.value;
        Key k=p.k;k.b[col]|=bit;
        auto it=index.find(k);
        int w=-1;
        if(it!=index.end())w=it->second;
        else{
            if(fits(k)){w=int(fields.size());fields.push_back(Node{k});}
            index.emplace(k,w);
        }
        auto &r=fields[f];
        r.next[r.last]={at,w};r.last=(r.last+1)&7;
        return w;
    }
    string spell(int a,int b){
        string w;w.reserve(b-a); for(int j=a;j<b;j++)w.push_back(char('0'+path[j]));return w;
    }
    static bool power(const string& w,const string& base){
        if(w.size()%base.size())return false;
        auto at=(base+base).find(w.substr(0,base.size()));
        if(at==string::npos)return false;
        for(int i=0;i<int(w.size());i++)if(w[i]!=base[(i+at)%base.size()])return false;
        return true;
    }
    void hit(int from,int to,int gain,int h,int f){
        census.repeats++;
        string w=spell(from,to);
        if(legal)for(int i=0;i<int(w.size());i++){
            int k=0;
            for(int j=0;j<legal;j++)k=2*k+(w[(i+j)%w.size()]-'0');
            if(!ok[legal][k])return;
        }
        if(power(w,W))census.roads++;
        else if(power(w,V))census.turns++;
        else{
            if(census.others++<8){
                lock_guard<mutex> print(lockOut);
                cout<<"OTHER n="<<to-from<<" gain="<<gain<<" d="<<h<<" pattern="<<w<<" field=";
                auto &k=fields[f].k;
                for(int j=-maxH;j<=maxH;j++)for(int p=0;p<2;p++){
                    U b=U(1)<<(H+j);
                    cout<<(k.b[p]&b?'0':k.b[p+2]&b?'1':'.');
                }
                cout<<endl;
            }
        }
    }
    void go(int s,int d,int a,int n,int hist,int mx,int lo,int hi,int f,int lag){
        if(d<lo||d>hi||mx-s>lag){
            lo=min(lo,d);hi=max(hi,d);lag=max(lag,mx-s);
            if(lag>maxD||hi-lo>maxH||hi-lo+lag>S)return;
            history[n]&=dims[-lo][hi][lag];
        }
        if(history[n].none())return;
        if(n==depthCut){
            if(task++!=want)return;
            want=jobs++;
        }
        if(n>=depthCut||owner)census.nodes++;
        census.duration=max(census.duration,n);
        bool added=false;
        if(s>mx){
            mx=s;
            census.height=max(census.height,s);
            if(!(s&1)){
                if(a!=0)throw runtime_error("heading");
                if(d<0)return;
                int save=min(maxD,S-(hi-lo));
                if(s>=save){
                    auto &r=stack[top];r.s=s;r.d=d;r.t=n;
                    for(int i=0;i<save;i++)r.changes[i]=changed[s-1-i+H];
                    for(int i=top-1;i>=0;i--){
                        auto &p=stack[i];
                        if(p.d==d && (s-p.s)%4==0 &&
                           equal(r.changes,r.changes+save,p.changes)){
                            if(n>=depthCut || owner)hit(p.t,n,s-p.s,d,f);
                            return;
                        }
                    }
                    added=true;top++;
                }
            }
        }
        if(n==maxsteps){
            if(census.unfinished++<1){
                lock_guard<mutex> print(lockOut);
                cout<<"OPEN "<<spell(0,min(180,n))<<endl;
            }
        }else{
            auto &cell=cells[s+H][d+H];
            int oldValue=cell;
            for(int c=oldValue<0?0:oldValue;c<=(oldValue<0?1:oldValue);c++){
                int w=hist*2+c;
                if(!ok[min(8,n+2)][w&255])continue;
                history[n+1]=history[n];
                if(n<7)history[n+1]&=joinable[w];
                if(oldValue<0&&s<0)history[n+1]&=old[-s][d+H][c];
                if(history[n+1].none())continue;
                int g=f;
                if(oldValue<0&&s>=0){
                    g=extend(f,d,((s-d)/2)&1,c);
                    if(g<0)continue;
                }
                int b=(a+1+2*c)&3;
                path[n]=c;
                cell=int8_t(1-c);
                changed[s+H]^=U(1)<<(d+H);
                go(s+dirS(b),d+dirD(b),b,n+1,w&255,mx,lo,hi,g,lag);
                changed[s+H]^=U(1)<<(d+H);
            }
            cell=int8_t(oldValue);
        }
        if(added)top--;
    }
    bool owner=false;
    void start(){
        want=jobs++;owner=!want;
        go(0,0,0,0,1,-1,0,0,0,0);
        lock_guard<mutex> print(lockOut);
        total.join(census);
        cout<<"prefixes="<<task<<" histories="<<traces<<" states="<<fields.size()
            <<" nodes="<<census.nodes<<" elapsed="<<timer()<<endl;
    }
};
int main(int argc,char** argv){
#ifdef _WIN32
    SetPriorityClass(GetCurrentProcess(),BELOW_NORMAL_PRIORITY_CLASS);
#endif
    if(argc<5){cerr<<"sum legality workers prehistory [width lag depth split]"<<endl;return 1;}
    S=stoi(argv[1]);legal=stoi(argv[2]);nThreads=stoi(argv[3]);K=stoi(argv[4]);
    maxH=argc>5?stoi(argv[5]):min(S,H);maxD=argc>6?stoi(argv[6]):min(S,H);
    maxsteps=argc>7?stoi(argv[7]):L;depthCut=argc>8?stoi(argv[8]):42;
    if(maxH>H||maxD>H||maxH<1||maxD<1||S<1||S>2*H||nThreads<1||nThreads>32||
       maxsteps>L||maxsteps<64||K<8||K>H||depthCut>maxsteps||depthCut<0||
       (legal&&(legal<5||legal>8)))return 2;
    cout<<"sum="<<S<<" legal="<<legal<<" H="<<maxH<<" D="<<maxD<<" K="<<K
        <<" guard="<<maxsteps<<" split="<<depthCut<<" workers="<<nThreads<<endl;
    started=chrono::steady_clock::now();
    vector<thread> threads;
    for(int i=0;i<nThreads;i++)threads.emplace_back([]{auto q=make_unique<Search>();q->start();});
    for(auto& t:threads)t.join();
    cout<<"TOTAL nodes="<<total.nodes<<" repeats="<<total.repeats<<" standard="<<total.roads
        <<" V="<<total.turns<<" other="<<total.others<<" open="<<total.unfinished
        <<" depth="<<total.duration<<" height="<<total.height<<" elapsed="<<timer()<<endl;
    return total.others||total.unfinished;
}
