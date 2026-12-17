// Direct first-return enumeration for TURN-COVER.md.
// Scale is fixed by translation and proper rotation only. Either color is
// allowed at a new cell, while a previously read cell must alternate.
#include <array>
#include <cstdint>
#include <iostream>
#include <string>
using namespace std;
constexpr int M=28;
int board[2*M+3][2*M+3];
constexpr int dx[]={1,0,-1,0},dy[]={0,1,0,-1};
uint64_t counts[M+1][2], explored;
string witness[M+1];
void extend(int x,int y,int h,int steps,int first,int mask,string& word){
    if(steps>0 && x==M+1 && y==M+1){
        int last=1-first;
        if(board[x][y]!=last+1)throw 1;
        mask |= 1<<(h+4*last);
        if(steps%4 || (steps==4 ? __builtin_popcount(mask)!=5 : mask!=255))throw 2;
        ++counts[steps][first];
        if(witness[steps].empty())witness[steps]=word+char('0'+last);
        return;
    }
    if(steps==M)return;
    ++explored;
    int old=board[x][y];
    for(int c=0;c<2;++c){
        if(old && old!=1+c)continue;
        board[x][y]=2-c;
        int d=(h+(c?1:3))%4;
        word+=char('0'+c);
        extend(x+dx[d],y+dy[d],d,steps+1,steps?first:c,mask|(1<<(h+4*c)),word);
        word.pop_back();
        board[x][y]=old;
    }
}
int main(){
    string w;
    extend(M+1,M+1,0,0,0,0,w);
    cout<<"fixed initial heading E, includes final read at the origin\n";
    cout<<"delay white-first black-first sample\n";
    for(int j=4;j<=M;j+=4)
      cout<<j<<" "<<counts[j][0]<<" "<<counts[j][1]<<" "<<witness[j]<<"\n";
    cout<<"nonterminal prefixes "<<explored<<"\n";
}
