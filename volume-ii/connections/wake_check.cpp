// Independent verifier: direct trail and interval placement. No profile
// catalogue is used. The only input is the standard reading below.
#include <algorithm>
#include <cstdlib>
#include <iostream>
#include <string>
#include <set>
#include <vector>
#include <map>
#include <utility>
using namespace std;
const string w="10110000110110000110000110100001011110000100100001111010000100001111010000101100111100110000110010110110";
const int X[]={0,1,0,-1},Y[]={1,0,-1,0};
enum { GAP=1, LIGHT=2, DARK=4 };
constexpr int D=620, T=480;
int paint[2*D][2*D],forced[2][2*T+1][2];
int wake[11][2],rootx,rooty,peak,p,duration,reach,budget=10;
string history;
bool cross;
set<string> legal;
long long nodes;
void verify(bool b,const char* msg){
    if(!b){cerr<<"verification failed "<<msg<<" "<<p<<" "<<history<<endl;exit(2);}
}
void move_ant(int& x,int& y,int& h,int b){
    if(b==1)h=(h+3)%4;
    else h=(h+1)%4;
    x+=X[h];y+=Y[h];
}
void standard(){
    map<pair<int,int>,map<int,int>> v;
    int x=0,y=0,h=0;
    for(int i=0;i<104;i++){
        legal.insert((w+w).substr(i,8));
        int z=w[i]-'0',r=(y%2+2)%2;
        v[{x+y+7,r}][i+52*(r-y)]=z;
        move_ant(x,y,h,z);
    }
    verify(v.size()==22&&x==-2&&y==2&&h==0,"classes");
    for(auto entry:v){
        int last=1;
        for(auto at:entry.second){verify(at.second!=last,"alternation");last=at.second;}
        wake[entry.first.first][entry.first.second]=1-last;
    }
}

int up[2];
bool fits(int side,int lower,int start){
    // Only old black first reads require any band. All other specified
    // rows may be left uncovered. Consider the leftmost such demand.
    int t=start;
    while(t<=up[side] && !((forced[side][t][0]|forced[side][t][1])&DARK))++t;
    if(t>up[side])return true;
    for(int c=lower;c<=t+5;c+=2){
        if(c+5<t)continue;
        for(int rotation:{-1,1})for(int parity:{0,1}){
            bool valid=true;
            for(int r=c-5;r<=min(up[side],c+5);r++)for(int q=0;q<2;q++){
                int flags=forced[side][r][q],bit=wake[5+rotation*(r-c)][q^parity];
                if((flags&GAP)||(bit?(flags&LIGHT):(flags&DARK)))valid=false;
            }
            if(valid && fits(side,c+12,c+6))return true;
        }
    }
    return false;
}
void traverse(int x,int y,int h,int spent,int n){
    nodes++;duration=max(duration,n);
    reach=max(reach,abs(x-rootx)+abs(y-rooty));
    verify(n<T && abs(x-rootx)+abs(y-rooty)<=60,"horizon");
    int old=paint[D+x][D+y];
    int row=cross?y-x:abs(x+y+2), side=cross?0:(x+y+2<0);
    int v=((cross?x:y)%2+2)%2;
    int lower=cross?13:12;
    if(cross)while(lower-5<=peak)lower+=2;
    auto follow=[&](int b,int extra){
        paint[D+x][D+y]=2-b;
        history.push_back(char('0'+b));
        int u=x,z=y,g=h;
        move_ant(u,z,g,b);
        traverse(u,z,g,spent+extra,n+1);
        history.pop_back();
        paint[D+x][D+y]=old;
    };
    for(int b=0;b<=1;b++){
        if(old&&old!=b+1)continue;
        string s=history.substr(history.size()-7)+char('0'+b);
        if(!legal.count(s))continue;
        if(old)follow(b,0);
        else if(row<lower-5){
            if(spent+b<=budget)follow(b,b);
        }else{
            for(int add=0;add<=b;add++){
                if(spent+add>budget)continue;
                int& q=forced[side][row][v];
                int save=q,limit=up[side];
                q|=b?(add?GAP:DARK):LIGHT;
                up[side]=max(limit,row);
                if(fits(side,lower,lower-5))follow(b,add);
                up[side]=limit;q=save;
            }
        }
    }
}
int main(int argc,char**argv){
    standard();
    verify(argc==1||argc==3,"arguments");
    int filter=argc==3?atoi(argv[2]):-1;
    if(argc==3)budget=atoi(argv[1]);
    verify(budget>=1&&budget<=15,"budget");
    int x=40,y=-40,h=0,events=0;
    peak=-1000;
    for(int i=-2080;i<104;i++){
        int bit=w[(i+2080)%104]-'0';
        int& old=paint[D+x][D+y];
        verify(!old||old==1+bit,"prehistory");
        if(i>=0&&!old&&legal.count(history.substr(history.size()-7)+'1')&&(filter<0||filter==i)){
            p=i;rootx=x;rooty=y;
            verify(!bit&&y-x<=peak,"first difference");
            old=1;events++;
            history.push_back('1');
            int a=x,b=y,g=h;
            move_ant(a,b,g,1);
            for(int mode=0;mode<=1;mode++){
                cross=mode!=0;nodes=duration=reach=0;
                traverse(a,b,g,1,1);
                cout<<(cross?"transverse":"parallel")<<" "<<p<<" "<<nodes<<" "<<duration<<" "<<reach<<endl;
                if(budget<=10)verify(duration<=230&&reach<=25,"certificate");
            }
            history.pop_back();
        }
        peak=max(peak,y-x);
        history.push_back(char('0'+bit));old=2-bit;
        move_ant(x,y,h,bit);
    }
    verify(events==(filter<0?7:1),"first change count");
}
