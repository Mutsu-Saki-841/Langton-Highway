// Independent Cartesian recount: enumerate every eligible second contact
// in every pilot. Recheck the recorded latest direct certificate per group.
#include <iostream>
#include <string>
#include <vector>
#include <algorithm>
#include <cstdio>
#include <cstdlib>
using namespace std;
struct P{int x,y;};
bool operator==(P a,P b){return a.x==b.x&&a.y==b.y;}
using Sites=vector<P>;
constexpr int A=5712;
unsigned char grid[2*A+1][2*A+1];
int number=-1;
void insist(bool ok){if(!ok){cerr<<"invalid input or witness for "<<number<<"\n";exit(4);}}
int get(){int t;insist(bool(cin>>t));return t;}
P point(){return {get(),get()};}
Sites readset(){Sites b;int n=get();insist(n>0&&n<=40);while(n--)b.push_back(point());return b;}
vector<P> route;
inline unsigned char& cell(P p){
    insist(abs(p.x)<=A&&abs(p.y)<=A);
    return grid[A+p.x][A+p.y];
}
void reset(Sites& a){
    for(auto p:route)cell(p)=0;
    for(auto p:a)cell(p)=0;
    route.clear();
}
void seed(Sites& a){
    for(P p:a){insist(!cell(p));cell(p)=1;}
}
struct State{
    P p{0,0};int dx=0,dy=1;
    inline void go(int black){
        int k=dx;
        if(black)dx=-dy,dy=k;
        else dx=dy,dy=-k;
        p.x+=dx;p.y+=dy;
    }
};
long long tally=0,replay=0,options=0;
int maximum=0,peak=-1,entries=0;
int recount(Sites& sites,P first,int limit){
    seed(sites);
    int n=0;bool seen=false;
    State a;
    for(int t=0;t<limit;t++){
        auto& c=cell(a.p);
        // 0,1 mark initially white or black and still untouched.
        // 2,3 mark the current colour after at least one visit.
        if(c<2){
            if(seen&&c==0)n++;
            route.push_back(a.p);
            if(a.p==first)seen=true;
        }
        a.go(c%2);
        c=(c%2)?2:3;
    }
    insist(seen);reset(sites);tally+=limit;
    return n;
}
void witness(Sites sites,P first,P second,int when,int t,string w){
    sites.push_back(second);seed(sites);
    State a,start;
    bool touched=false;string text;
    for(int i=0;i<t+12*104;i++){
        if(i<when)insist(!(a.p==second));
        if(i==when)insist(touched&&a.p==second);
        if(a.p==first)touched=true;
        if(i==t)start=a;
        auto& c=cell(a.p);
        if(i>=t)insist(c==w[(i-t)%104]-'0');
        text+=char('0'+c);route.push_back(a.p);
        a.go(c);c^=1;
    }
    // The engine accepts at phase 0. After twelve literal periods the
    // final one must already be beyond every pre-T paint source, or
    // another direct check is needed. A long remote obstacle can be
    // behind the same front but transversally disjoint: test classes.
    const int u=(a.p.x-start.p.x)/24,v=(a.p.y-start.p.y)/24;
    insist(abs(a.p.x-start.p.x)==24&&abs(a.p.y-start.p.y)==24&&abs(u)==1&&abs(v)==1);
    insist(start.dx==a.dx&&start.dy==a.dy);
    int lo=2*A,hi=-2*A;
    vector<int> keys;
    auto projection=[&](P p){return u*p.x+v*p.y;};
    auto key=[&](P p){return (u*p.y-v*p.x)*4+(projection(p)+4*A)%4;};
    for(int i=t;i<t+104;i++){
        int z=projection(route[i]);lo=min(lo,z);hi=max(hi,z);keys.push_back(key(route[i]));
    }
    insist(hi-lo<48);
    auto clear=[&](P p){
        if(projection(p)<lo+44||!cell(p))return;
        insist(find(keys.begin(),keys.end(),key(p))==keys.end());
    };
    // reconstruct the board at T, then check all old black sites
    for(int i=t;i<t+12*104;i++)cell(route[i])^=1;
    for(P p:sites)clear(p);
    for(int i=0;i<t;i++)clear(route[i]);
    int E=t;
    while(E>0&&text[E-1]==text[E+103])E--;
    if(E>maximum){maximum=E;peak=number;}
    entries++;replay+=text.size();reset(sites);
}
int main(int argc,char**argv){
    insist(argc==2);
    ios::sync_with_stdio(false);cin.tie(nullptr);
    string w;cin>>w;int m=get(),n=get(),limit=get();
    insist(w.size()==104&&m==12&&n==8609&&limit==131094);
    vector<Sites> variants;
    while(m--)variants.push_back(readset());
    struct Item{int late;P z;Sites b;};
    vector<Item> groups;
    for(int j=0;j<n;j++){
        insist(j==get());int late=get();P z=point();
        groups.push_back({late,z,readset()});
    }
    int expect=atoi(argv[1]);long long pilots=0;
    vector<int> done(n);
    while(cin>>number){
        insist(0<=number&&number<n&&done[number]++==0);
        int count=get(),variant=get(),when=get(),t=get();P second=point();
        auto it=groups[number];
        int all=0,boards=it.late?12:1;
        insist(0<=variant&&variant<boards&&when>=0&&when<limit&&when<t);
        for(int j=0;j<boards;j++){
            Sites s=it.b;
            if(it.late)s.insert(s.end(),variants[j].begin(),variants[j].end());
            s.push_back(it.z);
            all+=recount(s,it.z,limit);
            if(j==variant)witness(s,it.z,second,when,t,w);
            pilots++;
        }
        insist(all==count);options+=all;
    }
    insist(cin.eof()&&entries==expect);
    cout<<"groups "<<entries<<" pilots "<<pilots<<" steps "<<tally<<" options "<<options<<"\n";
    cout<<"witness steps "<<replay<<" largest E among samples "<<maximum<<" group "<<peak<<"\n";
}
