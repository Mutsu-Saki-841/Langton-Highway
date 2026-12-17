// Lower-dimensional strips. Uses the same geometry as triples/main.cpp.
// test plan.txt start stop stride ray_start [sample_stride]
#define TRIPLE_GEOMETRY_ONLY
#include "../main.cpp"

struct Job {int t,source;Point z;};
int initRay=128,sample=1;
long long total=0,exteriorCount=0,splitCount=0;
int countP=0,badP=0,cornerP=0,badA=0,badB=0;
int longest=0,maxGroup=0,maxIndex=0;
uint64_t signature=0;
static void push(int a){signature=signature*1000003u+uint32_t(a);}
void coordinates(const Template& s){
    for(int j=0;j<s.mass;j++)std::printf(" %d %d",s.z[j].x(),s.z[j].y());
    for(int j=0;j<2;j++)std::printf(" %d %d %d",s.a[j].axis,s.a[j].mask,s.a[j].L);
}
void run(Template s){
    const int d=(s.a[1].mask==0)?1:2;
    const int n0=d==1?initRay:256;
    ++countP;cornerP+=d==2;id=-1;
    for(int j=0;j<d;j++){
        auto a=s.a[j];
        for(int k=0;k<2;k++)if((a.mask>>k)&1)s.z[k]=s.z[k].shift(a.axis,n0);
    }
    for(int j=0;j<d;j++)s.a[j]=between(s,s.a[j].axis,s.a[j].mask);
    Trace z{};
    simulate(s,z);
    s.a[d]={z.axis,0,p[z.end].on(z.axis)+4*n0};
    int code=check(s,z,d+1);
    if(code){
        ++badP;
        std::printf("P %d %d",group,code);coordinates(s);std::printf("\n");
        std::fflush(stdout);
        return;
    }
    push(group);push(z.hit[0]);push(z.hit[1]);push(z.E);
    std::vector<Job> jobs;
    int outer=0;
    for(int i=z.hit[1]+1;i<z.end;i++)if(fresh[i]){
        int j=0;
        while(j<=d&&s.a[j].side(p[i]))++j;
        if(j==d)++outer;
        if(d==2){
            if(j<=d||s.a[d].side(p[i])>0)continue;
            jobs.push_back({i,-1,p[i]});
        }else if(j<=d)jobs.push_back({i,j,p[i]});
    }
    need(outer==22,"exterior count");
    push(int(jobs.size()));
    for(auto job:jobs){
        ++id;
        if(id%sample)continue;
        const int src=job.source;
        Template u=s;
        u.mass=3;u.z[2]=job.z;
        int at=0;
        for(int j=0;j<=d;j++){
            auto a=s.a[j];
            if(src==j){
                u.a[at++]=between(u,a.axis,a.mask+4);
                if(j<d)u.a[at++]=between(u,a.axis,a.mask);
            }else if(j<d){
                need(a.side(job.z),"third in another band");
                u.a[at++]=between(u,a.axis,a.mask+(a.side(job.z)==1?4:0));
            }
        }
        need(at==2,"dimension");
        Trace child{};
        simulate(u,child);
        need(child.hit[0]==z.hit[0]&&child.hit[1]==z.hit[1]&&child.hit[2]==job.t,"contact");
        int err=check(u,child,2);
        ++total;
        exteriorCount+=src==1;
        splitCount+=src==0;
        if(child.E>longest){longest=child.E;maxGroup=group;maxIndex=id;}
        push(id);push(job.t);push(job.z.d);push(job.z.f);push(child.E);push(err);
        if(err){
            badA+=d==2;badB+=d==1;
            std::printf("C %d %d %d %d %d %d",group,id,src,err,child.E,child.axis);
            coordinates(u);std::printf("\n");
            std::fflush(stdout);
        }
    }
}
int main(int argc,char**argv){
    if(argc<6||argc>7)return 2;
    FILE* f=std::fopen(argv[1],"rb");
    need(f!=nullptr,"file");
    int start=std::atoi(argv[2]),stop=std::atoi(argv[3]),stride=std::atoi(argv[4]);
    initRay=std::atoi(argv[5]);
    if(argc==7)sample=std::atoi(argv[6]);
    need(start>=0&&stop<=330397&&start<stop&&stride>0&&initRay>=64&&initRay<=512&&sample>0,"range");
    for(int j=40;j<104;j++)filterW=2*filterW+W[j]-'0';
    for(group=0;group<stop;group++){
        Template s{};
        int x,y,X,Y;
        need(std::fscanf(f,"%d%d%d%d%d%d%d%d",&x,&y,&X,&Y,&s.a[0].axis,&s.a[0].mask,&s.a[1].axis,&s.a[1].mask)==8,"input line");
        if(group<start||(group-start)%stride)continue;
        s.mass=2;s.z[0]={x+y,x-y};s.z[1]={X+Y,X-Y};
        run(s);
    }
    std::fclose(f);
    std::printf("done %d %d %d %d %d parents=%d corners=%d pilots_missed=%d children=%lld split=%lld exterior=%lld missed_a=%d missed_b=%d longest=%d at=%d,%d steps=%llu hash=%llu\n",
        start,stop,stride,initRay,sample,countP,cornerP,badP,total,splitCount,exteriorCount,badA,badB,longest,maxGroup,maxIndex,steps,(unsigned long long)signature);
}
