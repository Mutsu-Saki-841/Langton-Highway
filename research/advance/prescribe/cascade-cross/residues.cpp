// Exact joint projection for 45 <= r <= 1412.
// INPUT pairs are a wavecheck root table and its score table, followed by
// a cascadecheck root table and its score table. No guessed search data.
#include <algorithm>
#include <array>
#include <fstream>
#include <iostream>
#include <numeric>
#include <sstream>
#include <stdexcept>
#include <string>
#include <vector>
namespace {
using namespace std;
constexpr int START=45, LAST=1412, F=1780, D=7664, B=119166, INF=1000000000;
int first[LAST+1][F],second[LAST+1][D];
int rate(int r){return r<=64?7624+2*(r-45):r==65?7663:7664;}
void check(bool ok,const char* msg){if(!ok)throw runtime_error(msg);}
void load(const char* roots,const char* profiles,bool pair,const string& mode="",const char* shifts=nullptr) {
    ifstream in(roots),output(profiles);
    check(in&&output,"files");
    ifstream extra;
    if(shifts) {extra.open(shifts);check(bool(extra),"shift file");}
    string row,line;
    int id=0,cut=0;
    while(getline(in,row)) {
        check(bool(getline(output,line)),"score count");
        istringstream s(row),p(line);
        int j,E=0,m=0;
        for(int k=0;k<6;k++)s>>j;
        s>>E>>j>>j>>m;
        int z=-1,e=-1;
        p>>z>>e;
        check(z==id++ && E==e && E>0 && E<=10000000,"alignment");
        for(int k=2;k<7;k++)p>>j;
        int g=0;
        if(pair)p>>g>>j;
        if(mode.empty())g=0;
        if(shifts) {
            int index=-1,strict=-1,u=-1,l=-1,cap=-1,d=-1;
            extra>>index>>strict>>u>>l>>cap>>d;
            check(extra && index==id-1 && strict==g && g<=u && u<=l && l<=cap,
                  "shift output");
            if(mode=="--direct")check(l<=d && d<=cap,"missing replays");
            g=mode=="--flat"?u:mode=="--lane"?l:d;
        }
        cut+=g>0;
        int span=pair?1872:624;
        int standard=0;
        for(int i=0;i<m;i++) {
            int a=0,b=0,P=0;
            s>>a>>b>>P;
            check(P>0 && g<10000 && b-a-P*g>=P,"short crossing");
            if(P==span) {
                check(b-a+1-P*g>=LAST,"shorter moving match");
                standard++;
            }
        }
        check(standard==m-(pair?2:1),"label");
        int end=pair?66:45,n=0;
        for(int r=5;r<=end;r++) {
            p>>n;
            check(n>=0&&n<=E,"cost");
            if(pair && r>=START && r<end) {
                int value=n-g*rate(r);
                check(value>=0,"retraction");
                int& f=second[r][value%rate(r)];
                f=min(f,value);
            }
        }
        int count=-1;p>>count;
        check(count>=0 && count<=E,"length count");
        vector<int> fixed(count);
        for(int& l:fixed)p>>l;
        check(p && s && is_sorted(fixed.begin(),fixed.end()),"matched lengths");
        int b=pair?D:F;
        n-=g*b;
        check(n>=0,"entry");
        size_t pos=0;
        for(int r=end;r<=LAST;r++) {
            int& f=pair?second[r][n%b]:first[r][n%b];
            f=min(f,n);
            n+=standard+int(fixed.size()-pos);
            while(pos<fixed.size() && fixed[pos]<=r)pos++;
        }
    }
    check(in.eof()&&!getline(output,line)&&output.eof() && id>0,"length mismatch");
    if(shifts)check(!(extra>>line) && extra.eof(),"extra shift rows");
    cerr<<"rows "<<id<<", shortened "<<cut<<"\n";
}
void solve(){
    int missingA=0,joint=0,tall=0,holes=0;
    for(int r=START;r<=LAST;r++) {
        int b=rate(r),g=gcd(b,F),L=(b/g)*F;
        int absent=0,bad=0,worst=-1,miss=0;
        for(int a=0;a<F;a++) {
            int z=first[r][a];
            if(z==INF) {
                absent++;
                // The b/g compatible residues form the sequence a+Fj
                // modulo b. Each pair now has period L.
                for(int k=0;k<b/g;k++) {
                    int w=a+k*F,c=w%b,top=second[r][c];
                    if(top==INF) {
                        bad++;
                        cout<<"M "<<r<<" "<<a<<" "<<b<<" "<<c<<"\n";
                    } else if(w<top) {
                        int n=w+((top-1-w)/L)*L;
                        worst=max(worst,n);
                        for(;n>=B;n-=L) {cout<<"A "<<r<<" "<<n<<"\n";miss++;tall++;}
                    }
                }
            } else {
                bool first_miss=false;
                for(int n=z-F;n>=0;n-=F) {
                    if(n<second[r][n%b]) {
                        worst=max(worst,n);
                        if(n>=B) {cout<<"G "<<r<<" "<<n<<"\n";miss++;}
                        else break;
                        first_miss=true;
                    }
                    if(n<B && first_miss)break;
                }
            }
        }
        int only=0,maxSingle=-1;
        for(int i=0;i<b;i++) {
            if(second[r][i]==INF)only++;
            else maxSingle=max(maxSingle,second[r][i]-b);
        }
        cout<<"T "<<r<<" "<<absent<<" "<<only<<" "<<bad<<" "<<maxSingle+1
            <<" "<<worst+1<<" "<<miss<<"\n";
        missingA+=absent;joint+=bad;holes+=miss;
    }
    cerr<<"missing first classes "<<missingA<<", joint CRT classes "<<joint
        <<", finite gaps >=119166 "<<holes<<", from missing first classes "<<tall<<"\n";
}
}
int main(int argc,char**argv)try {
    string mode=argc>5?argv[5]:"";
    check(argc==5 || (argc==6 && mode=="--contract") ||
          (argc==7 && (mode=="--flat"||mode=="--lane"||mode=="--direct")),
          "usage: residues single single_scores double double_scores [--contract | --flat/--lane/--direct shifts]");
    for(int r=START;r<=LAST;r++){fill(first[r],first[r]+F,INF);fill(second[r],second[r]+D,INF);}
    load(argv[1],argv[2],false);
    load(argv[3],argv[4],true,mode,argc==7?argv[6]:nullptr);
    solve();
    return 0;
} catch(const exception& e){cerr<<e.what()<<"\n";return 1;}
