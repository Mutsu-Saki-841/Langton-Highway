// SPDX-License-Identifier: MIT
// Two turns together on diagonal coordinates (s,d). A colour is its
// turning sign: +1 white, -1 black, and 0 means no information yet.
#include <iostream>
#include <cstdlib>
using namespace std;
constexpr int K=128;
static int colours[2*K+1][2*K+1];
static int minimum[5]={0,10,38,68,120};
static unsigned long long count_calls;
static int target;
static void pair_step(int s,int d,int vertical,int length,int marked){
    ++count_calls;
    if(s>2*marked){
        if(s!=2*marked+2||vertical!=1||++marked==target)abort();
    }
    if(length+2*marked+2-s+minimum[target-marked-1]>=minimum[target])return;
    int& a=colours[s+K][d+K];int old=a;
    for(int first:{-1,1})if(!old||old==first){
        int east=vertical*first;
        a=-first;
        int& b=colours[s+east+K][d+east+K];int prior=b;
        for(int second:{-1,1})if(!prior||prior==second){
            b=-second;
            int north=-east*second;
            pair_step(s+east+north,d+east-north,north,length+2,marked);
        }
        b=prior;
    }
    a=old;
}
int main(int argc,char**argv){
    if(argc==2)minimum[4]=atoi(argv[1]);
    if(minimum[4]<68||minimum[4]>120||minimum[4]%2)return 1;
    for(int i=K;i<=2*K;i++)for(auto& c:colours[i])c=1;
    colours[K-1][K+1]=1;
    for(target=1;target<=4;target++){
        count_calls=0;pair_step(0,0,1,0,0);
        cout<<target<<" "<<minimum[target]<<" "<<count_calls<<"\n"<<flush;
    }
}
