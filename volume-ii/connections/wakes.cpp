// Short continuations after a first departure, with disjoint parallel wakes.
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstdlib>
#include <iostream>
#include <string>
#include <vector>
using std::array;
using std::cout;
using std::endl;
using U = uint64_t;
constexpr int L=104, MAXD=30, WIDTH=7, D=1000, DIM=2*D+1;
constexpr int START=D*(DIM+1), LIMIT=490;
constexpr int STEP[]={DIM,1,-DIM,-1};
constexpr char W[]="1011000011011000011000011010000101111000010010000111"
                   "1010000100001111010000101100111100110000110010110110";
constexpr char MASK[]="32201121123";
enum {UNKNOWN=0,WHITE=1,BLACK=2};
using Allowed=array<U,WIDTH>;
using Profile=array<int,2*(MAXD+1)>;
Allowed yes[2*(MAXD+1)][3]{};
Allowed all{};
std::vector<Profile> catalogue;
uint8_t seen[DIM*DIM]{};
bool legal[256]{};
U nodes;
int cap,depth,wide,low,high,phase;
bool cross;
Allowed future;
char bits[LIMIT+2]{};

void require(bool v,const char *msg){
    if(!v){
        bits[std::min(depth,LIMIT)]=0;
        std::cerr<<msg<<" cap="<<cap<<" phase="<<phase<<" nodes="<<nodes<<" bits="<<bits<<endl;
        std::exit(2);
    }
}
void generate(int lower,const Profile& p){
    catalogue.push_back(p);
    for(int c=lower;c<=MAXD+5;c+=2){
       for(int sign:{-1,1}) for(int parity=0;parity<=1;parity++){
           Profile q=p;
           for(int d=c-5;d<=std::min(MAXD,c+5);d++){
             for(int b=0;b<=1;b++){
                require(!q[2*d+b],"overlap");
                q[2*d+b]=1+(((MASK[5+sign*(d-c)]-'0')>>(b^parity))&1);
             }
           }
           generate(c+12,q);
       }
    }
}

// A new white reading includes both a white wake and an untouched white
// site. A new black reading splits the old-black and charged cases.
void visit(int n,int z,int h,int code,int expense,
           const Allowed& left,const Allowed& right){
    ++nodes;
    int x=z%DIM-D,y=z/DIM-D,d=x+y+2,f=y-x;
    depth=std::max(depth,n);
    wide=std::max(wide,std::abs(d));
    low=std::min(low,f);high=std::max(high,f);
    if(n>=LIMIT||(!cross&&std::abs(d)>MAXD)||(cross&&f>MAXD)||f< -120){
        bits[n]=0;
        cout<<"Guard at "<<n<<" z="<<x<<","<<y<<" expense="<<expense<<endl;
        require(false,"increase history, radius or time");
    }
    int old=seen[z];
    auto go=[&](int b,int c,const Allowed& a,const Allowed& r){
        int g=(h+1+2*b)&3;
        bits[n]='0'+b;
        seen[z]=2-b;
        visit(n+1,z+STEP[g],g,((code<<1)|b)&127,c,a,r);
        seen[z]=old;
    };
    if(old){
        if(legal[code*2+old-1])go(old-1,expense,left,right);
        return;
    }
    if(cross ? f<7 : std::abs(d)<7){
        if(legal[code*2])go(0,expense,left,right);
        if(expense<cap&&legal[code*2+1])go(1,expense+1,left,right);
        return;
    }
    int row=cross ? 2*f+(x&1) : 2*std::abs(d)+(y&1);
    auto branch=[&](int b,int inc,const Allowed& mask,bool invert){
        const Allowed& current=cross||d>0?right:left;
        Allowed next{};
        U valid=0;
        for(int i=0;i<WIDTH;i++){
            next[i]=current[i]&(invert?~mask[i]:mask[i]);
            valid|=next[i];
        }
        if(!valid)return;
        go(b,expense+inc,cross||d>0?left:next,cross||d>0?next:right);
    };
    if(legal[code*2])branch(0,0,yes[row][BLACK],true);
    if(legal[code*2+1]){
        branch(1,0,yes[row][BLACK],false);
        if(expense<cap)branch(1,1,yes[row][UNKNOWN],false);
    }
}

int main(int argc,char**argv){
    require((argc==2||argc==3||argc==4)&&sizeof(W)==L+1,"arguments");
    cross=argc>=3&&std::string(argv[2])=="cross";
    require(argc==2||cross||std::string(argv[2])=="parallel","mode");
    int filter=argc==4?atoi(argv[3]):-1;
    cap=atoi(argv[1]);
    require(cap>=1&&cap<=(filter<0?10:15),"cost range");
    generate(cross?13:12,Profile{});
    require(catalogue.size()<=64*WIDTH,"table size");
    cout<<(cross?"transverse":"parallel")<<" one-side profiles "<<catalogue.size()
        <<" entries before filtering "<<catalogue.size()*(cross?1:catalogue.size())<<endl;
    for(size_t i=0;i<catalogue.size();++i){
        U bit=U(1)<<(i%64);
        all[i/64]|=bit;
        for(int j=0;j<2*(MAXD+1);j++)yes[j][catalogue[i][j]][i/64]|=bit;
    }
    for(int j=0;j<L;j++){
        int code=0;
        for(int k=0;k<8;k++)code=code*2+W[(j+k)%L]-'0';
        legal[code]=true;
    }
    int z=START+80-80*DIM,h=0,code=0,changes=0,top=-1000;
    U total=0;
    for(int i=-40*L;i<L;i++){
        int p=(i+40*L)%L;
        int b=W[p]-'0';
        if(i>=0 && !seen[z] && legal[code*2+1] && (filter<0||filter==i)){
            require(!b,"unexpected change");
            phase=i;depth=wide=high=0;low=999;nodes=0;
            ++changes;
            seen[z]=WHITE;
            int g=(h+3)&3;
            bits[0]='1';
            future=all;
            if(cross){
                for(int k=7;k<=top;k++){
                    for(int j=0;j<WIDTH;j++)future[j]&=yes[k*2][UNKNOWN][j];
                }
            }
            visit(1,z+STEP[g],g,((code<<1)|1)&127,1,all,future);
            seen[z]=UNKNOWN;
            cout<<cap<<" "<<phase<<" "<<nodes<<" "<<depth<<" "<<low<<" "<<high<<" "<<wide<<endl;
            total+=nodes;
        }
        require(!seen[z]||seen[z]==b+1,"initial ray");
        top=std::max(top,z/DIM-z%DIM);
        seen[z]=2-b;
        h=(h+1+2*b)&3;
        z+=STEP[h];code=((code<<1)|b)&127;
        if(i==-1)require(z==START&&h==0,"base");
    }
    require(changes==(filter<0?7:1),"first-change count");
    cout<<"total "<<total<<endl;
}
