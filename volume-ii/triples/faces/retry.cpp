// Give each of the two free parameters a larger starting value.
// The two excluded finite-width boundary strips have dimension at most one.
#define TRIPLE_GEOMETRY_ONLY
#include "../main.cpp"
int main(int argc,char**argv){
    if(argc<2||argc>4)return 2;
    int p0=std::atoi(argv[1]),p1=argc>=3?std::atoi(argv[2]):p0;
    int dump=argc==4?std::atoi(argv[3]):0;
    need(p0>=0&&p1>=0,"shifts");
    for(int j=40;j<104;j++)filterW=2*filterW+W[j]-'0';
    char line[512];
    while(std::fgets(line,sizeof(line),stdin)){
        int x,y,X,Y,w,b,c,code,e,axis;
        Template s{};s.mass=3;
        need(std::sscanf(line,"C %d%d%d%d%d%d%d%d%d%d%d%d%d%d%d%d%d%d",
            &group,&id,&c,&code,&e,&axis,&x,&y,&X,&Y,&w,&b,
            &s.a[0].axis,&s.a[0].mask,&s.a[0].L,&s.a[1].axis,&s.a[1].mask,&s.a[1].L)==18,"row");
        s.z[0]={x+y,x-y};s.z[1]={X+Y,X-Y};s.z[2]={w+b,w-b};
        for(int i=0;i<2;i++)for(int j=0;j<3;j++)if(s.a[i].mask>>j&1)
            s.z[j]=s.z[j].shift(s.a[i].axis,i?p1:p0);
        for(int i=0;i<2;i++)s.a[i]=between(s,s.a[i].axis,s.a[i].mask);
        Trace tr{};
        simulate(s,tr);
        int err=check(s,tr,2);
        std::printf("%d %d %d %d %d %d %d %d %d %d %d\n",group,id,p0,p1,err,tr.E,tr.axis,
                    s.a[0].L,s.a[1].L,tr.events[0],tr.events[1]);
        if(dump){
            std::printf("%.*s\n",tr.end,word);
        }
    }
}
