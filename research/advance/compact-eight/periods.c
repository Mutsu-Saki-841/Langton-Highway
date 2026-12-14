/* Test nonstandard translating 8-legal periods p <= 234.
   Inputs from front_check.py.  See PERIODS.md. */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

enum {
    T = 234, H = 62, B = 45, N = 316, BACK = 78334,
    D = 172, Q = 2*D+1, O = D*(Q+1), AREA = Q*Q,
    CAP = 2000000, INF = 255
};
static const int step[4] = {Q,1,-Q,-1};
static const char W[] =
    "1011000011011000011000011010000101111000010010000111"
    "1010000100001111010000101100111100110000110010110110";
static uint8_t legal[128], possible_black[AREA];
static char head[N][H+1], past[BACK][B+1];
static int first[N+1];
static uint8_t join[BACK][128];
static unsigned long long nodes, suffixes, states, candidates, tested, physical;
static int drift, rise;

/* State at entry to a length-B suffix. Distance ignores all colours. */
static uint8_t distance[AREA][4][128];
static int queue[CAP], size;
static uint8_t touched[AREA];
static int entry[BACK], next[BACK], at[AREA], path[T];

/* First and current colours on visited cells, with 1 white and 2 black. */
static uint8_t initial[AREA], current[AREA];

static void require(int good) {
    if (!good) {
        fputs("Period test failed.\n", stderr);
        exit(EXIT_FAILURE);
    }
}
static int level(int z) {
    return z%Q + z/Q - 2*D;
}
static void read_input(const char *heads, const char *pairs) {
    require(strlen(W)==104);
    for (int j=0; j<104; ++j) {
        int code=0;
        for (int t=0; t<7; ++t) code=2*code+W[(j+t)%104]-'0';
        legal[code] |= 1<<(W[(j+7)%104]-'0');
    }
    for (int z=0; z<AREA; ++z)
        possible_black[z] = level(z)<0 && z!=O-Q;
    char extra;
    FILE *f=fopen(heads,"r");
    require(f!=NULL);
    for (int i=0; i<N; ++i) {
        require(fscanf(f,"%62s",head[i])==1 && strlen(head[i])==H);
        require(strspn(head[i],"01")==H && strncmp(head[i],"00001000011110100001",20)==0);
        require(!i || strcmp(head[i-1],head[i])<0);
    }
    require(fscanf(f," %c",&extra)==EOF && !ferror(f));
    fclose(f);

    f=fopen(pairs,"r");
    require(f!=NULL);
    int last=-1;
    for (int i=0; i<BACK; ++i) {
        int k;
        require(fscanf(f,"%d %45s",&k,past[i])==2);
        require(k>=0 && k>=last && k<N && strlen(past[i])==B && strspn(past[i],"01")==B);
        require(k!=last || strcmp(past[i-1],past[i])<0);
        while (last<k) first[++last]=i;
        for (int a=0; a<128; ++a) {
            int code=a, ok=1;
            for (int j=0; j<7; ++j) {
                int b=past[i][j]-'0';
                if (!(legal[code] & (1<<b))) { ok=0; break; }
                code=(2*code+b)&127;
            }
            join[i][a]=ok;
        }
    }
    while (last<N) first[++last]=BACK;
    require(fscanf(f," %c",&extra)==EOF && !ferror(f));
    fclose(f);
}
static void add(int z,int h,int a,int t) {
    if (distance[z][h][a]!=INF) return;
    require(size<CAP && t<INF);
    distance[z][h][a]=(uint8_t)t;
    queue[size++]=((4*z+h)*128+a);
}
static int prepare(int k) {
    for (int i=0; i<size; ++i) {
        int key=queue[i];
        distance[key>>9][(key>>7)&3][key&127]=INF;
    }
    size=0;
    memset(touched,0,sizeof(touched));
    memset(at,0,sizeof(at));
    for (int i=first[k]; i<first[k+1]; ++i) {
        if (rise==4 && strcmp(past[i]+B-10,"0000111101")!=0) continue;
        int z=O+drift, h=0, steps[B], ok=1;
        for (int j=B-1; j>=0; --j) {
            z-=step[h];
            steps[j]=z;
            if ((rise==2 || j<B-10) && level(z)>=2) ok=0;
            h=(h+3+2*(past[i][j]-'0'))&3;
        }
        if (!ok) continue;
        ++suffixes;
        for (int j=0; j<B; ++j) touched[steps[j]]=1;
        entry[i]=h;
        next[i]=at[z];
        at[z]=i+1;
        for (int a=0; a<128; ++a) if (join[i][a]) add(z,h,a,0);
    }
    /* Reverse one letter. The current 7-bit state determines the bit. */
    for (int i=0; i<size; ++i) {
        int key=queue[i], z=key>>9, h=(key>>7)&3, a=key&127;
        int n=distance[z][h][a], p=z-step[h];
        if (n>=T-B-H || level(p)>=2) continue;
        int b=a&1, g=(h+3+2*b)&3;
        for (int bit=0; bit<=1; ++bit) {
            int r=(a>>1)+64*bit;
            if (legal[r] & (1<<b)) add(p,g,r,n+1);
        }
    }
    states+=size;
    return size!=0;
}
static int mismatch(int z) {
    int wanted=initial[z-drift], colour=current[z];
    if (!wanted || touched[z]) return 0;
    if (!colour && !possible_black[z]) colour=1;
    return colour && colour!=wanted;
}
/* Complete a proposed period. If q was read, the first read of q
   in this period must recur at q+k*drift in period k. Test this at
   the nearest positive k for which the colour at the end of period
   zero is known. No intermediate copy may have touched that site. */
static void finish(int t,int z,int h,int code,int i) {
    ++tested;
    int length=0, before[B];
    for (int j=0; j<B; ++j) {
        int b=past[i][j]-'0';
        if (!(legal[code] & (1<<b))) break;
        if (current[z] && current[z]!=1+b) break;
        if (!current[z] && b && !possible_black[z]) break;
        before[j]=current[z];
        if (!current[z]) initial[z]=1+b;
        path[t+j]=z;
        current[z]=2-b;
        h=(h+1+2*b)&3;
        z+=step[h];
        code=(2*code+b)&127;
        ++length;
    }
    if (length==B) {
        ++physical;
        require(z==O+drift && h==0);
        int ok=1;
        for (int j=0; j<t+B; ++j) {
            int p=path[j], q=p+drift;
            while (!current[q] && possible_black[q]) q+=drift;
            int colour=current[q] ? current[q] : 1;
            if (initial[p]!=colour) { ok=0; break; }
        }
        require(!ok);
    }
    for (int j=length-1; j>=0; --j) {
        int p=path[t+j];
        current[p]=(uint8_t)before[j];
        if (!current[p]) initial[p]=0;
    }
}
static void search(int t,int z,int h,int a,int count) {
    ++nodes;
    int left=T-B-t, n=distance[z][h][a];
    if (n>left) return;
    if (!n && !count) {
        ++candidates;
        for (int r=at[z]; r; r=next[r-1])
            if (entry[r-1]==h && join[r-1][a]) finish(t,z,h,a,r-1);
    }
    if (!left || level(z)>=2) return;
    int old=current[z], mask=legal[a];
    if (old) mask&=old;
    else if (!possible_black[z]) mask&=1;
    if (!mask) return;
    path[t]=z;
    int fixed=count-mismatch(z)-(!old ? mismatch(z+drift) : 0);
    for (int b=0; b<=1; ++b) if (mask & (1<<b)) {
        int g=(h+1+2*b)&3;
        if (!old) initial[z]=1+b;
        current[z]=2-b;
        int unresolved=fixed+mismatch(z)+(!old ? mismatch(z+drift) : 0);
        if (unresolved<left) search(t+1,z+step[g],g,(2*a+b)&127,unresolved);
    }
    current[z]=old;
    if (!old) initial[z]=0;
}
static void test(int dx,int dy) {
    drift=dx+Q*dy;
    rise=dx+dy;
    nodes=suffixes=states=candidates=tested=physical=0;
    for (int k=0; k<N; ++k) {
        if (!prepare(k)) continue;
        memset(current,0,sizeof(current));
        memset(initial,0,sizeof(initial));
        int z=O,h=0,a=0,count=0;
        for (int j=0; j<H; ++j) {
            int b=head[k][j]-'0';
            require(level(z)<2);
            path[j]=z;
            if (!current[z]) initial[z]=1+b;
            current[z]=2-b;
            h=(h+1+2*b)&3;
            z+=step[h];
            a=(2*a+b)&127;
        }
        for (int j=O-50*Q; j<O+50*Q; ++j) count+=mismatch(j);
        search(H,z,h,a,count);
    }
    printf("drift=(%d,%d) pairs=%llu states=%llu nodes=%llu "
           "candidates=%llu tested=%llu physical=%llu periods=0\n",
           dx,dy,suffixes,states,nodes,candidates,tested,physical);
    fflush(stdout);
}
int main(int argc,char **argv) {
    if (argc!=3) { fputs("usage: periods heads.txt past.txt\n",stderr); return 1; }
    read_input(argv[1],argv[2]);
    memset(distance,INF,sizeof(distance));
    for (int r=2; r<=4; r+=2)
        for (int dx=0; dx<r; ++dx) test(dx,r-dx);
    return 0;
}
