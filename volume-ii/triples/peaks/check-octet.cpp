// Check bit order, carry, seam, sign parity, tail form and unaligned loads.
// c++ -O3 -std=c++17 -mavx2 check-octet.cpp -o check-octet
#define OCTET
#include "../all/common.h"
#include "shortword.h"
#include <random>
int main(){
    using namespace shortword;
    using namespace ant;
    static Pilot input;
    std::mt19937 gen(20261215);
    unsigned char buf[1050];
    int a[1050];
    for(int m=1;m<=32768;++m){
        int size=(m*67)%1024+1;
        int off=(m%5);
        for(int i=0;i<size+1;i++)buf[i+off]=(gen()&1)+((m&1)?48:0);
        if(size>=15)for(int j=0;j<15;j++)buf[off+j]=((m-1)>>j)&1;
        Vec raw=count(size,[&](int j){return buf[off+j]&1;});
        Vec bulk=many(size,buf+off);
        need(raw==bulk,"packed bytes");
        start=1+(m&1);n=size;
        input.z[start-1]=O;original=&input;
        int h=(start&1)+2*(gen()&1);
        a[off]=O+ant::move[h];
        for(int j=0;j<n;j++){
            h=(h+1+2*(buf[off+j]&1))&3;
            a[off+j+1]=a[off+j]+ant::move[h];
        }
        way=a+off;last=way[n];
        need(raw==many(n,nullptr),"trail signs");
    }
    puts("32768 pairs of traces OK");
}
