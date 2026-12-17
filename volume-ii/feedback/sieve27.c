/* Forward first-contact sieve. Compile this file alone as C11.
 * argv[1] = maximum final number of short extras (1..4)
 */
#define main ordinary_main
#include "scattering.c"
#undef main
#include <inttypes.h>

typedef struct {int x,y,t;} point;
enum {S=12288};
static point base[32], zz[6], cand[5][S+1], path[LIMIT+1], oldpts[104];
static int N,nb,nj, target,finalcap,detail,sample;
static int endtime[6]={0,195,4096,8192,12288,LIMIT};
static int high,extent,minfront,along,maxnear;
static uint64_t count[5],safe,excess,steps,heads[4],arrival[5];
static int max2(int a,int b){return a>b?a:b;}
static int min2(int a,int b){return a<b?a:b;}
static int proj(point p,int h){
    switch(h){
        case 0:return p.y-p.x;
        case 1:return p.y+p.x;
        case 2:return p.x-p.y;
        default:return -p.x-p.y;
    }
}
static int prior(point p){
    for(int i=0;i<104;i++){
        int x=oldpts[i].x-p.x,y=oldpts[i].y-p.y;
        if(x+y==0 && x>0 && x%2==0)return 1;
    }
    return 0;
}
static void init(void){
    int x=0,y=0,h=0;
    for(int t=0;t<195;t++){
        int id=slot(x,y),b=W[(t+64)%104]-'0';
        point z={x,y,t};
        if(!board[id]){
            if(b){must(t<91,"first read");base[nb++]=z;toggle(x,y);}
            if(t>=91){cand[0][nj++]=z;}
        }
        if(t<104)oldpts[t]=z;
        must((board[id]&1)==b,"initial phase");
        toggle(x,y);
        h=(h+(b?3:1))&3;x+=dx[h];y+=dy[h];
        if(t==103)must(x==2 && y==-2 && !h,"period64");
    }
    clear_board();
    must(nb==22 && nj==22,"phase64");
    for(int j=0;j<nj;j++)must(!prior(cand[0][j]),"past");
}
static void addpoint(point p){
    must(!board[slot(p.x,p.y)],"duplicate seed");
    toggle(p.x,p.y);
}
/* At a fourth candidate, the prefix is identical to the 3-insertion
 * walk. Preserve it and undo just the touched cells of this branch. */
static int changed[LIMIT],oldlast[LIMIT];
static void last_branch(int t,int x,int y,int h,uint64_t m,uint64_t g,const int* recent) {
    int r[27];memcpy(r,recent,26*sizeof(int));r[26]=-1;
    int count0=used,n=0,success=-1;
    int id=slot(x,y);
    must(!board[id] && !last[id],"fourth insertion is not new");
    toggle(x,y);
    ++count[4];arrival[4]=max2((int)arrival[4],t);
    for(int j=t;j<LIMIT;j++){
        int q=slot(x,y),b=board[q]&1,u=last[q]-1;
        if(b){
            if(r[26]>u){success=0;break;}
            for(int k=26;k>0;k--)if(r[k-1]>u)r[k]=r[k-1];
        }
        r[0]=j+1;
        changed[n]=q;oldlast[n++]=last[q];
        last[q]=j+1;m=(m<<1)|(unsigned)b;
        toggle(x,y);
        h=(h+(b?3:1))&3;x+=dx[h];y+=dy[h];
        if(m==g && terminal(x,y,h)){success=1;break;}
    }
    must(success!=-1,"fourth insertion time limit");
    high=max2(high,t+n+1-success);
    if(success){safe++;heads[h]++;}else ++excess;
    if(sample && (count[4]%1009==1)){
        printf("sample %d %d 26",success?t+n:-(t+n+1),nb+4);
        for(int k=0;k<nb;k++)printf(" %d %d",base[k].x,base[k].y);
        for(int k=1;k<=3;k++)printf(" %d %d",zz[k].x,zz[k].y);
        printf(" %d %d\n",id/SIZE-R,id%SIZE-R);
    }
    steps+=n+1-success;
    while(n){
        --n;int idx=changed[n];board[idx]^=1;last[idx]=oldlast[n];
    }
    while(used>count0){int idx=touched[--used];board[idx]=0;last[idx]=0;}
}
static int probe(int level,int limit,int final){
    int available=finalcap-(target-level);
    int recent[28]={0};
    for(int j=1;j<=available;j++)recent[j]=-1;
    int x=0,y=0,h=0;
    N=0;
    uint64_t m=0,g=0;
    for(int j=40;j<104;j++)g=(g<<1)|(unsigned)(W[j]-'0');
    for(int t=0;t<limit;t++){
        int i=slot(x,y),b=board[i]&1,u=last[i]-1;
        if(final && level<=3)path[t]=(point){x,y,t};
        if(b) {
            if(recent[available]>u)return -(t+1);
            for(int j=available;j>0;j--)if(recent[j-1]>u)recent[j]=recent[j-1];
        }else if(!final && u<0 && t>zz[level].t){
            if(level==3 && target==4){
                last_branch(t,x,y,h,m,g,recent);
            }else{
                must(N<S,"candidate storage");
                cand[level][N++]=(point){x,y,t};
            }
        }
        recent[0]=t+1;last[i]=t+1;
        m=(m<<1)|(unsigned)b;
        toggle(x,y);
        h=(h+(b?3:1))&3;x+=dx[h];y+=dy[h];
        if(final && m==g && terminal(x,y,h)){
            outx=x;outy=y;outh=h;
            if(level<=3)path[t+1]=(point){x,y,t+1};
            return t+1;
        }
    }
    return 0;
}
static void dfs(int l){
    if(l<1 || l>target || l>4)exit(2);
    ++count[l];
    for(int i=0;i<nb;i++)addpoint(base[i]);
    for(int i=1;i<=l;i++)addpoint(zz[i]);
    int stop=endtime[l+1], final=(l==target);
    int t=probe(l,stop,final);
    clear_board();
    steps+=t?abs(t):stop;
    if(!final){
        int e=N;
        for(int j=0;j<e;j++){
            point n=cand[l][j];
            if(l==1){
                must(!prior(n),"second on prior ray");
                minfront=min2(minfront,proj(n,2)-proj(zz[1],2));
            }
            zz[l+1]=n;
            dfs(l+1);
        }
        return;
    }
    if(!t) {
        for(int i=1;i<=l;i++)fprintf(stderr," %d",zz[i].t);
        fputs(" no certificate\n",stderr);
        must(0,"case horizon");
    }
    high=max2(high,abs(t));
    arrival[l]=max2((int)arrival[l],zz[l].t);
    if(t<0){excess++;return;}
    safe++;heads[outh]++;
    if(detail && l<=3) {
        printf("good %d %d",l,finalcap);
        for(int j=1;j<=l;j++)printf(" %d",zz[j].t);
        printf(" %d %d %d %d\n",t,outx,outy,outh);
    }
    if(l>3)return;
    if(l==1)must(outh==2,"single not straight");
    if(l==2)must(outh==1 || outh==2,"two reverse");
    int sigma=max2(0,proj(path[t],outh)-proj(zz[1],outh));
    for(int k=0;k<=t;k++){
        int a=proj(path[k],outh)-proj(zz[1],outh);
        int b=proj(path[k],(outh+1)&3)-proj(zz[1],(outh+1)&3);
        int dev=max2(max2(-a,a-sigma),abs(b));
        extent=max2(extent,dev);
        along=max2(along,proj(path[k],outh)-proj(path[t],outh));
        maxnear=max2(maxnear,max2(abs(a),abs(b)));
    }
}
int main(int argc,char**argv){
    setup();init();
    int top=argc>1?atoi(argv[1]):3;
    sample=argc>2 && !strcmp(argv[2],"samples");
    detail=argc>2 && !sample;
    must(top>=1 && top<=4,"levels");
    for(target=1;target<=top;target++)for(finalcap=(target==3?25:26);finalcap<=26;finalcap++){
        memset(count,0,sizeof(count));memset(heads,0,sizeof(heads));
        safe=excess=steps=0;
        high=extent=along=maxnear=minfront=0;
        for(int j=0;j<nj;j++){zz[1]=cand[0][j];dfs(1);}
        printf("b=%d cap=%d count=%"PRIu64" passes=%"PRIu64" fails=%"PRIu64" steps=%"PRIu64" max=%d last=%"PRIu64" headings=%"PRIu64",%"PRIu64",%"PRIu64",%"PRIu64" minfront=%d extent=%d ahead=%d radius=%d\n",target,finalcap,count[target],safe,excess,steps,high,arrival[target],heads[0],heads[1],heads[2],heads[3],minfront,extent,along,maxnear);
        fflush(stdout);
    }
    return 0;
}
