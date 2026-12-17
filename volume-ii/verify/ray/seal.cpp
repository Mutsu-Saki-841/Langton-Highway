// Independent, Cartesian replay of every surviving leaf, plus suffix counts.
// Input p, heading (N,E,S,W), cost, u ('-' if empty). Read W^7 implicitly.
// No generated headers, branch compression or shared geometry subroutines.
#include <algorithm>
#include <array>
#include <bitset>
#include <cstdlib>
#include <iostream>
#include <map>
#include <set>
#include <string>
#include <vector>
using namespace std;
static const string W="10110000110110000110000110100001011110000100100001111010000100001111010000101100111100110000110010110110";
static string C,S;
static constexpr int T=4200,N=4096;
static unsigned char color[N*N];
static int loc[9000],x[9000],y[9000],h[9000];
static int vx[]={0,1,0,-1},vy[]={1,0,-1,0};
static int dx[]={-1,1,1,-1},dy[]={1,1,-1,-1};
static bitset<(1<<21)> allowed[3];
static int r[]={8,9,21};
static long long countrows;
static void need(bool cond,int line){
    if(!cond){cerr<<"failed at row "<<countrows<<" source "<<line<<'\n';exit(1);}
}
#define req(X) need((X),__LINE__)
static void prepare(){
    req(W.size()==104);
    C=W.substr(64);
    for(int i=0;i<40;i++)C+=W;
    S=C.substr(T-728);
    x[T]=y[T]=h[T]=0;
    for(int i=T-1;i>=0;i--){
        int z=h[i+1];
        x[i]=x[i+1]-vx[z];y[i]=y[i+1]-vy[z];h[i]=(z+3+2*(C[i]-'0'))%4;
    }
    for(int i=0;i<104;i++)for(int t=0;t<3;t++){
        int word=0;
        for(int a=0;a<r[t];a++)word=2*word+W[(i+a)%104]-'0';
        allowed[t].set(word);
    }
}
struct Bounds{
    int count=0,lo=9000,hi=-9000,nine=0,longer=0,peak=0;
    void put(int e,int a,int b,int c){
        count++;lo=min(lo,e);hi=max(hi,e);nine=max(nine,a);longer=max(longer,b);peak=max(peak,c);
    }
};
static Bounds dist[32];
static map<pair<int,int>,int> nums; // cost, earliest entry
static vector<int> imp;
struct Supply{
    int left=99,right=99,maxover=0,wider=0,cnt=0,spare=0; unsigned char cells[111][111]={};
    void put(int d,int e,int ov,int n,int w){
        spare=max(spare,w);
        sort(imp.begin(),imp.end());
        for(int a=0;a<int(imp.size());a++)for(int b=a;b<int(imp.size());b++){
            int i=imp[a]+55,j=imp[b]+55;
            req(i>=0&&j<=110);
            cells[i][j]=max<int>(cells[i][j],b-a+1);
        }
        left=min(left,d);right=min(right,e);maxover=max(maxover,ov);
        wider=max(n,wider);cnt++;
    }
};
static map<pair<int,int>,Supply> supply;
static map<array<int,3>,pair<int,string>> anomaly;
static void leaf(int p,int g,int q,string u){
    ++countrows;
    if(u=="-")u.clear();
    req(0<=p&&p<104&&W[p]=='0'&&0<=g&&g<=3&&11<=q&&q<=24);
    string w=C+W.substr(0,p)+u+S;
    int j=T+p,n=int(w.size()),b=n-728;
    req(n<8300&&w[j]=='1');
    int fresh=0,back=0,first9=0,first21=0;
    imp.clear();
    for(int t=0;t<n;t++){
        int bit=w[t]-'0';
        req((bit==0||bit==1)&&abs(x[t])<N/2&&abs(y[t])<N/2);
        int a=loc[t]=(x[t]+N/2)*N+y[t]+N/2;
        if(t==j)req(fresh==22&&!color[a]);
        if(t>=j)req(y[t]-x[t]>=-130);
        if(color[a])req(color[a]==bit+1);
        else if(bit){fresh++;if(t>=j)imp.push_back(x[t]+y[t]+2);}
        color[a]=2-bit;
        int f=h[t+1]=(h[t]+1+2*bit)&3;
        x[t+1]=x[t]+vx[f];y[t+1]=y[t]+vy[f];
        if(t>=j-20&&t<b+20){
            back=(back*2+bit)&((1<<21)-1);
            if(t>=j){
                req(allowed[0][back&255]);
                if(t<b+8)first9+=!allowed[1][back&511];
                first21+=!allowed[2][back];
            }
        }
    }
    req(fresh==22+q&&int(imp.size())==q&&h[b]==g&&h[n]==g);
    req(x[n]-x[b]==14*dx[g]&&y[n]-y[b]==14*dy[g]);
    // Earliest possible terminal suffix. This checks the exact split point.
    for(int a=j;a<=b;a++){
        if(w[a]!='1'||w.compare(a,728,S))continue;
        int dir=h[a],goal=dx[dir]*x[a+728]+dy[dir]*y[a+728];
        bool ok=(dir!=2||goal>=22);
        for(int t=dir==2?j:0;t<a&&ok;t++)ok=dx[dir]*x[t]+dy[dir]*y[t]<goal-20;
        req(ok==(a==b));
    }
    if(g==2){
        int s=x[n]+y[n]+4,m=min(0,s)-5,M=max(0,s)+5;
        req(q>=15&&abs(s)>=12&&s%2==0);
        int over=0,d=0,e=0;
        for(int a:imp){
            d+=abs(a)<=5;e+=abs(a-s)<=5;
        }
        set<int> targets,candidates;
        for(int t=j;t<n;t++){
            int i=x[t]+y[t]+2;
            req(abs(i)<=55);
            over=max({over,m-i,i-M});
            if(color[loc[t]]!=2)continue;
            if(m<=i&&i<=M&&min(abs(i),abs(i-s))<=6)continue;
            for(int z=i-5;z<=i+5;z++)
                if(z%2==0&&abs(z)>=12&&abs(z-s)>=12){targets.insert(z);candidates.insert(loc[t]);}
        }
        int latest=-99999,wider=0;
        for(int z:targets)if(z>=latest+12){latest=z;wider++;}
        supply[{q,s}].put(d,e,over,wider,int(candidates.size()));
        if(wider>1||!d||!e)anomaly.try_emplace(array<int,3>{q,s,3*wider-(d==0)-2*(e==0)},p,u);
    }
    int v=0,peak=0;
    for(int i=0;i<n;i++)color[loc[i]]=0;
    for(int i=n-1;i>=0;i--){
        int a=loc[i],bit=w[i]-'0';
        if(color[a]){req(color[a]==2-bit);v-=1-bit;}
        color[a]=bit+1;v+=bit;peak=max(peak,v);
    }
    for(int i=0;i<n;i++)color[loc[i]]=0;
    req(v==fresh&&peak==fresh);
    int E=b;
    while(E&&w[E-1]==W[(E-1-b+10400)%104])--E;
    req(E>=j-19&&first9&&first21);
    dist[q].put(E-j,first9,first21,peak);
    nums[{q,E}]++;
}
int main(){
    ios::sync_with_stdio(false);cin.tie(nullptr);prepare();
    int p,g,q;string u;
    while(cin>>p>>g>>q>>u)leaf(p,g,q,u);
    req(cin.eof()&&countrows>0);
    cout<<"leaves "<<countrows<<'\n';
    cout<<"bounds q count earliest latest N9 N21 peak\n";
    for(int t=11;t<25;t++){
        auto a=dist[t];
        if(a.count)cout<<t<<' '<<a.count<<' '<<a.lo<<' '<<a.hi<<' '<<a.nine<<' '<<a.longer<<' '<<a.peak<<'\n';
    }
    cout<<"reversals q shift count incoming outgoing excess supplied unassigned\n";
    for(auto [i,l]:supply)cout<<i.first<<' '<<i.second<<' '<<l.cnt<<' '<<l.left<<' '<<l.right<<' '<<l.maxover<<' '<<l.wider<<' '<<l.spare<<'\n';
    for(auto& [i,l]:supply){
        for(int a=0;a<111;a++)for(int b=a;b<111;b++)if(l.cells[a][b])
            cout<<"interval "<<i.first<<' '<<i.second<<' '<<a-55<<' '<<b-55<<' '<<int(l.cells[a][b])<<'\n';
    }
    for(auto& [key,a]:anomaly)cout<<"exception "<<key[0]<<' '<<key[1]<<' '<<key[2]<<' '<<a.first<<' '<<a.second<<'\n';
    cout<<"q,E0,multiplicity\n";
    for(auto [i,n]:nums)cout<<i.first<<','<<i.second<<','<<n<<'\n';
}
