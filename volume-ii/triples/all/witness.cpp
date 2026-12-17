// Independent verifier.  No packed positions, forward cut lists, or
// guard rules from the search engine are used here. Work in (x+y,x-y).
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <string>
#include <vector>
#include <cstdlib>
namespace {
using namespace std;
constexpr int lim=8320;
unsigned char field[lim*2+1][lim*2+1];
int key=0;
void insist(bool ok,const char* msg){
    if(!ok){cerr<<"certificate "<<key<<" failed: "<<msg<<'\n';exit(3);}
}
int get(){int n;insist(bool(cin>>n),"short input");return n;}
struct P{
    int u,v;
    unsigned char& color()const{
        insist(abs(u)<=lim&&abs(v)<=lim,"coordinate bound");
        return field[u+lim][v+lim];
    }
    int dot(int a)const{return a==0?u:v;}
    P operator-(P p)const{return {u-p.u,v-p.v};}
    P operator+(P p)const{return {u+p.u,v+p.v};}
    int len()const{return abs(u)+abs(v);}
};
struct Slice{
    int a,lo,hi,volume;
    bool has(P p)const{return lo<=p.dot(a)&&p.dot(a)<hi;}
    int zone(P p)const{return (p.dot(a)>=lo)+(p.dot(a)>=hi);}
};
#ifdef WITNESS_DATA
P source[3];
Slice strips[3];
int number,mask[3],signs[3],scale[3];
#endif
vector<P> path;
string word;
P z,direction;
void walk(int n){
    while(int(word.size())<n){
        int c=z.color();z.color()^=1;
        word+=char('0'+c);
        direction=c?P{direction.v,-direction.u}:P{-direction.v,direction.u};
        z=z+direction;
        path.push_back(z);
    }
}
const string target="10110000110110000110000110100001011110000100100001111010000100001111010000101100111100110000110010110110";
struct Witness{int E,phase;P shift;};
Witness continuation(int e,const P* site,int n){
    walk(e+104);
    int phase=int((target+target).find(word.substr(e,104)));
    insist(0<=phase&&phase<104,"period");
    const P step=path[e+104]-path[e];
    insist(step.len()==4&&step.u*step.v==0,"translation");
    const int a=(step.u==0),sign=step.dot(a)/4;
    auto s=[&](P p){return sign*p.dot(a);};
    int old=0;
    for(int i=0;i<n;i++)old=max(old,s(site[i]));
    for(int i=0;i<e;i++)old=max(old,s(path[i]));
#ifdef CLEAN_ENDPOINT
    // Specific strengthening for the residual archive used in the
    // fourth-contact estimate. Other clients may choose any phase.
    insist(phase==0 && s(path[e])>=5,"terminal height at selected cut");
#endif
    int lo=s(path[e]),hi=lo;
    for(int i=e;i<e+104;i++){
        lo=min(lo,s(path[i]));hi=max(hi,s(path[i]));
    }
    const int backs=(hi-lo)/4;
    // From a sufficiently late period onwards every read site was
    // initially white and the only earlier periods that can touch it
    // have offsets 1..backs. Compare one complete stabilized period.
    int k=max(backs,(old<lo?0:(old-lo)/4+1));
    insist(lo+4*k>old&&lo+4*(backs+1)>hi,"clean half-plane");
    walk(e+(k+1)*104);
    for(int j=e;j<e+(k+1)*104;j++)
        insist(word[j]==target[(j-e+phase)%104],"permanent continuation");
    int t=e;
    while(t&&word[t-1]==target[(t-1-e+phase+104*(1+e/104))%104])--t;
    return {t,phase,step};
}
using Events=vector<array<int,4>>;
Events crossings(int a,int line,int e,const Slice* reference){
    Events ans;
    int changes=0;
    for(int i=0;i<e;i++){
        P p=path[i],q=path[i+1];
        bool jump=reference&&reference->zone(p)!=reference->zone(q);
        if((p.dot(a)<line)!=(q.dot(a)<line)){
            if(reference)insist(!jump&&!reference->has(p)&&!reference->has(q),"touches other seam");
            ans.push_back({p.dot(a)-line,p.dot(1-a),q.dot(1-a),changes});
        }
        changes+=jump;
    }
    return ans;
}
void geometry(const Slice& c,const Slice* reference,int e,P shift){
    int zone=c.zone(path[e]),v=0;
    insist(zone==0||zone==2,"tail inside");
    for(int i=e;i<e+104;i++)insist(c.zone(path[i])==zone,"tail crossing");
    insist((zone-1)*shift.dot(c.a)>=0,"tail approaches");
    for(int i=0;i<e;i++){
        if(c.has(path[i]))v++;
        if(reference&&reference->zone(path[i])!=reference->zone(path[i+1]))
            insist(!c.has(path[i])&&!c.has(path[i+1]),"opposite touch");
    }
    insist(v==c.volume,"time coefficient");
    insist(crossings(c.a,c.lo,e,reference)==crossings(c.a,c.hi,e,reference),"directed edge lists");
}
int area=0;
uint64_t examined=0;
void certify(int e){
    int k=get(),order=get();
    insist(k>=0&&k<=3&&-1<=order&&order<k&&e>=0&&e<9000000,"record");
    P sites[3];
    for(P& p:sites){
        int x=get(),y=get();
        insist(-lim<=x&&x<=lim&&-lim<=y&&y<=lim,"seed coordinates");
        p={x+y,x-y};insist(!p.color(),"distinct seeds");p.color()=1;
    }
    Slice gap[3];int total=0;
    for(int j=0;j<k;j++){
        int a=get(),m=get(),b=get(),q=get(),l=get();
#ifdef WITNESS_DATA
        signs[j]=a;mask[j]=m;scale[j]=q;
#endif
        insist(-2<=a&&a<=2&&a!=0&&m>0&&m<8&&q>0&&q<=1024&&
               -lim<=b&&b<=lim&&0<=l&&l<=e,"gap data");
        gap[j]={abs(a)-1,b,b+4*q,l};total+=l;
        int origin=a>0?0:2;
        insist(gap[j].zone({0,0})==origin,"gap at origin");
        for(int i=0;i<3;i++)
            insist(gap[j].zone(sites[i])==((m>>i&1)?2-origin:origin),"wrong moving sites");
        for(int i=0;i<j;i++){
            if(gap[i].a==gap[j].a)
                insist(gap[i].hi<gap[j].lo||gap[j].hi<gap[i].lo,"parallel overlap");
            else insist(i==order||j==order,"nonparallel order");
        }
    }
    insist(total<=e,"total volume");
#ifdef WITNESS_DATA
    number=k;std::copy(sites,sites+3,source);std::copy(gap,gap+k,strips);
#endif
    path.clear();word.clear();z={0,0};direction={1,-1};path.push_back(z);
    Witness w=continuation(e,sites,3);
    for(int j=0;j<k;j++){
        const Slice* ref=order>=0&&j!=order?gap+order:nullptr;
        if(ref)insist(ref->a!=gap[j].a,"parallel order");
        geometry(gap[j],ref,e,w.shift);
    }
    area=max(area,w.E);examined+=word.size();
    for(P p:path)p.color()=0;
    for(P p:sites)p.color()=0;
#ifdef REPORT
    cout<<key<<' '<<w.E<<' '<<w.phase<<' '<<w.shift.u<<' '<<w.shift.v<<'\n';
#endif
}
}
#ifndef WITNESS_LIB
int main(){
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);
    int e;
    while(std::cin>>e){certify(e);key++;}
    insist(std::cin.eof(),"data");
    std::cout<<"certified "<<key<<" latest "<<area<<" steps "<<examined;
#ifdef CLEAN_ENDPOINT
    std::cout<<" clean_endpoint "<<key;
#endif
    std::cout<<'\n';
}
#endif
