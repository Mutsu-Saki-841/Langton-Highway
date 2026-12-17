// Independent direct census of single-seed read sets, optionally also pairs.
// No period word, parent/child table, or cut positions as inputs.
// g++ -std=c++17 -O3 walk.cpp -o walk
// ./walk 0 1 2 3 9 140 145 1000
#include <algorithm>
#include <array>
#include <cstdlib>
#include <cstdio>
#include <vector>
#include <map>
using namespace std;
namespace {
void check(bool b){if(!b){fprintf(stderr,"guard failed\n");exit(2);}}
constexpr int B=2690,N=2*B+1;
unsigned char ink[N][N],seen[N][N];
struct Pt{
    int x,y;
    int norm()const{return max(abs(x),abs(y));}
    bool operator==(Pt b)const{return x==b.x&&y==b.y;}
    int dot(int i)const{return ((i&1)?x:-x)+((i&2)?y:-y);}
};
constexpr Pt step[]={{0,1},{1,0},{0,-1},{-1,0}};
constexpr int p=104,c=8;
struct Point{Pt s;int h;};
Point track[c*p];
array<int,4> record[c+1];
unsigned long long work=0;
bool check_tail(int R,int t,Pt s,int h){
    // Called only after a multiple of 104 steps. A circular array keeps
    // the last eight blocks, with t%832 now pointing at the oldest.
    auto get=[t](int j)->Point{return track[(t+j)%(c*p)];};
    auto prev=get((c-1)*p);
    int a=s.x-prev.s.x,b=s.y-prev.s.y;
    if(h!=prev.h||abs(a)!=2||abs(b)!=2)return false;
    int dir=(a>0)+2*(b>0);
    int lo=100000,hi=-100000;
    for(int j=(c-1)*p;j<c*p;j++){
        int v=get(j).s.dot(dir);
        lo=min(lo,v);hi=max(hi,v);
    }
    if(lo<=2*R||hi-lo>=(c-1)*4||lo<=record[(t/p-c)%(c+1)][dir])return false;
    for(int j=p;j<c*p;j++){
        auto u=get(j-p),v=get(j);
        if(u.h!=v.h||u.s.x+a!=v.s.x||u.s.y+b!=v.s.y)return false;
    }
    return true;
}
vector<Pt> run(int R,const vector<Pt>&init){
    for(Pt z:init)ink[B+z.x][B+z.y]=1;
    vector<Pt> all,out;
    Pt s{0,0};int h=0;
    array<int,4> peak{};
    record[0]=peak;
    for(int t=0;;t++){
        check(t<=1200000&&s.norm()<=B);
        if(!(t%p)){
            record[(t/p)%(c+1)]=peak;
            if(t>=c*p&&s.norm()>R&&check_tail(R,t,s,h)){work+=t;break;}
        }
        track[t%(c*p)]={s,h};
        if(!seen[B+s.x][B+s.y]){
            if(s.norm()<=R)out.push_back(s);
            all.push_back(s);seen[B+s.x][B+s.y]=1;
            for(int i=0;i<4;i++)peak[i]=max(peak[i],s.dot(i));
        }
        unsigned char& v=ink[B+s.x][B+s.y];
        h=(h+(v?3:1))&3;
        v=1-v;
        s.x+=step[h].x;s.y+=step[h].y;
    }
    for(Pt z:init)check(seen[B+z.x][B+z.y]);
    for(Pt z:all)ink[B+z.x][B+z.y]=seen[B+z.x][B+z.y]=0;
    return out;
}
void count(int R){
    check(0<=R&&R<=1000);
    auto white=run(R,{});
    map<int,int> hist;
    int pairs=0,total=0;
    for(Pt one:white){
        auto a=run(R,{one});
        auto it=find(a.begin(),a.end(),one);
        check(it!=a.end());
        hist[(int)a.size()]++;
        if(R<=3)while(++it!=a.end()){pairs++;total+=(int)run(R,{one,*it}).size();}
    }
    printf("%d %d %d %d",R,(int)white.size(),pairs,total);
    for(auto z:hist)printf(" %d %d",z.first,z.second);
    printf("\n");fflush(stdout);
}
}
int main(int argc,char**argv){
    for(int i=1;i<argc;i++)count(atoi(argv[i]));
    fprintf(stderr,"walked %llu steps\n",work);
    return 0;
}
