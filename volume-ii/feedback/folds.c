/* Low-cost two-sided P104 connections. Compile as C11.
 * The incoming ray is traced from -104*PAST to -1. A nonzero exit,
 * horizon failure or overlap with the unmodelled part invalidates the run.
 */
#define main scattering_main
#include "scattering.c"
#undef main
#include <inttypes.h>

enum { N=16384, PAST=160, MAXQ=5 };
typedef struct {int x,y,h;} Pose;
static Pose walk[N+1];
static unsigned char old[SIZE*SIZE];
static int saved[N],idx[N],jt[MAXQ+1],maxT,lo;
static int headroom,second=0,sidelo=0,sidehi=0;
static int periods=PAST,nfinal,finalcap,cut[MAXQ+2]={0,195,4096,8192,12288,N,N};
static uint64_t count[MAXQ+1],hit[4],steps,violations,failures,goal;
static void start(void){
    int x=-2*periods,y=2*periods,h=0;
    for(int j=0;j<104*periods;j++){
        int q=slot(x,y),b=W[(j+64)%104]-'0';
        if(!board[q]&&b)toggle(x,y);
        must((board[q]&1)==b,"bad incoming history");
        old[q]=1;
        toggle(x,y);
        h=(h+(b?3:1))&3;
        x+=dx[h];y+=dy[h];
    }
    must(!x&&!y&&!h,"incoming displacement");
    for(int j=40;j<104;j++)goal=(goal<<1)|(unsigned)(W[j]-'0');
}
#include "supply.h"
static void reverse_record(int t,int x,int y){
    must(abs(x+y)>10,"fold overlapping old lane");
    int dmin=0,dmax=0,fmin=0,fmax=0;
    for(int j=0;j<=t;j++){
        int d=walk[j].x+walk[j].y,f=walk[j].y-walk[j].x;
        if(d<dmin)dmin=d;
        if(d>dmax)dmax=d;
        if(f<fmin)fmin=f;
        if(f>fmax)fmax=f;
    }
    if(nfinal==4&&finalcap==26)prepare_contact(t,x,y);
    if(!MC)return;
    printf("fold %d %d",nfinal,finalcap);
    for(int j=1;j<=nfinal;j++)printf(" %d",jt[j]);
    printf(" %d %d %d %d %d %d %d\n",t,x+y,y-x,dmin,dmax,fmin,fmax);
}
static int forward(int x,int y,int h){
    switch(h){
        case 0:return y-x;
        case 1:return x+y;
        case 2:return x-y;
        default:return -x-y;
    }
}
static void nonfold(int t,int x,int y,int h){
    int reach=forward(x,y,h);
    int before=h==1?3:h==2?7:7;
    if(before-reach>headroom)headroom=before-reach;
    for(int i=0;i<t;i++){
        int d=forward(walk[i].x,walk[i].y,h)-reach;
        if(d>headroom)headroom=d;
    }
    if(h==2){
        int e=x+y+4;
        if(e>sidehi)sidehi=e;
        if(e<sidelo)sidelo=e;
    }
    if(nfinal==2&&h==1&&jt[2]>second)second=jt[2];
    if(MC&&nfinal<=2){
        printf("pass %d %d",nfinal,finalcap);
        for(int j=1;j<=nfinal;j++)printf(" %d",jt[j]);
        printf(" %d %d %d %d\n",t,x,y,h);
    }
}
static void dfs(int level,int t,int x,int y,int h,uint64_t mask,const int *initial){
    int r[BUDGET+1],u=used,begin=t;
    int bound=finalcap-(nfinal-level);
    must(level>=0&&level<=nfinal&&bound>=2,"depth");
    memcpy(r,initial,(bound+1)*sizeof(int));
    if(level){
        int q=slot(x,y);
        must(!old[q]&&!board[q]&&!last[q],"not a fresh cell");
        toggle(x,y);jt[level]=t;
        ++count[level];
    }
    int limit=level==nfinal?N:cut[level+1];
    for(;t<limit;){
        ++steps;
        walk[t]=(Pose){x,y,h};
        if(x-y<lo)lo=x-y;
        must(x-y>12-4*periods,"past truncation");
        int q=slot(x,y),b=board[q]&1,v=last[q]-1;
        if(level==0)must(b==(int)(W[(64+t)%104]-'0'),"old board");
        if(b){
            if(r[bound]>v){
                if(level==nfinal){
                    if(t+1>maxT)maxT=t+1;
                    ++violations;
                }
                break;
            }
            for(int j=bound;j>0;j--)if(r[j-1]>v)r[j]=r[j-1];
        }
        else if(level!=nfinal&&v<0&&!old[q]&&(level||t>=91)){
            int next[BUDGET+1];memcpy(next,r,(bound+1)*sizeof(int));next[bound+1]=-1;
            dfs(level+1,t,x,y,h,mask,next);
        }
        saved[t]=last[q];idx[t]=q;
        r[0]=last[q]=++t;
        mask=(mask<<1)|(unsigned)b;
        toggle(x,y);
        h=(h+(b?3:1))&3;x+=dx[h];y+=dy[h];
        if(level==nfinal&&mask==goal&&terminal(x,y,h)){
            if(t>maxT)maxT=t;
            ++hit[h];
            walk[t]=(Pose){x,y,h};
            must(h==0 || x-y>24-4*periods,"truncated tail");
            if(h==0)reverse_record(t,x,y);
            else if(nfinal<=3)nonfold(t,x,y,h);
            break;
        }
    }
    if(t==limit&&level==nfinal)++failures;
    while(t>begin){
        --t;int q=idx[t];board[q]^=1;last[q]=saved[t];
    }
    while(used>u){int q=touched[--used];board[q]=0;last[q]=0;}
}
int main(int argc,char**argv){
    must(argc>=3,"number of sites and maximum cost required");
    nfinal=atoi(argv[1]);finalcap=atoi(argv[2]);
    if(argc>3)periods=atoi(argv[3]);
    must(nfinal>=1&&nfinal<=MAXQ&&finalcap>=22+nfinal&&finalcap<=32,"arguments");
    must(periods>=16&&periods<=512,"past periods");
    setup();start();init_contact();
    MC=argc>4;
    int r[BUDGET+1];r[0]=0;
    for(int j=1;j<=BUDGET;j++)r[j]=-1;
    dfs(0,0,0,0,0,0,r);
    for(int i=1;i<=nfinal;i++)printf("level %d %"PRIu64"\n",i,count[i]);
    printf("sites %d cap %d turns %"PRIu64" %"PRIu64" %"PRIu64" %"PRIu64" violations %"PRIu64" last %d lowest %d steps %"PRIu64" unresolved %"PRIu64"\n",
             nfinal,finalcap,hit[0],hit[1],hit[2],hit[3],violations,maxT,lo,steps,failures);
    if(nfinal==4&&finalcap==26)printf("contacts %"PRIu64" many %"PRIu64" costly %"PRIu64" radius %d time %d\n",ncontact,too_many,too_costly,obs_radius,obs_time);
    if(nfinal<=3)printf("headroom %d last_turn_second %d straight_shift %d %d\n",headroom,second,sidelo,sidehi);
    must(count[1]==22 && !failures && count[nfinal]==violations+hit[0]+hit[1]+hit[2]+hit[3],"incomplete");
    return 0;
}
