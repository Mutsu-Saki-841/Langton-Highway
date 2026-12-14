// Generate every minimal obstruction through a length cutoff.
// All local choices are exact. Zero-based time t represents a word of
// t bits. A first return must have t divisible by four.
#include <array>
#include <cstdint>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <string>
using namespace std;
constexpr int M=64, K=2*M+3, start=K*K/2;
constexpr int step[]={K,1,-K,-1};
int n;
array<unsigned char,K*K> board;
uint64_t counts[M+2]{},nodes;
char buf[M+2]{};
ofstream file;
void walk(int t,int p,int h,int f,int d){
    nodes++;
    if(p==start){
        if(t%4)abort();
        counts[t+1]+=2;
        if(file.is_open()){
            buf[t]='0';
            file.write(buf,t+1);file.put('\n');
            for(int j=0;j<=t;j++)file.put('1'-(buf[j]-'0'));
            file.put('\n');
        }
        return;
    }
    if(t+max(abs(f),abs(d))>=n)return;
    auto avail=board[p];
    for(int b=0;b<2;b++)if(avail&(1<<b)){
        int a=(h+1+2*b)&3;
        buf[t]=char('0'+b);
        board[p]=2-b;
        walk(t+1,p+step[a],a,f+(a<2?1:-1),d+((a==1||a==2)?1:-1));
    }
    board[p]=avail;
}
int main(int argc,char**argv){
    if(argc!=2&&argc!=3)return 1;
    n=stoi(argv[1]);
    if(n<5||n>M+1||n%4!=1)return 1;
    if(argc==3){file.open(argv[2],ios::binary);if(!file)return 1;}
    board.fill(3);buf[0]='0';walk(1,start+1,1,1,1);
    uint64_t sum=0;
    for(int i=5;i<=n;i+=4){cout<<i<<' '<<counts[i]<<'\n';sum+=counts[i];}
    cout<<"total "<<sum<<" nodes "<<nodes<<'\n';
    if(file.is_open()){file.close();if(!file)return 1;}
}
