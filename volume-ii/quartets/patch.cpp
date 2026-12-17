// Input: plan group, child, four sites, (direction,mask,current stride) x 4.
// Search over wider gaps with preference for few new residue classes.
#define QUAD_LIBRARY
#include "bulk.cpp"
#include <numeric>
#include <iostream>
using namespace std;
namespace {
bool alternative(const Template& s,const Trace& tr,Cut& c){
    int l=0,b=2*r;
    for(int i=0;i<4;i++){
        int v=s.z[i].on(c.a);
        if(c.m>>i&1)b=min(b,v);else l=max(l,v);
    }
    need(b<2*r&&l+4<=b,"bad inherited order");
    ++l;
    vector<vector<pair<int,int>>> v(b-l+1);
    for(int t=0;t<tr.end;t++){
        int x=p[t].on(c.a),y=p[t+1].on(c.a),z=max(x,y);
        if(l<=z&&z<=b)v[z-l].emplace_back(abs(c.a)==1?p[t].f:p[t].d,hw[t]);
    }
    int first=b+1,last=l-1;
    for(int i=tr.end-104;i<tr.end;++i){
        first=min(first,p[i].on(c.a));last=max(last,p[i].on(c.a));
    }
    if(c.a==tr.axis)last=2*r;
    if(c.a==-tr.axis)first=-2*r;
    vector<pair<int,int>> choices;
    for(int q=1;q<=min(512,(b-l)/4);q++)choices.emplace_back(q/gcd(q,c.q),q);
    sort(choices.begin(),choices.end());
    for(auto [_,q]:choices){
        int mid=(l+b-4*q)/2;
        for(int k=0;k<=b-l-4*q;k++){
            int i=mid+(k%2?(k+1)/2:-(k/2)),j=i+4*q;
            need(l<=i&&j<=b,"level");
            if(i<=last&&j>first)continue;
            if(!v[i-l].empty()&&v[i-l]==v[j-l]){
                c.lo=i;c.q=q;return true;
            }
        }
    }
    return false;
}
}
int main(){
    for(int j=40;j<104;j++)filterW=2*filterW+W[j]-'0';
    for(int j=0;j<104;j++){
        int k=0;for(int i=0;i<9;i++)k=2*k+W[(j+i)%104]-'0';
        factors[k]=true;
    }
    while(cin>>group>>id){
        Template s{};s.mass=4;
        Set a{};
        for(auto& z:s.z){int x,y;cin>>x>>y;z={x+y,x-y};}
        for(auto& v:a)cin>>v.a>>v.m>>v.q;
        need(bool(cin),"input");
        Trace tr{};Tables w{};
        simulate(s,tr);
        int high=p[tr.end].on(tr.axis)+44;
        for(auto z:s.z)high=max(high,z.on(tr.axis)+80);
        extend(tr,high);
        int k=0;
        for(int i=0;i<4;i++)if(!alternative(s,tr,a[i])){k=100+i;break;}
        if(k==0)k=assess(s,a,tr,w);
        table(-1,k,s,a,tr,w);fflush(stdout);
    }
    need(cin.eof(),"eof");
}
