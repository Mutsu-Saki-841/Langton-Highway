// Optional witness search for the finite coverage table. It is enough to
// replay the selected witnesses with verify.py, independently of this search.
// argv[1], argv[2], ... are the largest E to try for mass 4, 5, ... .
#include <array>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>
using namespace std;
constexpr int LAG=7, SIDE=2048, ORIGIN=(SIDE+1)*(SIDE/2);
constexpr int step[4]={SIDE,1,-SIDE,-1};
constexpr char W[]="10110000110110000110000110100001011110000100100001111010000100001111010000101100111100110000110010110110";
static_assert(sizeof(W)==105);
int readW(int i){return W[(i+104)%104]-'0';}
void check(bool ok){if(!ok)throw runtime_error("search check failed");}
int x(int z){return z%SIDE-SIDE/2;}
int y(int z){return z/SIDE-SIDE/2;}
using Byte=unsigned char;
Byte board[SIDE*SIDE]; // 0 unseen, 1 white at next visit, 2 black at next visit
struct Tail {
    vector<int> black,white;
    void build(int p,int d,int horizon){
        int z=ORIGIN,h=d,drift=0;
        for(int j=0;4*j<=horizon+16;++j){
            for(int k=0;k<104;++k){
                int bit=readW(p+k);
                if(board[z]) check(board[z]==bit+1);
                else {
                    check(!bit||j<3);
                    (bit?black:white).push_back(z-ORIGIN);
                }
                board[z]=2-bit;
                h=(h+1+2*bit)&3;
                z+=step[h];
                check(abs(x(z))+horizon<1024&&abs(y(z))+horizon<1024);
            }
            if(!j){
                check(abs(x(z))==2&&abs(y(z))==2);
                drift=z-ORIGIN;
            }
            check(h==d&&z==ORIGIN+(j+1)*drift);
        }
        for(int offset:black)board[ORIGIN+offset]=0;
        for(int offset:white)board[ORIGIN+offset]=0;
    }
} tail[4][104];
vector<int> match[1<<(LAG+1)],initial[1<<LAG];
int cap[530],sites[30];
uint64_t nodes=0,tests=0,hits=0;
void close(int z,int d,int used,int p,int e,int limit){
    ++tests;
    auto const &w=tail[d][p];
    for(int off:w.black){
        Byte old=board[z+off];
        if(old==1)return;
        if(!old){
            if(used==limit)return;
            sites[used++]=z+off;
        }
    }
    for(int off:w.white)if(board[z+off]==2)return;
    ++hits;
    cout<<e<<' '<<used;
    for(int j=0;j<used;++j)cout<<' '<<x(sites[j])<<' '<<y(sites[j]);
    cout<<'\n';
}
void walk(int t,int used,int z,int d,unsigned suffix){
    ++nodes;
    if(t>=LAG){
        auto const &options=(t==LAG)?initial[suffix]:match[suffix&((1<<(LAG+1))-1)];
        for(int p:options)close(z,d,used,p,t-LAG,cap[t]);
    }
    if(used>cap[t+1])return;
    Byte old=board[z];
    if(!old&&used<cap[t+1]){
        board[z]=1;sites[used]=z;
        int h=(d+3)&3;
        walk(t+1,used+1,z+step[h],h,2*suffix+1);
    }
    int b=(old==2);
    board[z]=2-b;
    int h=(d+1+2*b)&3;
    walk(t+1,used,z+step[h],h,2*suffix+b);
    board[z]=old;
}
int main(int argc,char**argv){
    check(2<=argc&&argc<=16);
    ios::sync_with_stdio(false);
    fill(cap,cap+530,-1);
    int horizon=stoi(argv[1])+LAG;
    check(0<=horizon&&horizon<=520);
    for(int j=1;j<argc;++j){
        int end=stoi(argv[j])+LAG;
        check(end<=horizon&&(j==1||end<=stoi(argv[j-1])+LAG));
        for(int i=0;i<=end;++i)cap[i]=j+3;
    }
    for(int p=0;p<104;++p){
        for(int d=0;d<4;++d)tail[d][p].build(p,d,horizon);
        int code=0;
        for(int i=LAG;i>=1;--i)code=code*2+readW(p-i);
        initial[code].push_back(p);
        match[code+((1-readW(p-LAG-1))<<LAG)].push_back(p);
    }
    walk(0,0,ORIGIN,0,0);
    cout.flush();
    check(cout.good());
    cerr<<"nodes "<<nodes<<" tests "<<tests<<" hits "<<hits<<'\n';
}
