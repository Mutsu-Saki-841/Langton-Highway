/*
   Adapted from Langton-Highway, commit 4b1a26e, research/advance/compact-eight/frontier.c
   MIT, see MIT.txt.  New terminal: active cap <= 33. See RECORD.md.
   C11, no generated input.  Build with cc -O3 -std=c11 cap.c -o cap.
   Run ./cap [budget [part parts]]  (parts numbered from zero).
   Every part must succeed for the same budget and number of parts.
*/
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#ifndef SPLIT_AT
#define SPLIT_AT 82
#endif
#ifndef GUARD
#define GUARD 2048
#endif
_Static_assert(62 < SPLIT_AT && SPLIT_AT < 720 && GUARD >= 768, "invalid search parameters");
enum { H = 62, P = 25, SPLIT = SPLIT_AT, LIMIT = GUARD, PERIOD = 104,
       D = LIMIT / 2 + 64, Q = 2 * D + 1, O = D * (Q + 1), AREA = Q * Q };
static const char W[] =
    "1011000011011000011000011010000101111000010010000111101000010000"
    "1111010000101100111100110000110010110110";
static const int move[4] = { Q, 1, -Q, -1 };
typedef unsigned long long Count;
static int budget = 25, part = 0, parts = 1;
static unsigned char next_bits[256], prev_bits[128];
static unsigned char initial[AREA], expected[AREA], maybe_black[AREA];
static char word[LIMIT + 1];
static Count heads, locked, backward_nodes, viable, tasks, assigned, visits, closed;
static int deepest, min_cost = LIMIT, saw[2];

/* A code consists of a leading 1 and up to seven letters, oldest first.
   A bit mask uses 1 for a white option and 2 for a black option. */
static int push(int code, int bit) {
    return (code & 128) | (2 * code & 255) | bit;
}
static void language(void) {
    if (strlen(W) != PERIOD) abort();
    for (int i = 0; i < PERIOD; i++) {
        int code = 1;
        for (int j = 0; j < 8; j++) {
            int bit = W[(i + j) % PERIOD] - '0';
            next_bits[code] |= 1 << bit;
            code = 2 * code + bit;
        }
        prev_bits[code & 127] |= 1 << ((code >> 7) & 1);
    }
    for (int z = 0; z < AREA; z++)
        maybe_black[z] = (z % Q + z / Q < 2 * D && z != O - Q);
}

/* All pre-record visits stay in x+y < 0.  On the triangular patch below,
   enumerate a superset of the masks possible before such a visit. */
enum { N = 21, STATES = 1 << N };
static uint8_t possible[1 + 2 * N][STATES / 8];
static unsigned queue[STATES], size;
static int cell[AREA], offset[N], port[4 * N], ports;
static void remember(int view, unsigned a) {
    uint8_t *p = &possible[view][a / 8];
    unsigned bit = 1u << (a % 8);
    if (*p & bit) return;
    *p |= bit;
    if (!view) queue[size++] = a;
}
static void patch(void) {
    int n = 0;
    for (int z = 0; z < AREA; z++) cell[z] = -1;
    for (int x = -3; x <= 2; x++)
        for (int y = -3; y <= 2; y++) if (x + y < 0) {
            offset[n] = x + y * Q;
            cell[O + offset[n]] = n;
            ++n;
        }
    if (n != N) abort();
    for (int j = 0; j < N; j++) {
        int z = O + offset[j];
        for (int h = (z % Q + z / Q) % 2; h < 4; h += 2) {
            int u = z - move[h];
            if (cell[u] < 0 && u % Q + u / Q < 2 * D)
                port[ports++] = 4 * z + h;
        }
    }
    remember(0, 0);
    for (unsigned i = 0; i < size; i++) for (int j = 0; j < ports; j++) {
        int z = port[j] / 4, h = port[j] % 4, code = 1;
        unsigned a = queue[i];
        for (int steps = 0; ; steps++) {
            if (steps >= 1024) abort();
            int p = cell[z];
            if (p < 0) {
                if (z % Q + z / Q < 2 * D) remember(0, a);
                break;
            }
            remember(1 + 2 * p + h / 2, a);
            int b = (a >> p) & 1;
            if (!(next_bits[code] & (1 << b))) break;
            code = push(code, b);
            a ^= 1u << p;
            h = (h + 1 + 2 * b) % 4;
            z += move[h];
        }
    }
}
static int compatible(int z, int h) {
    int x = z % Q - D;
    for (int dx = x - 2; dx <= x + 3; dx++) {
        int shift = dx * (1 - Q), p = cell[z - shift];
        if (p < 0) continue;
        unsigned black = 0, free_bits = 0;
        for (int j = 0; j < N; j++) {
            int a = initial[O + shift + offset[j]];
            if (!a) free_bits |= 1u << j;
            if (a == 2) black |= 1u << j;
        }
        uint8_t *allowed = possible[1 + 2 * p + h / 2];
        unsigned sub = 0;
        for (;;) {
            unsigned u = black | sub;
            if ((allowed[u / 8] >> (u % 8)) & 1) break;
            sub = (sub - free_bits) & free_bits;
            if (!sub) return 0;
        }
    }
    return 1;
}

/* Try to prepend t further letters.  The colours in initial[] are the
   first reads in the whole interval currently constructed.  Restore the
   array before returning, even if one acceptable past has been found. */
static int past(int t, int z, int h, int code, int first, int use_patch) {
    ++backward_nodes;
    if (!first && use_patch && !compatible(z, h)) return 0;
    if (!t) return 1;
    z -= move[h];
    int level = z % Q + z / Q - 2 * D;
    if (level >= 0) return 0;
    int mask = prev_bits[code], old = initial[z];
    if (old) mask &= 3 - old;
    if (first) mask &= 2;
    else if (level == -1) mask &= 1;
    int ok = 0;
    for (int b = 0; b <= 1 && !ok; b++) if (mask & (1 << b)) {
        initial[z] = 1 << b;
        ok = past(t - 1, z, (h + 3 + 2 * b) % 4, (code >> 1) | (b << 6), 0, use_patch);
    }
    initial[z] = old;
    return ok;
}

/* This version is for eventual active cap <= 33, in addition to
   the first-black budget from the strict record. At any cut starting
   C = W[64:] W^7, its 22 first black reads leave at most 11 units,
   so every infinite eight-legal continuation eventually is standard. */
static char C[768];
static unsigned long long by_cost[64], by_head[512];
static int terminal(int t, int z, int h, int c) {
    (void)z; (void)h;
    if(t<768 || word[t-1]!=W[103] || memcmp(word+t-768,C,768))return 0;
    if (c < min_cost) min_cost = c;
    ++by_cost[c];
    ++closed;
    return 1;
}
#ifdef USE_BLOCKS
#include "front-blocks.inc"
#endif

static void extend(int t, int z, int h, int code, int c) {
    if (t == SPLIT) {
        if (tasks++ % parts != (unsigned)part) return;
        ++assigned;
    }
#ifdef USE_BLOCKS
    if (compressed(t,z,h,code,c)) return;
#endif
    if (t >= SPLIT || part == 0) ++visits;
    if (t > deepest) deepest = t;
    if (t >= 7 * PERIOD && terminal(t, z, h, c)) return;
    if (t == LIMIT) {
        word[t] = 0;
        fprintf(stderr, "Unresolved prefix, cost %d: %s\n", c, word);
        exit(2);
    }
    int old = expected[z], mask = next_bits[code];
    if (old) mask &= old;
    else if (c == budget || !maybe_black[z]) mask &= 1;
    if (mask & 1) {
        expected[z] = 2;
        word[t] = '0';
        int g = (h + 1) % 4;
        extend(t + 1, z + move[g], g, push(code, 0), c);
    }
    if (mask & 2) {
        expected[z] = 1;
        word[t] = '1';
        int g = (h + 3) % 4;
        extend(t + 1, z + move[g], g, push(code, 1), c + !old);
    }
    expected[z] = old;
}
static int standard_head(void) {
    for (int i = 0; i < PERIOD; i++) {
        int j = 0;
        while (j < H && word[j] == W[(i + j) % PERIOD]) j++;
        if (j == H) return 1;
    }
    return 0;
}
static void head(int t, int z, int h, int code, int c, int length) {
    if (t == length) {
        int lo = 0;
        for (int j = 0; j < 7; j++) lo = 2 * lo + word[j] - '0';
        if (length == 20) {
            if (past(17, O, 0, lo, 1, 0)) {
                word[t] = 0;
                ++saw[word[5] - '0'];
                printf("forced %s\n", word);
            }
            return;
        }
        ++heads;
        if (standard_head()) { ++locked; return; }
        if (!past(P, O, 0, lo, 1, 1)) return;
        if (++viable >= 512) abort();
        Count old_count=visits;
        if (c <= budget) extend(t, z, h, code, c);
        by_head[viable]=visits-old_count;
        if (viable%20==0 || viable<=5) {
            printf("head=%llu assigned=%llu nodes=%llu depth=%d closed=%llu\n",viable,assigned,visits,deepest,closed);
            fflush(stdout);
        }
        return;
    }
    int mask = next_bits[code], old = expected[z], prev = initial[z];
    if (old) mask &= old;
    else if (!maybe_black[z]) mask &= 1;
    if (length == H && t == 5) mask &= 1;
    for (int b = 0; b <= 1; b++) if (mask & (1 << b)) {
        if (!old) initial[z] = 1 << b;
        expected[z] = 2 - b;
        word[t] = '0' + b;
        int g = (h + 1 + 2 * b) % 4;
        head(t + 1, z + move[g], g, push(code, b), c + (b && !old), length);
    }
    expected[z] = old;
    initial[z] = prev;
}
int main(int argc, char **argv) {
    if (argc > 1) budget = atoi(argv[1]);
    if (argc > 2) part = atoi(argv[2]);
    if (argc > 3) parts = atoi(argv[3]);
    if (part < 0 || part >= parts || budget < 0 || budget > 29) return 1;
    for (int i=0;i<768;i++) C[i]=W[(i+64)%104];
    language();
    head(0, O, 0, 3, 0, 20); /* t = -1 is black */
    if (saw[0] != 1 || saw[1] != 1) abort();
    patch();
    printf("patch states=%u ports=%d\n", size, ports);
    fflush(stdout);
    backward_nodes = 0;
    head(0, O, 0, 3, 0, H);
    printf("by_cost");for(int i=0;i<=budget;i++)printf(" %llu",by_cost[i]);puts("");
    printf("by_head");for(unsigned i=1;i<=viable;i++)printf(" %llu",by_head[i]);puts("");
    printf("heads=%llu locked=%llu past=%llu viable=%llu tasks=%llu\n",
           heads, locked, backward_nodes, viable, tasks);
    printf("budget=%d part=%d/%d assigned=%llu visits=%llu closed=%llu "
           "mincost=%d depth=%d unresolved=0\n",
           budget, part, parts, assigned, visits, closed, min_cost, deepest);
    return 0;
}
