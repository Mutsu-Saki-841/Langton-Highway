/* C11. Read the 316 heads written by front_check.py.
   No active-support restriction is used. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

enum { N=316, H=62, MAX_GAP=196, D=300, Q=2*D+1, O=D*(Q+1),
       NODES=2+N*(H+10) };
static const char W[] =
    "1011000011011000011000011010000101111000010010000111"
    "1010000100001111010000101100111100110000110010110110";
static const char prefix[]="0000111101";
static const int step[4]={Q,1,-Q,-1};
static unsigned char expected[Q*Q], maybe_black[Q*Q], legal[128];
static int trie[NODES][2], complete[NODES], count;
static int gain[MAX_GAP+1][4][128], bound;
static char heads[N][H+1];
static unsigned long long visits, hits, checks;

static void require(int ok){
    if (!ok) { fputs("speed check failed\n",stderr); exit(EXIT_FAILURE); }
}
static int follow(int code,int bit){ return (2*code+bit)%128; }
static int options(int z,int code){
    if (expected[z]) return legal[code]&expected[z];
    return maybe_black[z]?legal[code]:(legal[code]&1);
}
static void insert(const char *s){
    int u=0;
    for (int j=0;s[j];j++) {
        int b=s[j]-'0';
        require(b==0 || b==1);
        if (!trie[u][b]) {
            require(count+1<NODES);
            trie[u][b]=++count;
        }
        u=trie[u][b];
    }
    complete[u]=1;
}
static int can_start(int code,const char *s){
    /* Only factors crossing the proposed join matter here. */
    for (int i=0;i<8;i++) {
        int bit=s[i]-'0';
        if (!(legal[code]&(1<<bit))) return 0;
        code=follow(code,bit);
    }
    return 1;
}
static void prepare(int with_middle){
    memset(trie,0,sizeof(trie));
    memset(complete,0,sizeof(complete));
    count=0; visits=hits=checks=0;
    for (int i=0;i<N;i++) {
        char goal[H+11]="";
        if (with_middle) strcpy(goal,prefix);
        strcat(goal,heads[i]);
        insert(goal);
    }
    /* Maximum possible net rise with at most r moves, ignoring the board.
       The end heading must be north, with the common next prefix legal. */
    for (int r=0;r<=bound;r++) for (int h=0;h<4;h++) for (int code=0;code<128;code++){
        int best=h==0 && can_start(code,with_middle?prefix:heads[0]) ? 0 : -1000;
        if (r) for (int bit=0;bit<2;bit++) if (legal[code]&(1<<bit)) {
            int g=(h+1+2*bit)%4;
            int v=gain[r-1][g][follow(code,bit)]+(g<2?1:-1);
            if (v>best) best=v;
        }
        gain[r][h][code]=best;
    }
}
static void join(int u,int z,int h,int code){
    ++checks;
    require(!complete[u]); /* A completed match would invalidate the bound. */
    int old=expected[z], mask=options(z,code);
    for (int bit=0;bit<2;bit++) if (trie[u][bit] && (mask&(1<<bit))) {
        expected[z]=2-bit;
        int g=(h+1+2*bit)%4;
        join(trie[u][bit],z+step[g],g,follow(code,bit));
    }
    expected[z]=old;
}
static void search(int t,int z,int h,int code){
    ++visits;
    int level=z/Q+z%Q-2*D;
    if (level==2) {
        require(h==0);
        ++hits;
        join(0,z,h,code);
        return;
    }
    if (t>=bound || level+gain[bound-t][h][code]<2) return;
    int old=expected[z], mask=options(z,code);
    if (mask&1) {
        int g=(h+1)%4;
        expected[z]=2;
        search(t+1,z+step[g],g,follow(code,0));
    }
    if (mask&2) {
        int g=(h+3)%4;
        expected[z]=1;
        search(t+1,z+step[g],g,follow(code,1));
    }
    expected[z]=old;
}
static void test(int with_middle,int gap){
    bound=gap;
    prepare(with_middle);
    for (int i=0;i<N;i++) {
        memset(expected,0,sizeof(expected));
        int z=O,h=0,code=0;
        for (int j=0;j<H;j++) {
            require(z/Q+z%Q<2*D+2);
            int bit=heads[i][j]-'0';
            if (j>=7) require(options(z,code)&(1<<bit));
            expected[z]=2-bit;
            h=(h+1+2*bit)%4;
            z+=step[h];
            code=follow(code,bit);
        }
        search(H,z,h,code);
    }
    printf("middle=%d gap<=%d nodes=%llu level2=%llu trie=%llu completions=0\n",
           with_middle,gap,visits,hits,checks);
    fflush(stdout);
}
int main(int argc,char **argv){
    if (argc!=2) { fputs("usage: speed heads.txt\n",stderr); return 1; }
    FILE *in=fopen(argv[1],"r");
    require(in!=NULL);
    for (int i=0;i<N;i++) {
        require(fscanf(in,"%62s",heads[i])==1);
        require(strlen(heads[i])==H && !strncmp(heads[i],"00001000011110100001",20));
        if (i) require(strcmp(heads[i-1],heads[i])<0);
    }
    char extra;
    require(fscanf(in," %c",&extra)==EOF && !ferror(in));
    fclose(in);
    require(strlen(W)==104);
    for (int i=0;i<104;i++) {
        int code=0;
        for (int j=0;j<7;j++) code=follow(code,W[(i+j)%104]-'0');
        legal[code]|=1<<(W[(i+7)%104]-'0');
    }
    for (int z=0;z<Q*Q;z++) maybe_black[z]=(z%Q+z/Q<2*D && z!=O-Q);
    test(0,116);
    test(1,MAX_GAP);
    return 0;
}
