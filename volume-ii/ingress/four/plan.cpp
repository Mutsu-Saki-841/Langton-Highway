// Turn each pilot pair with fixed first two contacts into a table of
// three-contact representatives. Input from base.cpp, output text lines.
#include "common.h"
using namespace ant;
static Pilot triple;
static bool ok[1<<21];
int main(){
    for(int i=0;i<104;i++){
        int k=0;
        for(int j=0;j<21;j++)k=k*2+W[(i+j)%104]-'0';
        ok[k]=true;
    }
    int groups=0;
    while(true){
        char tag;
        if(std::scanf(" %c",&tag)!=1)break;
        int i,j,a,b,c,d,n,B,A,L;
        need(tag=='H'&&std::scanf("%d%d%d%d%d%d%d%d%d%d%d",&group,&i,&j,&a,&b,&c,&d,&n,&B,&A,&L)==11,"H");
        need(group==groups++,"order");
        fixed=point(a,b);
        Input s{};
        s.p=point(c,d);
        for(int m=0;m<L+22;m++){
            int t,x,y;
            need(std::scanf(" %c%d%d%d",&tag,&t,&x,&y)==4&&tag==(m<L?'N':'R'),"candidate");
            for(int k=0;;k++){
                need(k<=200,"clean cut not found");
                s.q=point(x,y)+k*inc(A);
                need(inside(s.q,2),"third moved off board");
                triple.run(s);
                need(triple.z[i]==fixed&&triple.z[j]==s.p&&triple.second==t+104*k,"pilot contacts");
                int cut=0;
                if(m>=L){
                    int u=std::max({0,proj(fixed,A),proj(s.p,A)})+11;
                    int r=proj(s.q,A)-14;
                    std::vector<int> marks;
                    if(u<=r){
                        unsigned key=0;
                        for(int h=0;h<triple.n;h++){
                            key=(2*key+triple.w[h]-'0') & ((1u<<21)-1);
                            if(h>=20&&!ok[key])marks.push_back(proj(triple.z[h-18],A));
                        }
                        for(int v=u;v<=r;v++){
                            bool can=true;
                            for(int f:marks){
                                if(f>v-11&&f<v+14){can=false;break;}
                            }
                            if(can){cut=v;break;}
                        }
                    }
                }
                std::printf("%d %d %d %d %d %d %d %d %d %d %d %d %d\n",group,m,k,
                    c,d,X(s.q),Y(s.q),cut?A:0,cut?2:0,cut,a,b,triple.n);
                if(cut||m<L)break;
            }
        }
    }
    need(std::feof(stdin)&&groups==44,"input exhausted");
}
