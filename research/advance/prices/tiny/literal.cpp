// Direct crossing-out of individual possible starting positions.
// Coordinates are u=x+y, v=x-y. A nonzero sign records the LAST read.
// Usage: literal MASS HORIZON r1 b1 [r2 b2 ...].
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <string>
using namespace std;
namespace {
using U=uint64_t;
constexpr int D=2049;
signed char grid[2*D+1][2*D+1];
constexpr int du[4]={1,1,-1,-1};
constexpr int dv[4]={-1,1,1,-1};
constexpr int L=20;
const string word="1011000011011000011000011010000101111000010010000111"
                  "1010000100001111010000101100111100110000110010110110";
int cap,depth,k,top;
array<pair<int,int>,15> dark;
int widths[64],upper[64],tier[64],removed[64];
int suffix[1<<(1+L)];
U mask[64],window[104];
U visited=0,survived=0;

void test(bool p){if(!p)throw runtime_error("invalid input or check");}
void prepare(){
    test(word.size()==104);
    for(int j=1;j<=63;++j)mask[j]=(U(1)<<j)-1;
    for(int s=0;s<104;++s){
        U bits=0;
        // Ending just before phase s, including the previous 63 letters.
        for(int j=s+104-63;j<s+104;++j)bits=bits*2+(word[j%104]=='1');
        window[s]=bits;
        for(int w=1;w<=L;++w){
            auto& p=suffix[(U(1)<<w)|(bits&mask[w])];
            if(w==L)test(p==0);
            p=s+1;
        }
    }
    for(int w=1;w<=top;++w)
        tier[w]=int(lower_bound(widths,widths+k,w)-widths);
}
inline bool legal(U reg,int len){
    int m=min(L,len);
    int phase=suffix[(U(1)<<m)|(reg&mask[m])];
    return phase>0 && ((window[phase-1]^reg)&mask[len])==0;
}
inline bool possible(){
    int count=0;
    for(int i=0;i<k;++i){
        count+=removed[i];
        if(count<=upper[i])return true;
        if(count>upper[k-1])return false;
    }
    return false;
}
void walk(int u,int v,int face,int used,int time,U reg,int first){
    ++visited;
    if(time==depth){
        ++survived;
        cout<<used;
        for(int j=0;j<used;++j)cout<<' '<<dark[j].first<<' '<<dark[j].second;
        cout<<'\n';
        return;
    }
    signed char& square=grid[D+u][D+v];
    int last=square;
    int lo=(last<0),hi=last==0 ? (used<cap) : lo;
    for(int b=lo;b<=hi;++b){
        U next=2*reg+b;
        int i=first;
        // An impossible suffix fails at this endpoint for the first time.
        // When a suffix matches, all later starts match by factoriality.
        while(i<=time&&!legal(next,time-i+1)){
            ++removed[tier[time-i+1]];
            ++i;
        }
        if(i==first||possible()){
            int nf=(face+(b?3:1))%4;
            int add=b&&last==0;
            if(add)dark[used]={(u+v)/2,(u-v)/2};
            square=b?1:-1;
            walk(u+du[nf],v+dv[nf],nf,used+add,time+1,next,max(i,time+2-top));
            square=last;
        }
        while(i>first){--i;--removed[tier[time-i+1]];}
    }
}
}
int main(int argc,char** argv){
    ios::sync_with_stdio(false);
    test(argc>=5&&argc%2==1&&argc<=129);
    cap=stoi(argv[1]);depth=stoi(argv[2]);k=(argc-3)/2;
    test(0<=cap&&cap<=15&&depth>=1&&depth<D);
    for(int i=0;i<k;++i){
        widths[i]=stoi(argv[3+2*i]);upper[i]=stoi(argv[4+2*i]);
        test(widths[i]>top&&widths[i]<=63&&upper[i]>=0&&upper[i]<=210);
        if(i)test(upper[i]>upper[i-1]);
        top=widths[i];
    }
    prepare();
    walk(0,0,0,0,0,0,0);
    cout.flush();
    test(cout.good());
    cerr<<"nodes "<<visited<<" leaves "<<survived<<'\n';
    return 0;
}
