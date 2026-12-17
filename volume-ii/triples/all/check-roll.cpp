// Compare every intermediate position, board, direction and key match.
// g++ -O3 -std=c++17 check-roll.cpp -o check-roll
#define INCLUDED_AS_LANE_LIB
#define DIRECT_LANES
#define ROLL32
#define LANES 4
#include "points.cpp"
#include <random>
int main(){
    prepare();
    std::mt19937 gen(20261215);
    Slot team[N];
    static signed char alt[COUNT];
    unsigned keys[N];
    for(int t=0;t<16384;t++){
        int count=1+t%N,start[N],enter[N];
        for(int i=0;i<N;i++){
            auto &s=team[i];
            s.at=i<count?1:-1;s.t=t%7;s.v=enter[i]=-int(gen()&1);
            s.z=start[i]=O+int(gen()%1024)-512+WID*(int(gen()%1024)-512);
            s.c=ink[i];s.trail=history[i];
            if(s.at<0)continue;
            int p=s.z,h=s.v&2;
            for(int u=0;u<32;u++){
                const int b=(t<8)?int((probe[t][0].key>>(31-u))&1):int(gen()&1);
                s.c[p]=static_cast<signed char>(-b);
                h=(h+1+2*b)&3;p+=ant::move[h];
            }
        }
        for(int i=0;i<count;i++){
            int p=start[i],h=enter[i]&2;
            // Use disjoint local buffers in time. Recover the input
            // from the same deterministic steps before the block.
            for(int y=-16;y<=16;y++)
                std::memcpy(alt+p+y*WID-16,ink[i]+p+y*WID-16,33);
            auto initial=team[i];
            Slot workset[N];
            for(int j=0;j<N;j++){
                workset[j]=team[j];
                if(j!=i)workset[j].at=-1;
            }
            block(workset,keys);
            for(int j=0;j<N;j++)if(j!=i)
                for(int u=0;u<32;u++){
                    int q=history[j][t%7+u];need(COUNT<=q && q<COUNT+pad,"retired lane");
                }
            unsigned word=0;
            for(int u=0;u<32;u++){
                need(initial.trail[t%7+u]==p,"packed position");
                int b=alt[p]&1;alt[p]^=-1;
                h=(h+1+2*b)&3;p+=ant::move[h];word=word*2+b;
            }
            bool hit=false;
            for(int j=0;j<8;j++)hit|=probe[j][0].key==word;
            need(keys[i]==(hit?word:0u),"packed suffix");
            need(workset[i].z==p&&workset[i].t==t%7+32&&workset[i].v==-int(h>>1),"packed state");
            for(int y=-16;y<=16;y++){
                int q=start[i]+y*WID-16;
                need(!std::memcmp(alt+q,ink[i]+q,33),"packed board");
                std::memset(ink[i]+q,0,33);
            }
        }
    }
    // A rank check over F_2 for all 2^32 input words. After translating
    // away the all-white word, the matrix must have the 32 basis images.
    auto rolls=[](unsigned k){
        U v=0;
        for(int s=0;s<32;s++)
            v=(v>>1)^(0ull-U(((k>>(31-s))^unsigned(s))&1));
        return unsigned(v>>32);
    };
    for(int i=0;i<32;i++)
        need((rolls(1u<<i)^rolls(0))==(0xffffffffu>>(unsigned)i),"basis");
    for(int j=0;j<8;j++){
        unsigned key=probe[j][0].key,st=rolls(key);
        need(key && code[st>>24].state==st && code[st>>24].key==key,"table");
    }
    puts("40960 blocks, 32 binary basis vectors, 8 tags OK");
}
