// Count *distinct* first visits to each certified strip, grouping them by
// side of every other strip. This pass consumes existing geometric proofs.
// It neither searches for seams nor asserts that arbitrary fresh seams work.
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstdlib>
#include <iostream>
#include <string>
#include <vector>
namespace {
using namespace std;
constexpr int K=16384,H=K/2,origin=H*K+H;
constexpr int turn[4]={1,-K,-1,K};
const string W="10110000110110000110000110100001011110000100100001111010000100001111010000101100111100110000110010110110";
int row;
void need(bool b,const char* msg){
    if(!b){cerr<<row<<" "<<msg<<endl;exit(2);}
}
int get(){int x;need(bool(cin>>x),"missing integer");return x;}
int point(int x,int y){
    need(x>-H+32&&x<H-32&&y>-H+32&&y<H-32,"point");
    return origin+x+y*K;
}
int axis(int p,int a){
    int x=(p&(K-1))-H,y=(p/K)-H;
    int s=abs(a)==1?x+y:x-y;
    return a>0?s:-s;
}
struct Cut {
    int a,m,q,b;
    int state(int p) const {
        int t=axis(p,a)-b;
        return t<0?-1:t>=4*q?1:0;
    }
};
uint8_t ink[K*K];
vector<int> sites;
uint64_t work=0;
struct Counter{int all=0,early=0;};
template<int D> void measure(){
    int n=get(),dir=get();
    need(n>=312&&n<=5000000&&-2<=dir&&dir<=2&&dir,"bounds");
    int seed[D],hit[D];
    for(int i=0;i<D;i++){
        int x=get(),y=get();hit[i]=get();
        int p=seed[i]=point(x,y);
        need(!ink[p],"repeated seed");ink[p]=1;
    }
    Cut g[D];
    for(int i=0;i<D;i++){
        auto& f=g[i];f={get(),get(),get(),get()};
        need(-2<=f.a&&f.a<=2&&f.a&&0<f.q&&f.q<=512&&0<f.b&&f.b<K,"cut");
        need(f.m>0&&f.m<(1<<D),"mask");
        for(int j=0;j<D;j++)need(f.state(seed[j])==((f.m>>j&1)?1:-1),"mask condition");
    }
    sites.clear();
    int p=origin,v=0,count=0;
    size_t split=0;
    int tail[105];char suffix[312];
    for(int t=0;t<n;t++){
        if(!(t&31))need((p&(K-1))>32&&(p&(K-1))<K-33&&p>33*K&&p<(K-33)*K,"guard");
        int b=ink[p];
        if(b<2){
            if(b){
                need(count<D&&seed[count]==p&&hit[count]==t,"first contact");
                if(++count==D)split=sites.size();
            }
            sites.push_back(p);
        }
        if(t>=n-312)suffix[t-n+312]=char('0'+(b&1));
        if(t>=n-104)tail[t-n+104]=p;
        int u=turn[t&3];ink[p]=(b^1)|2;v^=-(b&1);
        p+=u+(v&(-2*u));
    }
    tail[104]=p;
    work+=n;
    need(count==D&&split<sites.size()&&sites[split]==seed[D-1],"all contacts");
    need(string(suffix,suffix+312)==W+W+W,"standard suffix");
    need(axis(p,dir)-axis(tail[0],dir)==4&&axis(p,3-abs(dir))==axis(tail[0],3-abs(dir)),"drift");
    int end=0;
    for(int j=0;j<D;j++){
        int h=g[j].state(tail[0]);
        need(h&&g[j].a*h!=-dir,"terminal side");
        if(h>0)end|=1<<j;
        for(int u:tail)need(g[j].state(u)==h,"tail visits strip");
    }
    Counter tally[D][1<<D]{};
    for(size_t l=0;l<sites.size();l++){
        int a=sites[l];ink[a]=0;
        int ix=-1,high=0;
        for(int j=0;j<D;j++){
            int h=g[j].state(a);
            if(h>0)high|=1<<j;
            if(!h){
                need(ix<0,"double strip visit");
                ix=j;
            }
        }
        if(ix<0)continue;
        auto& c=tally[ix][high];c.all++;
        if(l<split)c.early++;
    }
    cout<<row<<' '<<end;
    for(int j=0;j<D;j++)for(int m=0;m<(1<<D);m++){
        auto c=tally[j][m];
        if(c.all)cout<<' '<<j<<' '<<m<<' '<<c.all<<' '<<c.early;
    }
    cout<<'\n';
}
}
int main(){
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);
    need(W.size()==104,"reference");
    int d;
    while(std::cin>>d){
        if(d==2)measure<2>();
        else if(d==3)measure<3>();
        else if(d==4)measure<4>();
        else need(false,"dimension");
        row++;
    }
    need(std::cin.eof(),"format");
    std::cout<<"done "<<row<<' '<<work<<'\n';
}
