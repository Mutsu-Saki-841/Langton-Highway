// A reproducible source of lower bounds. This is not an exhaustion.
// The actual witnesses are checked separately from time zero.
#define SURFACE_AS_LIBRARY
#include "../all/surface.cpp"
int main(int argc,char**argv){
    prepare();int limit=argc==2?std::atoi(argv[1]):12000;
    int n=0;
    for(int radius:{1,2,3,4,5,7,10,14,20,30,45,70,96,152,200}){
        U x=3961804259ull;
        auto coord=[&](){x=x*6364136223846793005ull+1;return int((x>>17)%(2*radius+1))-radius;};
        int best=0,when=0;
        Data pick{};
        for(int i=0;i<limit;i++){
            Data k{};
            for(auto& p:k.z){int xx=coord(),yy=coord();p=point(xx,yy);}
            if(k.z[0]==k.z[1]||k.z[0]==k.z[2]||k.z[1]==k.z[2])continue;
            if(!simulate(k))continue;
            int u=e;
            while(u>104&&w[u-1]==w[u-1-104])u--;
            if(u-104>best){best=u-104;when=e;pick=k;}
        }
        if(best){
            std::printf("%d %d",best,when);
            for(int p:pick.z)std::printf(" %d %d",X(p),Y(p));
            std::puts("");std::fflush(stdout);n++;
        }
    }
    return n==15?0:3;
}
