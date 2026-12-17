// Cartesian replay for the transverse support of the two parallel arms.
// No include files from the search code. Raw input: phase, heading,
// import budget and word with the seven closing copies of W removed.
#include <algorithm>
#include <array>
#include <cstdio>
#include <cstdlib>
#include <iostream>
#include <map>
#include <string>
#include <vector>
using namespace std;
const string W="10110000110110000110000110100001011110000100100001111010000100001111010000101100111100110000110010110110";
const int Q=4096,DX[4]={0,1,0,-1},DY[4]={1,0,-1,0};
static unsigned char board[Q][Q];
static long long cases;
void need(bool b,int code){if(!b){cerr<<"input "<<cases<<" check "<<code<<'\n';exit(2);}}
struct Point {
    int x=0,y=0,h=0;
    unsigned char& val() const{
        need(abs(x)<Q/2&&abs(y)<Q/2,1);
        return board[x+Q/2][y+Q/2];
    }
    void step(int b){
        h=(h+1+2*b)%4;
        x+=DX[h];y+=DY[h];
    }
    int row()const{return x+y+2;}
};
struct Profile{
    int s,lo,hi,q;
    vector<int> inputs;
    array<int,4> gains()const{
        int a=100000,b=-a,c=a,d=b;
        for(int i:inputs){
            if(min(abs(i),abs(i-s))<=5){a=min(a,i);b=max(b,i);}
            c=min(c,i);d=max(d,i);
        }
        need(a<=b&&q==int(inputs.size()),2);
        return {hi-b,a-lo,hi-d,c-lo};
    }
};
Profile combine(Profile a,Profile b){
    a.lo=min(a.lo,b.lo+a.s);a.hi=max(a.hi,b.hi+a.s);
    for(int j:b.inputs)a.inputs.push_back(j+a.s);
    a.s+=b.s;a.q+=b.q;
    return a;
}
struct Price{
    int n=0;
    array<int,4> maxima{-1,-1,-1,-1};
    array<long long,4> at{};
    void add(const Profile &a){
        n++;
        auto g=a.gains();
        for(int j=0;j<4;j++)if(g[j]>maxima[j]){maxima[j]=g[j];at[j]=cases;}
    }
};
map<pair<int,int>,Price> prices;
map<int,Price> delayed;
vector<Profile> small;
vector<Point> seen;
int main(){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    vector<Point> arm;
    Point z;
    for(int k=0;k<104;k++){arm.push_back(z);z.step(W[k]-48);}
    need(z.x==-2&&z.y==2&&z.h==0,3);
    int p,h,q;
    string u,tail;
    for(int k=0;k<7;k++)tail+=W;
    while(cin>>p>>h>>q>>u){
        cases++;
        need(h==0||h==2,4);need(q>=11&&q<=24&&0<=p&&p<104,5);
        if(u=="-")u.clear();
        auto start=arm[p];
        int f=0;
        auto touch=[&](Point w,int bit){
            unsigned char& col=w.val();
            if(!col){f+=bit;seen.push_back(w);}
            else need(col==bit+1,6);
            col=2-bit;
        };
        for(int i=-4200;i<p;i++){
            int j=(i+4264)%104,t=(i-j)/104;
            auto w=arm[j];w.x-=2*t;w.y+=2*t;
            touch(w,W[j]-48);
        }
        need(f==22&&W[p]=='0'&&!start.val()&&abs(start.row())<=5,7);
        Profile a{0,-5,5,q,{}};
        int j=0;
        for(char ch:u+tail){
            if(j==int(u.size())){
                need(start.h==h,8);
                a.s=start.x+start.y+(h==2?4:0);
                if(h==2)need(q>=15&&abs(a.s)>=12&&a.s%2==0,9);
            }
            int b=ch-48,r=start.row();
            need((b==0||b==1)&&(j||b),10);
            a.lo=min(a.lo,r);a.hi=max(a.hi,r);
            if(b&&!start.val())a.inputs.push_back(r);
            touch(start,b);start.step(b);j++;
        }
        need(f==22+q&&start.h==h&&a.s==start.x+start.y+(h==2?4:0),11);
        need(a.lo<=a.s-5&&a.hi>=a.s+5,12);
        prices[{h,q}].add(a);
        if(q<=13){
            need(h==0&&(q==11||q==13),13);
            if(q==11)need(p==14&&a.s==2,14);
            small.push_back(a);
        }
        for(Point w:seen)w.val()=0;
        seen.clear();
    }
    need(cin.eof(),15);
    cout<<"single "<<cases<<"\nheading q n arm+ arm- all+ all- witness1 witness2 witness3 witness4\n";
    for(const auto& [k,c]:prices){
        cout<<k.first<<' '<<k.second<<' '<<c.n;
        for(auto w:c.maxima)cout<<' '<<w;
        for(auto w:c.at)cout<<' '<<w;
        cout<<'\n';
    }
    for(auto& a:small)for(auto& b:small)if(a.q+b.q<=24){
        Profile z=combine(a,b);delayed[z.q].add(z);
    }
    for(const auto& [q,c]:delayed){
        cout<<"pair "<<q<<' '<<c.n;
        for(auto w:c.maxima)cout<<' '<<w;
        cout<<'\n';
    }
}
