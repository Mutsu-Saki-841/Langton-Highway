/* Independent, forward pass for the nine-legal budgets. It also tests the
 * stronger set of all 104 phase triggers by default. Compile as C11. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <inttypes.h>
#define DEPTH 900
#define WIDTH (2*DEPTH+11)
#define TRIE 13000
static const char W[] = "1011000011011000011000011010000101111000010010000111"
                        "1010000100001111010000101100111100110000110010110110";
static int seen[WIDTH*WIDTH], dirs[4]={WIDTH,1,-WIDTH,-1};
static unsigned char word[DEPTH+1], maxword[DEPTH+1], yes[512];
static int cut[DEPTH+1][28], cost[104], extent[104];
static int child[TRIE][2], fail[TRIE], queue[TRIE], stop[TRIE];
static int budget, maxlen, all;
static uint64_t n;

static void insist(int test) {
    if(!test) { fputs("UNRESOLVED\n", stderr); exit(2); }
}

static void precompute(void) {
    insist(strlen(W)==104);
    for(int i=0;i<104;i++) {
        int code=0, q=(DEPTH+5)*(WIDTH+1), h=0, path[208];
        for(int t=0;t<208;t++) {
            int b=W[(i+t)%104]-'0';
            code=((code<<1)+b)&511;
            if(t==8)yes[code]=1;
            if(seen[q]==0 && b) {cost[i]++; extent[i]=t+1;}
            seen[q]=1; path[t]=q;
            h=(h+(b ? 3 : 1))%4; q+=dirs[h];
        }
        for(int t=0;t<208;t++) seen[path[t]]=0;
        insist(extent[i]<=116);
    }
    insist(cost[64]==22 && extent[64]==91);
}

static void automaton(void) {
    memset(child,0,sizeof child);
    memset(fail,0,sizeof fail);
    memset(stop,0,sizeof stop);
    int k=1;
    for(int i=0;i<104;i++) {
        if(i!=64 && (!all || cost[i]+2<=budget)) continue;
        int a=0;
        for(int t=0;t<extent[i];++t) {
            int b=W[(i+t)%104]-'0';
            if(!child[a][b]) {insist(k<TRIE);child[a][b]=k++;}
            a=child[a][b];
        }
        stop[a]=1;
    }
    int f=0,e=0;
    for(int b=0;b<2;b++)if(child[0][b])queue[e++]=child[0][b];
    while(f<e) {
        int u=queue[f++];
        for(int b=0;b<2;b++) {
            int v=child[u][b];
            if(v) {
                queue[e++]=v;
                fail[v]=child[fail[u]][b];
                stop[v]|=stop[fail[v]];
            } else child[u][b]=child[fail[u]][b];
        }
    }
}
static void walk(int j,int q,int h,int mask,int node) {
    insist(j<DEPTH && ++n<=UINT64_C(120000000));
    if(j>maxlen){maxlen=j;memcpy(maxword,word,j);}
    int old=seen[q]-1;
    for(int b=0;b<2;b++){
        if(old>=0 && b==word[old])continue;
        int s=((mask<<1)+b)&511;
        if(j>=8 && !yes[s])continue;
        int next=child[node][b];
        if(stop[next])continue;
        if(b && cut[j][budget]>old)continue;
        cut[j+1][0]=j+1;
        for(int a=1;a<=budget;a++) {
            int r=cut[j][a-1];
            cut[j+1][a]=b && r>old ? r : cut[j][a];
        }
        word[j]=(unsigned char)b;
        seen[q]=j+1;
        int g=(h+(b ? 3 : 1))%4;
        walk(j+1,q+dirs[g],g,s,next);
        seen[q]=old+1;
    }
}
int main(int argc,char **argv) {
    all=argc==1 || atoi(argv[1])==104;
    int start=argc>2 ? atoi(argv[2]) : 0;
    int end=argc>2 ? start : 26;
    insist(start>=0 && end<=27);
    precompute();
    for(budget=start;budget<=end;budget++) {
        n=0; maxlen=0;
        cut[0][0]=0;
        for(int j=1;j<=budget;j++) cut[0][j]=-1;
        automaton();
        walk(0,(DEPTH+5)*(WIDTH+1),0,0,0);
        printf("%d %d %" PRIu64 " %d ",budget,maxlen,n,all?104:1);
        for(int t=0;t<maxlen;t++)putchar('0'+maxword[t]);
        puts("");
    }
    return 0;
}
