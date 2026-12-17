// Two contacts fixed. Print every finite third contact and each of the
// 22 far third contacts per row. Every two-contact motion is also checked
// for a permanent highway, independently of any general pair bound.
#include "../../triples/all/common.h"
using namespace ant;
static Pilot board2;
int main(){
    int i,j,a,b,c,d;
    group=0;
    while(std::scanf("%d%d%d%d%d%d",&i,&j,&a,&b,&c,&d)==6){
        Input s{};
        s.p=point(a,b);s.q=point(c,d);
        board2.run(s);
        auto& f=board2;
        need(f.z[i]==s.p&&f.second==j,"head");
        for(int t=0;t<i;t++)need(f.z[t]!=s.p,"first contact");
        std::printf("H %d %d %d %d %d %d %d %d %d %d %d\n",group,i,j,a,b,c,d,f.n,f.B,f.ax,int(f.near.size()));
        for(int t:f.near)std::printf("N %d %d %d\n",t,X(f.z[t]),Y(f.z[t]));
        for(int t:f.far)std::printf("R %d %d %d\n",t,X(f.z[t]),Y(f.z[t]));
        ++group;
    }
    need(std::feof(stdin)&&group==44,"heads file");
}
