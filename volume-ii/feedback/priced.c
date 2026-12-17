/* Isolated, finite first-contact checks after a 16-period incoming arm.
 * A failure or a reversal is never interpreted as an infinite nonroad.
 * The extension to a true two-sided connection is proved separately.
 */
#define main scattering_main
#include "scattering.c"
#undef main

static int low,high;
static int try_input(int bound) {
    int a[BUDGET+1];
    a[0]=0;
    for(int j=1;j<=bound;j++)a[j]=-1;
    int x=0,y=0,h=0;
    uint64_t mask=0,goal=0;
    low=high=0;
    for(int j=40;j<104;j++)goal=(goal<<1)|(unsigned)(W[j]-'0');
    for(int t=0;t<16384;t++){
        if(x-y>high)high=x-y;
        if(x-y<low)low=x-y;
        int q=slot(x,y),b=board[q]&1,prev=last[q]-1;
        if(b){
            if(a[bound]>prev)return -(t+1);
            for(int j=bound;j>=1;--j)if(a[j-1]>prev)a[j]=a[j-1];
        }
        a[0]=last[q]=t+1;
        mask=(mask<<1)|(unsigned)b;
        toggle(x,y);
        h=(h+(b?3:1))&3;x+=dx[h];y+=dy[h];
        if(mask==goal && terminal(x,y,h)){
            outx=x;outy=y;outh=h;
            return t+1;
        }
    }
    must(0,"unresolved event after 16384");
    return 0;
}
int main(void){
    setup();
    int nx[256],ny[256],n;
    must(scanf("%d",&n)==1 && n>0 && n<=240,"prefix input");
    for(int i=0;i<n;i++)must(scanf("%d%d",nx+i,ny+i)==2,"prefix site");
    int id,bound,k;
    while(scanf("%d%d%d",&id,&bound,&k)==3){
        must(bound>0 && bound<=BUDGET && k>=1 && k<=6,"input parameters");
        for(int i=0;i<n;i++){
            must(!board[slot(nx[i],ny[i])],"prefix duplicate");
            toggle(nx[i],ny[i]);
        }
        for(int i=0;i<k;i++){
            int x,y;
            must(scanf("%d%d",&x,&y)==2 && !board[slot(x,y)],"insertion");
            toggle(x,y);
        }
        /* At most 240+6+16384 sites are touched. */
        int t=try_input(bound);
        must(low>=-48,"uncovered part of the old arm");
        if(t>0)printf("%d %d %d %d %d %d %d\n",id,t,low,high,outx,outy,outh);
        else printf("%d %d %d %d\n",id,t,low,high);
        clear_board();
    }
    return 0;
}
