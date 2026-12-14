// Direct dense replay for the inverse problem, no strip search or record pruning.
// Reads id, x, y, onset, price, delay, then N6..19. id=65536*box+mask.
#include <iostream>
#include <array>
#include <algorithm>
#include <vector>
#include <cstdint>
#include <cstdlib>
#include <fstream>
#include <stdexcept>
#include <string>
using namespace std;
void need(bool v,const char* msg){if(!v)throw runtime_error(msg);}
const string W="10110000110110000110000110100001011110000100100001111010000100001111010000101100111100110000110010110110";
constexpr int n=2048;
uint8_t plane[n*n];
int first[1<<20];
int phase[1<<20];
int dx[]={0,1,0,-1},dy[]={1,0,-1,0};
int width[]={4,1,12,2,6,3,5};
int addr(int x,int y){
    need(x>=-n/2 && x<n/2 && y>=-n/2 && y<n/2,"box");
    return (x+n/2)+n*(y+n/2);
}
vector<int> touched;
long long stepcount=0;
void clearAll(){for(int j:touched)plane[j]=0;touched.clear();}
void init(){
    need(W.size()==104,"word");
    fill(phase,phase+(1<<20),-1);
    static bool pref[1<<21];
    for(int j=0;j<104;j++){
        int reg=0;
        for(int k=0;k<20;k++){
            reg=2*reg+(W[(j+k)%104]-'0');
        }
        need(phase[reg]<0,"phase");
        phase[reg]=j;
        for(int t=1;t<=20;t++)
            pref[(1<<t)|(reg>>(20-t))]=true;
    }
    // Construct the length of the longest successful prefix of an arbitrary 20-tuple.
    for(int reg=0;reg<1<<20;reg++)for(int l=20;l>0;l--)
        if(pref[(1<<l)|(reg>>(20-l))]){first[reg]=l;break;}
}
struct Record {
    int id,x,y,e,b,delay;
    array<int,14> obs;
    vector<int> run(int j){
        int w=width[id>>16],m=id&65535;
        for(int i=0;i<16;i++)if(m>>i&1){
            int a=addr(x-2*j+i%w,y-2*j+i/w);
            plane[a]=1;touched.push_back(a);
        }
        int d=0,r=0,last=-2,l=0,X=0,Y=0;
        int fail[21]={};vector<int> out;
        int E=e+delay*j;
        for(int i=0;i<E+19;i++){
            int at=addr(X,Y);
            int bit=plane[at];plane[at]^=1;touched.push_back(at);
            d=(d+1+2*bit)&3;
            X+=dx[d];Y+=dy[d];
            r=((r<<1)|bit)&((1<<20)-1);
            if(i<19)continue;
            ++fail[first[r]];
            int here=phase[r];
            if(l && (last+1)%104!=here){out.push_back(l+19);l=0;}
            if(here>=0)++l;
            last=here;
        }
        if(l)out.push_back(l+19);
        for(int i=1;i<=20;i++)fail[i]+=fail[i-1];
        need(fail[4]==b,"cost");
        for(int i=0;i<14;++i)need(fail[5+i]==obs[i],"short profile");
        clearAll();stepcount+=E+19;
        return out;
    }
    void check(ostream& os){
        auto v=run(0);vector<int> mobile,stay;
        if(delay){
            auto w=run(1);
            need(v.size()==w.size(),"aligned lengths");
            for(size_t i=0;i<v.size();i++){
                if(w[i]==v[i]+104)mobile.push_back(1+v[i]);
                else {need(w[i]==v[i],"one block");stay.push_back(v[i]);}
            }
            need(int(mobile.size())*104==delay,"step multiplicity");
            for(int j=2;j<=5;j++){
                auto q=run(j);
                need(q.size()==v.size(),"number of runs");
                for(size_t i=0;i<v.size();i++)need(q[i]==v[i]+j*(w[i]-v[i]),"rise");
            }
        }else stay=v;
        sort(stay.begin(),stay.end());sort(mobile.begin(),mobile.end());
        int base=e;
        for(int k:mobile)base-=k;
        os<<b<<','<<id<<','<<x<<','<<y<<','<<base<<','<<mobile.size();
        for(int k:mobile)os<<','<<k;
        for(auto p=stay.begin();p!=stay.end();){
            auto q=upper_bound(p,stay.end(),*p);
            os<<','<<*p<<','<<q-p;p=q;
        }
        os<<'\n';
    }
};
int main(int argc,char** argv){
    need(argc==3,"high input.txt output.csv");
    ifstream in(argv[1]);ofstream out(argv[2]);need(in&&out,"files");
    init();int fixed=0,ordinary=0;
    Record z;
    while(in>>z.id>>z.x>>z.y>>z.e>>z.b>>z.delay){
        for(int& v:z.obs)in>>v;
        need(bool(in),"truncated input");z.check(out);
        if(z.delay)++ordinary;else ++fixed;
    }
    out.close();need(bool(out)&&in.eof()&&fixed==7944&&ordinary==177,"incomplete");
    cout<<"PASS isolated "<<fixed<<" ordinary "<<ordinary<<" read sites "<<stepcount<<'\n';
}
