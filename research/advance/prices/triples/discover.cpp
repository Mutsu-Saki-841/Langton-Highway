// Optional finite search for the 1780-letter wave. No upper witness or
// exclusion relies on completeness of this search. Use audit.cpp to verify.
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstdlib>
#include <iostream>
#include <stdexcept>
#include <string>
using namespace std;

namespace {
constexpr int K=2048, C=K/2, origin=C*(K+1), limit=360000;
constexpr int moveBy[]={K,1,-K,-1};
constexpr int M=1780,P=624,drift=-12*(K+1);
const string W="10110000110110000110000110100001011110000100100001111010000100001111010000101100111100110000110010110110";
int xy(int x,int y){return origin+x+K*y;}
int X(int p){return p%K-C;}
int Y(int p){return p/K-C;}
int H(int p){return -X(p)-Y(p);}
bool safe(int p){return p>K&&p<K*(K-1)&&abs(X(p))<C-1;}
int bad[1024][6];
uint32_t phase0;
uint8_t board[K*K],previous[limit],bit[limit],heading[limit];
int loc[limit],height[limit];

void init(){
    for(int r=5;r<=10;++r){
        for(auto& a:bad)a[r-5]=1;
        for(int j=0;j<104;++j){
            int u=0;
            for(int i=0;i<r;++i)u=2*u+W[(i+j)%104]-'0';
            for(int a=u;a<1024;a+=1<<r)bad[a][r-5]=0;
        }
    }
    for(char c:W)phase0=phase0*2+c-'0';
}

struct State{
    int p=origin,h=0,t=0,n=0,last=0;
    uint32_t k=0;
    void advance(int b){
        loc[t]=p;previous[t]=board[p];board[p]=uint8_t(3-b);
        h=(h+1+2*b)%4;p+=moveBy[h];
        k=k*2+b;
        ++t;
        if(bad[k&1023][1]){n+=int(t>=6);last=t;}
    }
    void next(){advance(board[p]&1);}
    void record(){
        bit[t]=board[p]&1;heading[t]=uint8_t(h);height[t]=H(p);
        next();
    }
};
void undo(int start,int stop){
    while(stop>start){--stop;board[loc[stop]]=previous[stop];}
}
bool test(State z){
    int start=z.t;
    for(char c:W){
        if(!safe(z.p)||(board[z.p]&1)!=c-'0'){undo(start,z.t);return false;}
        z.next();
    }
    undo(start,z.t);
    return true;
}

// Retain a pair whose first detected return to the specified slab enters
// along one particular phase-zero line. These are discovery bounds only.
void caps(){
    for(int id,x,y,u,v;cin>>id>>x>>y>>u>>v;){
        int a=xy(x,y),b=xy(u,v);
        board[a]=board[b]=1;
        int seen=0;
        State z;
        while(z.t<230000&&z.n<14000&&safe(z.p)){
            if(board[z.p]==1)++seen;
            if(seen==2){
                if(z.k==phase0&&(z.h==1||z.h==3)&&H(z.p)>=220&&H(z.p)<224&&test(z)){
                    if(z.p==xy(-115,-106)&&z.h==1)
                        cout<<id<<' '<<z.t<<' '<<x<<' '<<y<<' '<<u<<' '<<v<<'\n';
                    break;
                }
                if(z.t-z.last>25500)break;
            }
            z.next();
        }
        undo(0,z.t);board[a]=board[b]=0;
    }
}

// Branch over first reads of a lower site. Record nonstandard motion
// reaching height 290 as a source of possible periodic-wave alignments.
void feet(){
    State z;
    board[xy(-276,-256)]=board[xy(-272,-256)]=1;
    while(z.t<32133)z.next();
    if(z.p!=xy(-115,-106)||z.h!=1)throw runtime_error("reference line");
    int id=0;
    while(z.t<180000&&z.n<11000&&z.t-z.last<13700&&safe(z.p)){
        if(!board[z.p]&&-125<=H(z.p)&&H(z.p)<=115&&abs(X(z.p)-Y(z.p))<155){
            State y=z;
            y.advance(1);y.last=y.t;
            while(y.t<limit-2000&&y.t<z.t+145000&&y.n<11000&&
                    y.t-y.last<13500&&safe(y.p)){
                if(H(y.p)==290&&y.t-y.last<130){
                    cout<<id++<<' '<<X(z.p)<<' '<<Y(z.p)<<' '<<y.t-32133<<'\n';
                    break;
                }
                y.next();
            }
            undo(z.t,y.t);
        }
        z.next();
    }
}

int minimum(int a,int b){return *min_element(height+a,height+b);}
int maximum(int a,int b){return *max_element(height+a,height+b);}
bool renewed(State z){
    for(int j=0;j<832;++j)if(bit[z.t-1-j]!=W[103-j%104]-'0')return false;
    int x=(z.h==0||z.h==3)?-1:1,y=z.h<=1?1:-1;
    int at=X(z.p)*x+Y(z.p)*y;
    for(int i=0;i<z.t-312;++i)if(X(loc[i])*x+Y(loc[i])*y>=at)return false;
    return true;
}
bool translated(int t){
    return loc[t+M]==loc[t]+drift&&heading[t+M]==heading[t]&&bit[t+M]==bit[t];
}
void join(int id,int label,int n,int mid,int x,int y,int a,int b,int c,int d,int offset){
    int j1=xy(x-2*n,y-2*n),j2=xy(a-2*n,b-2*n),j3=xy(c,d);
    if(j1==j2||j1==j3||j2==j3)return;
    board[j1]=board[j2]=board[j3]=1;
    State z;
    int touched=0,t1=-1,t3=-1,trial=0;
    bool settled=false;
    while(z.t<limit-1500&&z.n<=14500&&safe(z.p)){
        if(board[z.p]==1){
            if(++touched==1)t1=z.t;
            if(touched==3)t3=z.t;
        }
        z.record();
        if(touched<3||z.t-t3<1040||z.t-z.last<1040||z.k!=phase0||z.t-trial<104)continue;
        trial=z.t;
        if(renewed(z)){settled=true;break;}
    }
    undo(0,z.t);board[j1]=board[j2]=board[j3]=0;
    if(!settled)return;
    int e=z.t-104;
    while(e>0&&bit[e-1]==bit[e+103])--e;
    mid+=208*n;
    if(t1<9977+2*P||mid+104>e||mid<t1+104||t3<mid)return;
    if(loc[mid]!=xy(-115,-106)||heading[mid]!=1)return;
    int s=mid,t=mid;
    while(s>t1&&bit[s-1]==W[103-(mid-s)%104]-'0')--s;
    while(t<e&&bit[t]==W[(t-mid)%104]-'0')++t;
    if(t-s<2*P)return;
    int u=mid+offset,v=u;
    if(u<t||u+M>=e||!translated(u))return;
    while(u>t&&translated(u-1))--u;
    while(v+M<e&&translated(v))++v;
    v+=M;
    if(v-u<2*M)return;
    int lo=1+max({0,H(j3),maximum(0,9977+P),maximum(t-P,u+M)});
    int hi=min({H(j1),H(j2),minimum(t1-P,s+P),minimum(v-M,e+P)})-24;
    if(lo>hi)return;
    array<int,6> price{},rate{};
    int suffix=0;
    for(int i=0;i<e+104;++i){
        suffix=(suffix*2+bit[i])&1023;
        for(int r=0;r<6;++r){
            if(i>=4+r)price[r]+=bad[suffix][r];
            if(i>=u+M&&i<u+2*M)rate[r]+=bad[suffix][r];
        }
    }
    if(price[1]!=z.n||rate[1]!=163)return;
    for(int item:{X(j1),Y(j1),X(j2),Y(j2),X(j3),Y(j3),e,t1,s,t,u,v,lo,z.h})cout<<item<<' ';
    for(int item:price)cout<<item<<' ';
    for(int item:rate)cout<<item<<' ';
    cout<<id<<' '<<label<<' '<<n<<' '<<hi<<'\n';
}
void combine(){
    int id,label,t,x,y,a,b,c,d,offset;
    while(cin>>id>>label>>t>>x>>y>>a>>b>>c>>d>>offset){
        for(int n=0;n<6;++n)join(id,label,n,t,x,y,a,b,c,d,offset);
    }
}
}
int main(int argc,char**argv){
    if(argc!=2)return 2;
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    init();
    string task(argv[1]);
    if(task=="caps")caps();
    else if(task=="feet")feet();
    else if(task=="combine")combine();
    else return 2;
    cout.flush();
    if(!cout.good()||(!cin.eof()&&task!="feet"))return 1;
}

