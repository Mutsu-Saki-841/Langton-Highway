/* Verify extendibility of two prescribed strips, plus a terminal ray.
 * The shared C code is used only for its board, W, and ray certificate.
 * Build this file on its own, as C11.
 */
#define main single_verifier_main
#include "scattering.c"
#undef main

#define PERIOD 104
#define BLOCK (10*PERIOD)
static int strips, axis[2], line[2], marks[2], sizeU, ux[32], uy[32];
static int px[LIMIT+1], py[LIMIT+1], first_x[2], first_y[2];
static char tape[LIMIT+1];
static int base_x[PERIOD],base_y[PERIOD];

static int coordinate(int r,int x,int y){
    int a=axis[r];
    int b=(a&1) ? y-x : x+y;
    return a<2?b:-b;
}
static int side(int r,int j){
    if(r>=strips)return -1;
    int diff=coordinate(r,px[j],py[j])-line[r];
    return diff<0?-1:(diff>3?1:0);
}
static int forever_clear(int x,int y,int h){
    for(int i=0;i<PERIOD;i++){
        int a=base_x[i],b=base_y[i];
        clockwise(&a,&b,h);
        for(int r=0;r<strips;r++){
            int s=coordinate(r,x+a,y+b)-line[r];
            int dx=-2,dy=2;
            clockwise(&dx,&dy,h);
            int d=coordinate(r,dx,dy);
            if((s>=0 && s<4)||(s<0 && d>0)||(s>=4 && d<0))return 0;
        }
    }
    return 1;
}
static int union_meets_ray(int x,int y,int h){
    for(int u=0;u<sizeU;u++){
        int a=ux[u]-x,b=uy[u]-y;
        clockwise(&a,&b,(4-h)&3);
        int d=a+b+20,f=b-a;
        if(d>=0 && d<41 && f>=front[d][(f%4+4)%4])return 1;
    }
    return 0;
}

static void pump(int n){
    marks[0]=marks[1]=0;
    int start=0;
    for(int i=0;i<n;i++){
        int r;
        if(!side(0,i))r=0;
        else if(!side(1,i))r=1;
        else continue;
        int begin=i-BLOCK+1;
        if(begin<start) begin=start;
        int found=-1;
        for(int j=begin;j<=i && j+BLOCK<=n;j++){
            int u=coordinate(r,px[j],py[j])-line[r];
            int v=coordinate(r,px[j+BLOCK],py[j+BLOCK])-line[r];
            if(!((u<=-12 && v>=16 && v-u==40)||
                 (v<=-12 && u>=16 && u-v==40)))continue;
            int pass=1;
            for(int k=0;k<10;k++)if(memcmp(tape+j+k*PERIOD,W,PERIOD)){pass=0;break;}
            if(!pass)continue;
            int o=side(1-r,j);
            if(!o)continue;
            for(int k=j;k<=j+BLOCK;++k)if(side(1-r,k)!=o){pass=0;break;}
            if(!pass)continue;
            found=j;break;
        }
        if(found<0) {
            fprintf(stderr,"uncovered read %d out of %d in slab %d near %d,%d\n",
                    i,n,r,px[i],py[i]);
            must(0,"nonextendible strip");
        }
        ++marks[r];
        start=found+BLOCK;
        i=start-1;
    }
    must(marks[0]>=1 && (strips==1 || marks[1]>=1),"all strips crossed");
    must(side(0,n) && side(1,n),"terminal inside strip");
}

static void play_case(int id){
    int x=0,y=0,h=0,stable=-1,overlap=0;
    int first[2]={-1,-1};
    uint64_t mask=0,goal=0;
    for(int j=40;j<104;++j)goal=(goal<<1)|(unsigned)(W[j]-'0');
    for(int t=0;t<LIMIT;t++){
        px[t]=x;py[t]=y;
        if(stable<0 && mask==goal && terminal(x,y,h))stable=t;
        if(stable>=0 && (t-stable)%PERIOD==0 && t-stable>=12*PERIOD){
            int a=-24,b=24;
            clockwise(&a,&b,h);
            if(forever_clear(x-a,y-b,h)){
            must(first[0]>=0 && first[1]>first[0],"insertion order");
            overlap|=union_meets_ray(x,y,h);
            pump(t);
            printf("%d %d %d %d %d %d %d %d %d %d %d\n",
                    id,stable,t,x,y,h,first[0],first[1],marks[0],marks[1],overlap);
            return;
            }
        }
        for(int j=0;j<2;j++)if(first[j]<0 && first_x[j]==x && first_y[j]==y)
            first[j]=t;
        if(!overlap && abs(x)<=16 && abs(y)<=16)
            for(int j=0;j<sizeU;j++)if(ux[j]==x && uy[j]==y)overlap=1;
        int b=board[slot(x,y)]&1;
        tape[t]=(char)('0'+b);
        if(stable>=0)must(tape[t]==W[(t-stable)%PERIOD],"postcertificate mismatch");
        mask=(mask<<1)|(unsigned)b;
        toggle(x,y);
        h=(h+(b?3:1))&3;x+=dx[h];y+=dy[h];
    }
    must(0,"time bound");
}

int main(void){
    setup();
    int x=0,y=0,h=0;
    for(int j=0;j<PERIOD;j++) {
        base_x[j]=x;base_y[j]=y;
        int d=x+y,f=y-x;
        must(abs(d)<=10 && abs(f)<=10,"standard radius");
        h=(h+(W[j]=='1'?3:1))&3;
        x+=dx[h];y+=dy[h];
    }
    must(scanf("%d",&sizeU)==1 && sizeU>=0 && sizeU<=32,"size of phase residuals");
    for(int i=0;i<sizeU;i++)must(scanf("%d%d",ux+i,uy+i)==2 &&
        abs(ux[i])<=16 && abs(uy[i])<=16,"phase residual");
    int id,n;
    while(scanf("%d%d",&id,&n)==2){
        must(n>0 && n<=BUDGET,"seed size");
        must(scanf("%d",&strips)==1 && strips>=1 && strips<=2,"strip count");
        for(int i=0;i<strips;i++){
            must(scanf("%d%d",&axis[i],&line[i])==2,"strip");
            must(axis[i]>=0 && axis[i]<4 && line[i]>0,"strip parameters");
        }
        for(int i=0;i<n;i++){
            int a,b;
            must(scanf("%d%d",&a,&b)==2 && !board[slot(a,b)],"seed cell");
            for(int j=0;j<strips;j++){
                int v=coordinate(j,a,b)-line[j];
                must(v<0 || v>=4,"initial cell in strip");
            }
            if(i<2){first_x[i]=a;first_y[i]=b;}
            toggle(a,b);
        }
        play_case(id);
        clear_board();
    }
    return 0;
}
