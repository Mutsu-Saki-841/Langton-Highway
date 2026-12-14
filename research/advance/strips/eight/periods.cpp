// Enumerate simple interior periodic words in a field of disjoint W wakes.
// C++17, single worker. A candidate requires a separate finite splice.
#include <algorithm>
#include <chrono>
#include <cstdint>
#include <iostream>
#include <string>
#include <stdexcept>
#ifdef _WIN32
#define NOMINMAX
#include <windows.h>
#endif
using namespace std;
using U=uint64_t;
const string W="10110000110110000110000110100001011110000100100001111010000100001111010000101100111100110000110010110110";
constexpr int N=220, D=N*2+8, Z=N+3;
constexpr int X[4]={0,1,0,-1}, Y[4]={1,0,-1,0};
int rows[2][11]={ {3,2,2,1,1,1,2,0,1,2,3}, {3,2,1,0,2,1,1,1,2,2,3} };
int k8[256],k9[512],startok[9][256];
int first[D][D],board[D][D],motion[N],steps;
int mask[D],value[D];
int xlast[N],ylast[N];
int highY[D];
int lo,hi;
U raw=0,checked=0,real=0,allowed=0,all=0;
U hist[N+1],adv[N+1],matching[N+1];
const auto begun=chrono::steady_clock::now();
string spell(int n) {
    string t;
    for(int i=0;i<n;++i)t+='0'+motion[i];
    return t;
}
bool accepts(int d,int colors) {return d<lo||d>hi||((value[d+Z]^colors)&mask[d+Z])==0;}
int tiling(int d) {
    if(d>hi)return 0;
    int t=999;
    if(accepts(d,0))t=tiling(d+1);
    if(d%2==0){
        for(auto& row:rows)for(int phase=0;phase<2;++phase){
            bool ok=true;
            for(int j=0;j<11;++j){
                int z=row[j];if(phase&&z!=0&&z!=3)z=3-z;
                if(!accepts(d+j,z)){ok=false;break;}
            }
            if(ok)t=min(t,1+tiling(d+11));
        }
    }
    return t;
}
void candidate(int n,int u,int tail) {
    ++raw;
    int defect=0;
    for(int i=0;i<8;++i){
        tail=(tail*2+motion[i%n])&511;
        if(!k8[tail&255])return;
        if(!k9[tail])++defect;
    }
    for(int i=8;i<n;++i){
        tail=(tail*2+motion[i])&511;
        if(!k9[tail])++defect;
    }
    if(!defect)return;
    for(int k=1;k<=n/2;++k)if(n%k==0){
        int i=k;while(i<n&&motion[i]==motion[i%k])++i;
        if(i==n)return;
    }
    ++checked;++hist[n];
    lo=hi=0;
    for(int i=0;i<steps;++i){
        int d=xlast[i]-ylast[i];
        if(d<lo)lo=d;
        if(d>hi)hi=d;
        value[d+Z]=mask[d+Z]=0;
        highY[d+Z]=-N;
    }
    for(int i=0;i<steps;++i){
        int d=xlast[i]-ylast[i]+Z;
        highY[d]=max(highY[d],ylast[i]);
    }
    // First bits must agree with the previous translated copies.
    int incompatible=0;
    for(int i=0;i<steps;++i){
        int x=xlast[i],y=ylast[i],d=x-y+Z;
        int a=x+u,b=y+u;
        for(;b<=highY[d]&&first[a+Z][b+Z]==0;b+=u,a+=u){}
        int c=first[x+Z][y+Z]-1;
        if(b<=highY[d]){
            if(board[a+Z][b+Z]!=c)return;
        }else{
            int bit=u%2?3:1<<(y&1);
            if((value[d]^(c?bit:0))&mask[d]&bit)incompatible=1;
            mask[d]|=bit;
            if(c)value[d]|=bit;
        }
    }
    ++real;++adv[n];
    if(incompatible)return;
    ++allowed;
    cout<<"period-two n="<<n<<" u="<<u<<" word="<<spell(n)<<" d="<<lo<<".."<<hi<<endl;
    int need=tiling(lo-10);
    if(need<999){
        ++all;++matching[n];
        cout<<"MATCH n="<<n<<" u="<<u<<" tracks="<<need<<" d9="<<defect<<" word="<<spell(n)
            <<" d="<<lo<<".."<<hi<<" req=";
        for(int d=lo;d<=hi;++d)cout<<mask[d+Z]<<value[d+Z]<<" ";
        cout<<endl;
    }
}
int limit;
U visits=0;
void search(int x,int y,int d,int n,int tail,int mx) {
    int s=x+y,h=x-y;
    if(limit-n<abs(h))return;
    if(s>mx){
        if(!(s&1)&&h<0)return;
        if(s>0&&h==0&&d==0&&n>=10)candidate(n,x,tail);
        mx=s;
    }
    if(n>=limit||limit-n<max(abs(h),mx-s+1))return;
    ++visits;
    int &f=first[x+Z][y+Z], &c=board[x+Z][y+Z];
    int mark=f;
    for(int b=0;b<=1;++b){
        if(mark&&c!=b)continue;
        int reg=(tail*2+b)&511;
        if(!startok[min(n+1,8)][reg&255])continue;
        motion[n]=b;
        int nd=(d+1+2*b)&3;
        if(!mark){
            xlast[steps]=x;ylast[steps]=y;++steps;
            f=b+1;
        }
        c=1-b;
        search(x+X[nd],y+Y[nd],nd,n+1,reg,mx);
        c=b;
        if(!mark){--steps;f=0;}
    }
}
int main(int argc,char** argv){
#ifdef _WIN32
    SetPriorityClass(GetCurrentProcess(),BELOW_NORMAL_PRIORITY_CLASS);
#endif
    limit=argc>1?stoi(argv[1]):54;
    if(limit<10||limit>N)throw runtime_error("length");
    for(int j=0;j<104;++j){
        int z=0;
        for(int r=1;r<=9;++r){
            z=z*2+(W[(j+r-1)%104]-'0');
            if(r<=8)startok[r][z]=1;
            if(r==8)k8[z]=1;if(r==9)k9[z]=1;
        }
    }
    search(0,0,0,0,0,-1);
    for(int n=1;n<=limit;++n)if(hist[n])cout<<n<<" candidates="<<hist[n]
        <<" periodic="<<adv[n]<<" compatible="<<matching[n]<<'\n';
    cout<<"nodes="<<visits<<" raw="<<raw<<" checked="<<checked<<" periodic="<<real<<" possible="<<allowed
        <<" compatible="<<all<<" elapsed="<<chrono::duration<double>(chrono::steady_clock::now()-begun).count()<<endl;
    return all!=0;
}

