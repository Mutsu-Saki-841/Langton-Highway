// Independent physical-board check for REVERSE-DESCENT.md.
// We forbid a white read on entry from the south (heading north).
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
using namespace std;
constexpr int N=26, W=2*N+3;
int cells[W][W]; // 0 untouched, 1 white, 2 black
constexpr int dx[]={1,0,-1,0},dy[]={0,1,0,-1};
uint64_t counts[N+1];
int score[4][2],self_score[4];
bool extreme[N+1];
void visit(int x,int y,int direction,int initial,int n,
           int m,int black,int self,int up,int opening,int initialV){
    if(n>0){
        ++counts[n];
        int v=n+2*(up+opening)-2*m;
        score[initial][n%2]=max(score[initial][n%2],v);
        extreme[n]|=v==3;
        if(v>3)throw 1;
        if(direction%2==1){ // only whole V,H pairs after a possible H
            int num=n/2;
            int expected=num+2*up+(initialV==1)-(direction==1);
            if(expected!=black)throw 2;
            self_score[initial]=max(self_score[initial],self-up);
            if(self>up)throw 3;
        }
    }
    if(n==N)return;
    int previous=cells[x][y];
    for(int bit=0;bit<=1;++bit){
        if(previous && previous!=1+bit)continue;
        if(direction==1 && !bit)continue;
        int next=(direction+(bit?1:3))%4;
        cells[x][y]=2-bit;
        visit(x+dx[next],y+dy[next],next,initial,n+1,
              m+(bit&&!previous),black+bit*(n>0 || initial%2),self+(bit&&previous),
              up+(direction==0 && bit && n>0),opening+(direction==0 && bit && n==0),
              (!n && !(initial%2))?next:initialV);
    }
    cells[x][y]=previous;
}
int main(){
    uint64_t all=0;
    for(int d=0;d<4;++d){
        score[d][0]=score[d][1]=self_score[d]=-100;
        visit(N+1,N+1,d,d,0,0,0,0,0,0,d);
        cout<<"heading "<<string("ENWS")[d]<<" max L+2q-2mu even "<<score[d][0]
            <<" odd "<<score[d][1]<<" max self-U "<<self_score[d]<<"\n";
    }
    for(int i=1;i<=N;++i){
        all+=counts[i];
        if(i>=3&&i%2&&!extreme[i])throw 4;
    }
    cout<<"nonempty histories through length "<<N<<" "<<all<<" at last length "<<counts[N]<<"\n";
}
