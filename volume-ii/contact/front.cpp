// Distinct sites along fresh columns. See FRONT.md for the induction.
// The vertical coordinate is positive to the north. Entry row is even.
// Any guard or state limit aborts the proof; no hashes as certificates.
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstdlib>
#include <iostream>
#include <string>
#include <unordered_set>
#include <vector>

namespace {
using namespace std;
using U=uint64_t;
constexpr int W=128,H=4096,K=16,START=H/2*W,LIM=250000;
int numerator=0,denominator=0,level=0,maximum=0;
int step[4]={W,1,-W,-1};
inline int X(int p){return p%W;}
inline int Y(int p){return p/W-H/2;}
inline int parity(int p){return (p/W)&1;}
void insist(bool value,const char *name){
    if(!value){cerr<<"incomplete: "<<name<<" at "<<level<<'\n';exit(3);}
}
struct Shape {const u16string *data;int y;};
vector<Shape> through[K][W][2];
unordered_set<u16string> shapes;
vector<const u16string*> wave;
vector<unordered_set<u16string>> storage;
U branches,tried,reads,prints,bytes;
U cap=360000000;
int high,admitted,longest,span,area;
int deficit[W]={};
int a[W],size_at[W],core[W];
unsigned char board[W*H]; // 0 still undecided, 1 white visited, 2 black visited
int points[W*H],counted=0,onpath[LIM*K],top=0;
inline void put(int p,unsigned b){
    board[p]=b;points[counted++]=p;
    size_at[X(p)]++;
}
inline void restore(int n,int t){
    while(top>t)board[onpath[--top]]^=3;
    while(counted>n){
        int p=points[--counted];board[p]=0;
        size_at[X(p)]--;
    }
}
inline bool room(int x){
    for(int j=x;j<W;j++)if(--a[j]<0){
        for(int k=x;k<=j;k++)++a[k];
        return false;
    }
    return true;
}
inline void repay(int x){for(int j=x;j<W;j++)++a[j];}
inline void undo(int m,int t){
    for(int i=m;i<counted;i++)repay(X(points[i]));
    restore(m,t);
}
inline int unpack(char16_t b){return (b>>1)&127;}
inline int yof(char16_t b){return b>>8;}
inline int adr(char16_t b,int y0){return START+(y0+yof(b))*W+unpack(b);}
void deposit(){
    ++prints;
    int lo=H,hi=-H;
    for(int i=0;i<counted;i++){
        int y=Y(points[i]);lo=min(lo,y);hi=max(hi,y);
    }
    if(lo%2)--lo;
    insist(hi-lo<=255,"encoding");
    span=max(span,hi-lo);area=max(area,counted);
    u16string key;key.reserve(counted);
    for(int i=0;i<counted;i++){
        int p=points[i];
        key.push_back(char16_t((Y(p)-lo)*256+2*X(p)+board[p]-1));
    }
    sort(key.begin(),key.end());
    auto it=shapes.emplace(std::move(key));
    if(it.second){
        bytes+=2*counted+68;
        insist(bytes<=cap,"storage limit");
        wave.push_back(&*it.first);
    }
}
bool add(const u16string &g,int dy){
    insist(dy>=-H/2&&dy+255<H/2,"height");
    for(auto v:g){
        int p=adr(v,dy);
        if(board[p]||!room(X(p)))return false;
        put(p,1+(v&1));
    }
    return true;
}
void explore(int p,int h,int n){
    ++branches;
    while(true){
        ++reads;
        insist(p>2*W&&p<(H-2)*W,"row margin");
        int x=X(p);
        high=max(high,x);
        deficit[x]=max(deficit[x],9*x-counted);
        insist(x<W-1&&n<LIM,"excursion");
        longest=max(longest,n);
        if(!board[p]){
            int m=counted,t=top;
            int limit=level-size_at[0];
            for(int k=2;k<=limit && k<level;k++){
                for(auto block:through[k][x][parity(p)]){
                    ++tried;
                    if(add(*block.data,Y(p)-block.y))explore(p,h,n);
                    undo(m,t);
                }
            }
            if((!x&&size_at[0]==level)||!room(x))return;
            put(p,1);
        }
        admitted=max(admitted,x);
        h=(h+(board[p]==2?3:1))&3;
        board[p]^=3;
        insist(top<LIM*K,"path");
        onpath[top++]=p;
        if(h==3 && !x){
            if(size_at[0]==level)deposit();
            return;
        }
        p+=step[h];++n;
    }
}
void run(int k,bool last){
    level=k;
    branches=tried=reads=prints=0;high=admitted=longest=span=area=0;
    for(int i=0;i<W;i++)a[i]=core[i];
    explore(START,1,0);undo(0,0);
    // Exact same-cost closure. All column-zero sites are already charged.
    for(size_t i=0;i<wave.size();i++){
        auto &g=*wave[i];
        for(auto z:g)if(!unpack(z)&&!(yof(z)&1)){
            insist(add(g,-yof(z))&&size_at[0]==k,"reload");
            explore(START,1,0);undo(0,0);
        }
    }
    for(int i=0;i<W;i++)insist(a[i]==core[i]&&!size_at[i],"reset");
    insist(!counted&&!top,"dirty");
    U digest=0;
    for(auto &g:shapes){
        U r=42;
        for(auto v:g)r=r*1000003+v;
        digest+=r;
    }
    maximum=max(maximum,high);
    cout<<k<<" states "<<shapes.size()<<" returns "<<prints<<" branches "<<branches
        <<" proposed "<<tried<<" nodes "<<reads<<" reached "<<high<<" paid "<<admitted
        <<" longest "<<longest<<" size "<<area<<" span "<<span<<" bytes "<<bytes
        <<" digest "<<digest<<endl;
    if(!last){
        // Only groups which can still pay for another entry will be used.
        for(auto g:wave)for(auto z:*g)through[k][unpack(z)][yof(z)%2].push_back({g,yof(z)});
        storage.emplace_back();storage.back().swap(shapes);
    }
    wave.clear();
}
}
int main(int argc,char**argv){
    if(argc<3||argc>4)return 2;
    numerator=atoi(argv[1]);denominator=atoi(argv[2]);
    if(argc==4)cap=strtoull(argv[3],nullptr,10);
    insist(numerator>2&&numerator<20000&&denominator>0&&denominator<=1000,"price");
    for(int i=0;i<W;i++)core[i]=(numerator*(i+1)-1)/denominator;
    int last=core[0];
    insist(last>=2&&last<K,"levels");
    storage.reserve(K);
    for(int i=2;i<=last;i++)run(i,i==last);
    if(numerator==9 && denominator==1){
        cout<<"deficit";
        for(int x=0;x<=maximum;x++)cout<<' '<<deficit[x];
        cout<<endl;
    }
    cout<<"closed "<<numerator<<'/'<<denominator<<" guard "<<(maximum+1)<<endl;
}
