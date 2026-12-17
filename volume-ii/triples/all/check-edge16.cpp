// Test both source grids separately (-DGRID=2099 and -DGRID=4097).
#include "common.h"
#include "edge16.h"
#include <random>
#include <utility>
int main(){
    using namespace ant;
    std::mt19937 rng(33580);
    U queries=0,edges=0,hits=0;
    for(int test=0;test<6000;test++){
        int n=(test<1024?test%33:17+int(rng()%721));
        std::vector<int> way(n+1);
        int x=int(rng()%(WID-2))-R+1,y=int(rng()%(WID-2))-R+1;
        std::vector<int> xs{x},ys{y};
        way[0]=O+x+y*WID;
        for(int i=0;i<n;i++){
            int k=(test%12<4?test%4:int(rng()%4));
            static const int dx[]={0,1,0,-1},dy[]={1,0,-1,0};
            x+=dx[k];y+=dy[k];
            if(std::max(std::abs(x),std::abs(y))>R){
                x-=2*dx[k];y-=2*dy[k];
            }
            xs.push_back(x);ys.push_back(y);
            way[i+1]=O+x+y*WID;
        }
        for(int a:{1,-1,2,-2}){
            auto h=[&](int i){return (a>0?1:-1)*(xs[i]+(std::abs(a)==1?ys[i]:-ys[i]));};
            int mid=h(n/2);
            for(int t=0;t<4;t++){
                int l=mid-16+int(rng()%33),r=l+(t==1?1:t==2?16:0);
                if(!t){l=-2*R;r=2*R;}
                int p=1;
                auto skip=[&](){
                    for(;p<=n;p++){
                        int b=std::max(h(p-1),h(p));
                        if(l<=b&&b<=r)return b;
                    }
                    return -2*R-1;
                };
                strip16::scan(way.data(),n,a,l,r,[&](int j,int b){
                    int wanted=skip();
                    need(p==j&&wanted==b&&l<=b&&b<=r,"edge mismatch");
                    p++;hits++;
                });
                need(skip()==-2*R-1&&p==n+1,"missing edge");
                edges+=n;queries++;
            }
        }
    }
    std::printf("grid %d rounding bounds %d %d queries %llu edges %llu matched %llu\n",
                WID,strip16::miss(1),strip16::miss(-1),queries,edges,hits);
    return 0;
}
