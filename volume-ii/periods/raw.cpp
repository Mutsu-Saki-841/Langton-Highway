// SPDX-License-Identifier: MIT
// Raw record gaps. No word dictionary and no assumption on activity.
#include <iostream>
#include <algorithm>
#include <cstdlib>
using namespace std;
constexpr int R=125,S=251,O=R*(S+1),D[4]={S,1,-S,-1};
static unsigned char board[S*S];
static int goal,limit,bound[5]={0,10,38,68,120};
static unsigned long long visits=0,arrivals[5];

// reached counts all marked arrivals after the initial one.
static void search(int z,int s,int h,int n,int reached){
 ++visits;
 if(s==2*(reached+1)){
    if(h!=0)abort();
    ++reached;++arrivals[reached];
    if(reached==goal){cerr<<"short crossing!"<<"\n";exit(1);}
 }
 // Time still required to touch the next strict even level, followed
 // by the already proved lower bound on the remaining marked gaps.
 if(n+2*(reached+1)-s+bound[goal-reached-1]>limit)return;
 int old=board[z],mask=old?old:3;
 for(int b=0;b<2;b++)if(mask>>b&1){
     board[z]=2-b;
     int g=(h+1+2*b)&3;
     search(z+D[g],s+(g<2?1:-1),g,n+1,reached);
 }
 board[z]=old;
}
int main(){
 for(int z=0;z<S*S;z++)board[z]=(z/S+z%S>=2*R||z==O-S)?1:0;
 for(goal=1;goal<=4;goal++){
    fill(arrivals,arrivals+5,0);visits=0;limit=bound[goal]-2;
    search(O,0,0,0,0);
    cout<<"gaps="<<goal<<" visits="<<visits<<" bound="<<bound[goal]<<" arrivals=";
    for(int j=1;j<=goal;j++)cout<<" "<<arrivals[j];
    cout<<"\n"<<flush;
 }
}
