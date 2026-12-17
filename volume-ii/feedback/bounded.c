/* First perturbation in bounded depths. Report maximum forward support
 * and the number of black sites in the only possible reversed strip.
 * Compile this file by itself as C11. */
#define main single_main
#include "scattering.c"
#undef main

int main(void){
    int id,n;
    setup();
    while(scanf("%d%d",&id,&n)==2){
        must(n>0 && n<=BUDGET,"bounded pilot size");
        for(int j=0;j<n;j++){
            int a,b;
            must(scanf("%d%d",&a,&b)==2 && !board[slot(a,b)],"bounded seed");
            toggle(a,b);
        }
        int t=run();
        if(t<=0)fprintf(stderr,"Unverified pilot %d\n",id);
        must(t>0,"no terminal");
        int high=-1000000,risk=0;
        for(int j=0;j<used;j++) {
            int idx=touched[j];
            if(!(board[idx]&1))continue;
            int a=idx/SIZE-R-outx,b=idx%SIZE-R-outy;
            clockwise(&a,&b,(4-outh)&3);
            if(b-a>high)high=b-a;
            if(-77<=a+b && a+b<=-67)risk++;
        }
        printf("%d %d %d %d %d %d %d\n",id,t,outx,outy,outh,high,risk);
        clear_board();
    }
    return 0;
}
