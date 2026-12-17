// Radius-specific check for at most two contacts.  Generate each next
// seed only at a fresh site; include the entire future inside the box.
#include <algorithm>
#include <cstdint>
#include <cstdlib>
#include <cstdio>
#include <cstring>
#include <vector>
using namespace std;
namespace {
constexpr int cap=45,half=3072,stride=2*half+1,O=half*(stride+1),lim=1000000;
constexpr int advanceBy[]={stride,1,-stride,-1};
constexpr int dx[]={-1,1,1,-1},dy[]={1,1,-1,-1};
const char W[]="10110000110110000110000110100001011110000100100001111010000100001111010000101100111100110000110010110110";
int X(int p){return p%stride-half;}
int Y(int p){return p/stride-half;}
int radius(int p){return p?max(abs(X(p)),abs(Y(p))):0;}
void need(bool x){if(!x)abort();}
int path[lim+1];char w[lim];
uint64_t match=0;
unsigned char grid[stride*stride];
struct Record{
    int e=-1,p=0,q=0;
    void add(int a,int b,int t){if(t>e){e=t;p=a;q=b;}}
};
uint64_t total=0,runs[3];
Record peak[3][cap+1];
void visit(int p,int q,vector<int>* trial){
    const int mass=int(p!=0)+int(q!=0);
    need(!q||(p&&p!=q));
    if(p)grid[p]=1;
    if(q)grid[q]=1;
    path[0]=O;
    uint64_t k=0;
    int h=0,seen=0,prev=-1,base=0,hi=0,n=0;
    for(;;){
        int t=n,z=path[t];
        need(t<lim&&radius(z)<half);
        int v=grid[z];grid[z]=(v^1)|2;
        if(trial&&seen==mass&&v==0&&radius(z)<=cap)trial->push_back(z);
        if(v==1){
            need(z==(seen==0?p:q));
            ++seen;
        }
        h=(h+1+2*(v&1))&3;
        w[t]='0'+(v&1);k=(k<<1)|(v&1);
        path[++n]=z+advanceBy[h];
        if(k!=match||n<104||seen!=mass||memcmp(w+n-104,W,104))continue;
        auto height=[&](int u){return u?dx[h]*X(u)+dy[h]*Y(u):0;};
        if(prev!=n-104){
            base=n-104;
            hi=max({0,height(p),height(q)});
            for(int j=0;j<base;j++)hi=max(hi,height(path[j]));
        }
        prev=n;
        if(n-base>=416 && height(path[n-104])>hi && (!trial||height(path[n])>2*cap))break;
    }
    int e=n;
    while(e>0&&w[e-1]==W[103-(n-e)%104])--e;
    peak[mass][max(radius(p),radius(q))].add(p,q,e);
    total+=n;runs[mass]++;
    for(int j=0;j<n;j++)grid[path[j]]=0;
}
}
int main(){
    for(char x:W)if(x)match=(match<<1)|(x-'0');
    vector<int> first;
    visit(0,0,&first);
    for(int p:first){
        vector<int> second;
        visit(p,0,&second);
        for(int q:second)visit(p,q,nullptr);
    }
    need(peak[0][0].e==9977);
    Record winner;
    for(int i=0;i<=cap;i++){
        for(int m=0;m<=2;m++){
            auto t=peak[m][i];winner.add(t.p,t.q,t.e);
        }
        printf("R %d %d",i,winner.e);
        for(int z:{winner.p,winner.q})if(z)printf(" %d %d",X(z),Y(z));
        printf("\n");
    }
    printf("total %llu %llu %llu %llu\n",(unsigned long long)runs[0],(unsigned long long)runs[1],
          (unsigned long long)runs[2],(unsigned long long)total);
}
