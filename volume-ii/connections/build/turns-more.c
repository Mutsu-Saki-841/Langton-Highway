/*
MIT License

Copyright (c) 2026 Langton-Highway contributors

Permission is hereby granted, free of charge, to any person obtaining a copy of this software and
associated documentation files (the "Software"), to deal in the Software without restriction, including
without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the
following conditions:

The above copyright notice and this permission notice shall be included in all copies or substantial
portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT
LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO
EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER
IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE
USE OR OTHER DEALINGS IN THE SOFTWARE.

*/
/* C11. Remote eight-legal perturbations of a two-sided standard ray.
   All pruning conditions are checked independently of compiler assertions. */
#include <stdint.h>
#include <inttypes.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#ifndef TURN_COST
#define TURN_COST 19
#endif
#if TURN_COST < 14 || TURN_COST > 22
#error TURN_COST must be between 14 and 22
#endif

enum {
    L = 104, HISTORY = 40 + 40*L, SEVEN = 7*L,
    LIMIT = 3500, COST = TURN_COST, D = 2000, Q = 2*D+1, ORIGIN = Q*D+D
};
static const char W[] =
    "1011000011011000011000011010000101111000010010000111"
    "1010000100001111010000101100111100110000110010110110";
static const int step[4] = {Q,1,-Q,-1};
/* Colour encoding 0 unknown, 1 white, 2 black. */
static uint8_t board[Q*Q];
static int choices[6][128], good[128], last7;
static int sites[HISTORY+L+LIMIT];
static char bits[LIMIT];
static uint64_t nodes, leaves[COST+1][4], shifts[COST+1][6];
static int excess, minimum[11];
static uint8_t used[Q*Q];
static FILE *witness;
static int phase, deepest, death, low;

static void require(int ok, const char *message){
    if (!ok) {
        fprintf(stderr,"Verification failed at phase %d. %s\n",phase,message);
        exit(EXIT_FAILURE);
    }
}

/* At a phase-zero boundary after seven copies of W, all activity before
   the seven copies is below the clearance threshold, except possibly the
   incoming highway in the case of a reversal. */
static int close_branch(int t, int z, int h, int cost){
    for (int i=1; i<=SEVEN; ++i)
        if (bits[t-i] != W[(SEVEN-i)%L]) return 0;
    int sx = (h==1 || h==2) ? 1 : -1;
    int sy = (h==0 || h==1) ? 1 : -1;
    int threshold = sx*(z%Q)+sy*(z/Q)-20;
    int start = (h==2) ? HISTORY+phase : 0;
    for (int i=start; i<HISTORY+phase+t-SEVEN; ++i)
        if (sx*(sites[i]%Q)+sy*(sites[i]/Q) >= threshold) return 0;
    require(cost>=11, "early closing");
    if (h==2) {
        int intercept = z%Q + z/Q - 2*D;
        if (z%Q - z/Q < 22) return 0;
        require(cost>=15, "reversal below 15");
        int shift=intercept+4;
        if (-22<=shift && shift<=-12 && shift%2==0)
        ++shifts[cost][(-shift-12)/2];
        const int left=shift-7, right=3;
        int imported=0, count[11]={0};
        for (int i=0; i<HISTORY+phase; ++i) used[sites[i]]=1;
        for (int j=0; j<t; ++j) {
            int p=sites[HISTORY+phase+j];
            int d=p%Q+p/Q-2*D;
            if (left-d>excess) excess=left-d;
            if (d-right>excess) excess=d-right;
            if (!used[p] && bits[j]=='1') {
                ++imported;
                for (int margin=0; margin<=10; ++margin)
                    if (left+margin<=d && d<=right-margin) ++count[margin];
            }
            used[p]=1;
        }
        require(imported==cost,"replayed import count");
        for (int i=0; i<HISTORY+phase+t; ++i) used[sites[i]]=0;
        for (int j=0; j<=10; ++j)
            if (minimum[j]>count[j]) minimum[j]=count[j];
    }
    ++leaves[cost][h];
    require(fprintf(witness, "%d %d %d %d %.*s\n",phase,h,cost,t,t,bits)>0,"cannot write witness list");
    return 1;
}

/* The initial fixed prefix has cost 22. Here cost counts only additional
   first black sites, starting with the forced deviation itself. */
#ifdef USE_BLOCKS
#include "turn-blocks.inc"
#endif

static void visit(int t, int z, int h, int code, int cost){
#ifdef USE_BLOCKS
    if (compressed(t,z,h,code,cost)) return;
#endif
    ++nodes;
    if (t>deepest) deepest=t;
    if (t>=SEVEN && code==last7 && close_branch(t,z,h,cost)) return;
    require(t<LIMIT, "unresolved branch");
    int f=z/Q - z%Q;
    if (f<low) low=f;
    /* Every discarded earlier period of W has f below -130. */
    require(f>=-130,"unrecorded incoming history might be relevant");
    int old=board[z];
    int mask=choices[old+3*(cost==COST)][code];
    if (!mask) {
        if (t>death) death=t;
        return;
    }
    sites[HISTORY+phase+t]=z;
    if (mask&1) {
        int g=(h+1)&3;
        board[z]=2;
        bits[t]='0';
        visit(t+1,z+step[g],g,(2*code)&127,cost);
    }
    if (mask&2) {
        int g=(h+3)&3;
        board[z]=1;
        bits[t]='1';
        visit(t+1,z+step[g],g,(2*code+1)&127,cost+(old==0));
    }
    board[z]=(uint8_t)old;
}

int main(int argc, char **argv){
    require(argc==3, "usage: turns SHARD OUT.txt");
    int shard = atoi(argv[1]);
    require(0 <= shard && shard <= 2, "bad shard");
    witness = fopen(argv[2],"wb");
    require(witness!=NULL, "cannot create witness list");

    for (int j=0; j<=10; ++j) minimum[j]=COST+1;
    require(sizeof(W)-1==L, "period length");
    int ref[L], dir[L], z=ORIGIN, h=0;
    for (int i=0; i<L; ++i) {
        ref[i]=z;
        dir[i]=h;
        int f=z/Q-z%Q;
        require(-1<=f && f<=13, "incoming period range");
        int code=0;
        for (int j=0; j<7; ++j) code=2*code+(W[(i+j)%L]-'0');
        good[code] |= 1 << (W[(i+7)%L]-'0');
        if (i==L-7) last7=code;
        h=(h+1+2*(W[i]-'0'))&3;
        z+=step[h];
    }
    require(z==ORIGIN+2*Q-2 && h==0, "period displacement");
    for (int code=0; code<128; ++code) {
        for (int b=0; b<6; ++b) {
            int m=good[code];
            if (b%3) m &= 1 << (b%3-1);
            else if (b>=3) m &= 1;
            choices[b][code]=m;
        }
    }
    int initial=0, code=0, branches=0;
    for (int i=-HISTORY; i<L; ++i) {
        int j=(i+HISTORY+64)%L;
        int period=(i-j)/L;
        z=ref[j]+period*(2*Q-2);
        h=dir[j];
        sites[HISTORY+i]=z;
        require(abs(z%Q-D)<100 && abs(z/Q-D)<100, "coordinate guard");
        int b=W[j]-'0';
        if (i>=0 && !board[z] && (good[code]&2)) {
            require(!b && initial==22,"unexpected first change");
            ++branches;
            phase=i;
            uint64_t before=nodes;
            bits[0]='1';
            board[z]=1;
            int g=(h+3)&3;
            int target = i==60 ? 1 : i==62 ? 2 : 0;
            if (shard==target) visit(1,z+step[g],g,(2*code+1)&127,1);
            board[z]=0;
            printf("phase %2d  nodes %" PRIu64 "\n",i,nodes-before);
            fflush(stdout);
        }
        require(!board[z] || board[z]==1+b,"incoming physical replay");
        if (!board[z] && b) ++initial;
        board[z]=(uint8_t)(2-b);
        code=(2*code+b)&127;
        if (i==-1) require(initial==22,"incoming cost");
    }
    require(low>=-130,"history clearance");
    require(fclose(witness)==0,"cannot close witness list");
    require(branches==7,"number of first-change phases");
    printf("nodes %" PRIu64 "  max length %d  max dead %d  lower bound f %d\n",
           nodes,deepest,death,low);
    puts("cost  heading 0  heading 1  heading 2  heading 3");
    for (int k=11; k<=COST; ++k) {
        printf("%4d",k);
        for (int j=0; j<4; ++j) printf("  %9" PRIu64,leaves[k][j]);
        puts("");
    }
    puts("cost   -12  -14  -16  -18  -20  -22");
    for (int k=15; k<=COST; ++k) {
        printf("%4d",k);
        for (int j=0; j<6; ++j) printf(" %4" PRIu64,shifts[k][j]);
        puts("");
    }
    printf("max overhang %d\nminimum imports in each margin",excess);
    for (int j=0; j<=10; ++j) printf(" %d",minimum[j]);
    putchar('\n');
    return 0;
}
