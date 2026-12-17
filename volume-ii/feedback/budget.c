/* Exhaust all physical nine-legal words under all-suffix first-black cap.
   The word is constructed backwards from its terminal pose. The only
   forbidden word used here is the 91-bit phase-64 prefix.
   cc -O3 -std=c11 budget.c -o budget
   ./budget 23 100000000 91
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <inttypes.h>
#include <string.h>

#define LIMIT 1024
#define SIDE (2*LIMIT+5)
static unsigned char board[SIDE*SIDE]; /* 0 unseen, 1 white, 2 black */
static unsigned char letter[LIMIT+1], witness[LIMIT+1], ban[104];
static const int dir[4] = {SIDE,1,-SIDE,-1};
static const char word[] =
    "1011000011011000011000011010000101111000010010000111"
    "1010000100001111010000101100111100110000110010110110";
static unsigned allowed[9][256];
static int maxcost, best, failed, cutoff, banfirst;
static uint64_t cap, nodes, budget_hits, ban_hits, leaves;

static int forbidden(int n, unsigned mask) {
    if (n<cutoff || (mask & 255u) != (unsigned)banfirst) return 0;
    for (int j=8; j<cutoff; ++j)
        if (letter[n-1-j]!=ban[j]) return 0;
    return 1;
}

static void extend(int n, int pos, int heading, int cost, unsigned mask) {
    if (++nodes>cap || n>=LIMIT) { failed=1; return; }
    if (n>best) {
        best = n;
        for (int i=0; i<best; ++i) witness[i]=letter[n-1-i];
    }
    const int q=pos-dir[heading];
    const int old=board[q];
    unsigned options=allowed[n<8?n:8][mask];
    /* Upon prepending we must read the opposite of the previous first
       reading at q. letter b uses flag 1<<b. */
    if (old) options &= 3-old;
    int child=0;
    for (int b=0;b<2;++b) if (options & (1u<<b)) {
        int nextcost = cost+b-(old==2);
        if (nextcost>maxcost) { ++budget_hits; continue; }
        unsigned newmask=((mask<<1)|b)&255u;
        letter[n]=(unsigned char)b;
        if (forbidden(n+1,newmask)) { ++ban_hits; continue; }
        board[q]=(unsigned char)(1+b);
        extend(n+1,q,(heading+3+2*b)&3,nextcost,newmask);
        board[q]=(unsigned char)old;
        if(failed) return;
        child=1;
    }
    if (!child) ++leaves;
}
int main(int argc,char **argv) {
    maxcost=argc>1 ? atoi(argv[1]) : 23;
    cap=argc>2 ? strtoull(argv[2],NULL,10) : UINT64_C(100000000);
    cutoff=argc>3 ? atoi(argv[3]) : 91;
    if (strlen(word)!=104 || cutoff!=91 || maxcost<0) return 2;
    for (int i=0;i<104;++i) {
        int a=word[i]-'0';
        unsigned mask=0;
        for (int j=0; j<=8; ++j) {
            if (j==0) allowed[0][0]=3;
            else {
                /* Enforce only complete 9-windows. A word >=9 satisfying
                   them automatically has legal shorter factors. */
                allowed[j][mask] |= 1u<<a;
            }
            mask|=(unsigned)(word[(i+j+1)%104]-'0')<<j;
        }
    }
    for (int j=0;j<8;++j)
        for (int mask=0;mask<(1<<j);++mask) allowed[j][mask]=3;
    for(int j=0;j<cutoff;++j) {
        ban[j]=(unsigned char)(word[(64+j)%104]-'0');
        if (j<8) banfirst|=ban[j]<<j;
    }
    extend(0,(LIMIT+2)*(SIDE+1),0,0,0);
    printf("maxcost=%d cutoff=%d nodes=%"PRIu64" leaves=%"PRIu64
           " budget_hits=%"PRIu64" ban_hits=%"PRIu64" max_length=%d unresolved=%d\n",
           maxcost,cutoff,nodes,leaves,budget_hits,ban_hits,best,failed);
    printf("witness=");
    for (int i=0;i<best;++i) putchar('0'+witness[i]);
    puts("");
    return failed ? 1 : 0;
}

