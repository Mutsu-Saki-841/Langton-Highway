// Histogram of the disjoint FIRST CONTACT charts, before any entry search.
// Inputs d0.bin/d1.bin/d2.bin as in ../all/plan.py. No third orbit is run.
#include "../all/common.h"
namespace ant {
Pilot pilot;
inline int radius(int z){return std::max(std::abs(X(z)),std::abs(Y(z)));}
U scalar[4][R+1],line[4][R+1][R+1];
std::vector<U> higher[4][4];
U totals[4][4];
bool good[1<<21];
void record(int m,int d,int b0,int b1,int b2,int u=0,int v=0,int w=0){
    // The three radii are b_i+2*(sum of variables in row i).
    // The missing third row in the two-cell case is redundant.
    ++totals[m][d];
    int b=std::max(b0,std::max(b1,b2));
    if(d==0){++scalar[m][b];return;}
    if(d==1){
        int t=std::max(u?b0:-1,std::max(v?b1:-1,w?b2:-1));
        need(t>=0,"empty ray");
        ++line[m][b][t];return;
    }
    // Pack the row mask and the unshifted radius; the order of rows
    // does not affect the count. Three 14-bit fields are sufficient.
    need((u|v|w)==(1<<d)-1,"empty parameter");
    int a[]{u*2048+b0,v*2048+b1,w*2048+b2};
    std::sort(a,a+3);
    U key=0;
    for(int j:a)key=(key<<14)|j;
    higher[m][d].push_back(key);
}
void parent(Input s){
    pilot.run(s);
    if(s.dim){
        // Recheck the margins for all cuts of the parent.
        for(int j=0;j<s.dim;j++)for(int z:{s.p,s.q}){
            int h=proj(z,s.g[j].a)-s.g[j].c;
            need(h<=-11||h>=14,"site side");
        }
        unsigned a=0;
        for(int i=0;i<pilot.n;i++){
            a=((a<<1)+(pilot.w[i]-'0'))&((1u<<21)-1);
            if(i>=20&&!good[a])for(int j=0;j<s.dim;j++){
                int r=proj(pilot.z[i-18],s.g[j].a)-s.g[j].c;
                need(r<=-11||r>=14,"mark side");
            }
        }
    }
    int p=radius(s.p),q=radius(s.q),a=0,b=0;
    for(int j=0;j<s.dim;j++){
        a|=(s.g[j].m&1)<<j;
        b|=((s.g[j].m>>1)&1)<<j;
    }
    record(2,s.dim,p,q,0,a,b);
    if(!s.dim){
        int bound=std::max(p,q);
        totals[3][0]+=pilot.near.size();
        for(int t:pilot.near)++scalar[3][std::max(bound,radius(pilot.z[t]))];
        for(int t:pilot.far){
            int z=pilot.z[t],r=radius(z);
            need(proj(z,pilot.ax)>=pilot.B&&pilot.B>0,"tail");
            record(3,1,p,q,r,0,0,1);
        }
        return;
    }
    auto visit=[&](int t,bool far){
        int z=pilot.z[t],dim=s.dim,x=a,y=b,h=0;
        for(int j=0;j<s.dim;j++){
            Gap g=s.g[j];
            int k=proj(z,g.a)-g.c;
            if(k<0)continue;
            if(k<4){
                need(!far&&dim==s.dim,"slab overlap");
                // Variable j extends beyond this copy. The new variable
                // extends the part from the original cut to this copy.
                x|=((a>>j)&1)<<dim;
                y|=((b>>j)&1)<<dim;
                h|=1<<dim++;
            }else h|=1<<j;
        }
        if(far){
            need(proj(z,pilot.ax)>=pilot.B&&pilot.B>0,"far sign");
            h|=1<<dim++;
        }
        record(3,dim,p,q,radius(z),x,y,h);
    };
    for(int t:pilot.near)visit(t,false);
    for(int t:pilot.far)visit(t,true);
}
void output(){
    for(int m:{2,3}){
        for(int b=0;b<=R;b++)if(scalar[m][b])
            std::printf("%d 0 %d %llu\n",m,b,scalar[m][b]);
        for(int b=0;b<=R;b++)for(int t=0;t<=b;t++)if(line[m][b][t])
            std::printf("%d 1 %d %d %llu\n",m,b,t,line[m][b][t]);
        for(int d=2;d<=m;d++){
            auto&keys=higher[m][d];
            std::sort(keys.begin(),keys.end());
            for(size_t j=0;j<keys.size();){
                size_t end=j+1;
                while(end<keys.size()&&keys[end]==keys[j])++end;
                std::printf("%d %d",m,d);
                for(int k:{28,14,0}){
                    int field=(keys[j]>>k)&16383;
                    std::printf(" %d %d",field>>11,field&2047);
                }
                std::printf(" %llu\n",(U)(end-j));
                j=end;
            }
        }
    }
    for(int m:{2,3})for(int d=0;d<=m;d++)std::printf("count %d %d %llu\n",m,d,totals[m][d]);
}
}
int main(int argc,char**argv){
    using namespace ant;
    if(argc!=6)return 2;
    int dim=std::atoi(argv[2]),first=std::atoi(argv[3]),last=std::atoi(argv[4]),stride=std::atoi(argv[5]);
    need(dim>=0&&dim<3&&first>=0&&first<last&&stride>0,"parameters");
    FILE*f=std::fopen(argv[1],"rb");
    need(f!=nullptr,"input");
    for(int i=0;i<104;i++){
        int u=0;
        for(int j=0;j<21;j++)u=2*u+W[(i+j)%104]-'0';
        good[u]=true;
    }
    U time=0;
    int n=0;
    for(group=first;group<last;group+=stride){
        need(!std::fseek(f,20*group,SEEK_SET),"input seek");
        parent(read(f,dim));
        time+=pilot.n;
        n++;
    }
    std::fclose(f);
    output();
    std::printf("end %d %d %d %d %d %llu\n",dim,first,last,stride,n,time);
    return 0;
}
