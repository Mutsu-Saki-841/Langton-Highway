// Count all nonintersecting orthogonal pieces of 2m legs by gap factors.
// Each axis is sorted SEPARATELY. In one order the bit (i,j) is set when
// the fixed coordinate of one leg is strictly inside the other leg.
// No metric comparisons between different axes are needed.
#include <algorithm>
#include <array>
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <map>
#include <vector>
using namespace std;
using U=uint64_t;
constexpr int M=8;
int m;
struct Pattern{
    U x,y;
    bool operator<(const Pattern& p)const{return x!=p.x?x<p.x:y<p.y;}
};
using Rates=array<int,M+1>;
map<Rates,map<Pattern,U>> catalogue;
bool between(int x,int a,int b){return min(a,b)<x&&x<max(a,b);}
void add(const Rates& a){
    Rates labels{};
    for(int k=0;k<m;k++){
        // The gap (k,k+1). Sign on odd multiplicities indicates the
        // endpoint side. Even multiplicities contribute no net shift.
        int value=0;
        for(int i=0;i<m;i++)value+=(a[i]<=k)!=(a[i+1]<=k);
        if((value&1)&&a[m]<=k)value=-value;
        labels[k]=value;
    }
    sort(labels.begin(),labels.begin()+m);
    Pattern f{};
    for(int i=0;i<m;i++)for(int j=0;j<m;j++){
        // H_i joins (u_i,v_i),(u_{i+1},v_i)
        // V_j joins (u_{j+1},v_j),(u_{j+1},v_{j+1}).
        U bit=U(1)<<(i*m+j);
        if(between(a[j+1],a[i],a[i+1]))f.x|=bit;
        if(between(a[i],a[j],a[j+1]))f.y|=bit;
    }
    ++catalogue[labels][f];
}
int main(int argc,char**argv){
    m=argc==2?atoi(argv[1]):6;
    if(m<1||m>M)return 2;
    Rates p{};
    for(int i=0;i<=m;i++)p[i]=i;
    do add(p);while(next_permutation(p.begin(),p.begin()+m+1));
    using Node=pair<U,U>;
    vector<vector<Node>> x,y;
    U N=0;
    for(auto&t:catalogue){
        map<U,U>a,b;
        for(auto&e:t.second){
            a[e.first.x]+=e.second;b[e.first.y]+=e.second;
        }
        x.emplace_back(a.begin(),a.end());
        y.emplace_back(b.begin(),b.end());
        U z=0;
        for(auto e:a)z+=e.second;
        printf("T %zu %llu",x.size()-1,(unsigned long long)z);
        for(int i=0;i<m;i++)printf(" %d",t.first[i]);
        puts("");N+=z;
    }
    U total=0;
    for(size_t i=0;i<x.size();i++)for(size_t j=0;j<y.size();j++){
        U r=0;
        for(auto a:x[i]){
            U s=0;
            for(auto b:y[j])if(!(a.first&b.first))s+=b.second;
            r+=s*a.second;
        }
        if(r)printf("W %zu %zu %llu\n",i,j,(unsigned long long)r);
        total+=r;
    }
    printf("end %d %llu %llu\n",m,(unsigned long long)N,(unsigned long long)total);
}
