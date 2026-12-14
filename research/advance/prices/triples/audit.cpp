// Independent diagonal-coordinate audit of the three-crossing certificates.
// Build as C++17. Usage: audit [input.txt|-] [wave.txt]
// Accepted formats: the 15 integers in TRIPLES.md, optionally followed by
// a count and endpoint pairs of extra W crossings, a 21-column short-table
// record or a 29-column root.
// Output: zero-based row, E, phase, R, A, B, C, three first hits, N5..45,
//         number and nondecreasing lengths of the other finite matches >=45.
// Auxiliary inputs m E x1 y1 x2 y2 use 0..2 sites. Their output is
//         zero-based row, E, phase, N5..10.
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <sstream>
#include <stdexcept>
#include <string>
#include <utility>
#include <vector>
using namespace std;

namespace {
const string W =
    "1011000011011000011000011010000101111000010010000111"
    "1010000100001111010000101100111100110000110010110110";
constexpr int L=104, M=1780, P=624, mask=(1<<20)-1;
constexpr int center=4096, side=2*center;
// Coordinates are u=x+y and v=x-y. The facing index increases clockwise.
constexpr int du[]={1,1,-1,-1}, dv[]={-1,1,1,-1};
constexpr int sx[]={-1,-1,1,1}, sy[]={-1,1,1,-1};
uint8_t field[side][side], suffix[1<<20];
string wave;
array<int,46> rate{};
void need(bool b, const char* msg){if(!b)throw runtime_error(msg);}

struct Point {
    int u=0,v=0;
    Point offset(int a,int b)const{return {u+a,v+b};}
    bool operator==(Point q)const{return u==q.u&&v==q.v;}
    bool valid()const{return -center<=u&&u<center&&-center<=v&&v<center;}
    uint8_t& cell()const{return field[u+center][v+center];}
    int height(int a)const{
        switch(a){case 0:return -u;case 1:return -v;case 2:return u;default:return v;}
    }
};
struct Record {Point p;int face;};
using Interval=pair<int,int>;
struct Scan {
    int k=0,len=0,last=-1;
    int add(int bit,int i){
        k=(2*k+bit)&mask;
        int code=suffix[k];
        if(i<19)code=min(code,i+1);
        int phase=code-20;
        if(code<20)len=code;
        else if(len>=20&&phase==(last+1)%L)++len;
        else len=20;
        last=phase;
        return len;
    }
};
void prepare(const string& path){
    need(W.size()==L,"standard period");
    for(int phase=0;phase<L;++phase){
        int a=0;
        for(int r=1;r<=20;++r){
            a=2*a+W[(phase+r-1)%L]-'0';
            for(int z=a;z<=mask;z+=1<<r){
                if(r==20){
                    need(suffix[z]<20,"phase collision");
                    suffix[z]=uint8_t(20+phase);
                }else if(suffix[z]<r)suffix[z]=uint8_t(r);
            }
        }
    }
    ifstream f(path);
    string s;
    while(f>>s)wave+=s;
    need(wave.size()==M&&wave.find_first_not_of("01")==string::npos,"wave file");
    wave+=wave;
    need(wave.find(wave.substr(0,M),1)==M,"imprimitive wave");
    Scan scan;
    for(int i=0;i<2*M;++i){
        int n=scan.add(wave[i]-'0',i);
        if(i>=M)for(int r=5;r<=45;++r)rate[r]+=int(n<r);
    }
    need(rate[5]==32&&rate[6]==163&&rate[45]==M,"wave increments");
}

struct Auditor {
    vector<Record> path;
    string word;
    vector<Interval> good;
    array<int,46> count{};
    int e=0,phase=0,angle=0,cut=0,active=3;
    int dx=0,dy=0;
    array<Point,3> seed{};
    array<int,3> first{};
    int upper=-100000000,lower=-100000000,constant=0;
    int height(int t)const{return path[t].p.height(angle);}
    void replay(){
        first.fill(-1);
        for(int j=0;j<active;++j){
            Point p=seed[j];
            need(p.valid()&&p.cell()==0,"seed out of bounds or duplicate");
            p.cell()=1;
        }
        path.resize(e+P+1);
        word.resize(e+P);
        good.clear();
        array<int,46> hist{};
        Point p{};
        int face=0;
        Scan scan;
        for(int i=0;i<e+P;++i){
            need(p.valid(),"simulation grid");
            path[i]={p,face};
            uint8_t& cell=p.cell();
            if(cell==1){
                for(int j=0;j<active;++j)if(seed[j]==p)first[j]=i;
            }
            int bit=cell&1;
            cell=uint8_t((cell^1)|2);
            if(i>=e&&i<e+L)cell^=4;
            if(i>=e+L)cell^=8;
            word[i]=char('0'+bit);
            face=(face+1+2*bit)%4;
            p=p.offset(du[face],dv[face]);
            if(i<e+L){
                int old=scan.len;
                int n=scan.add(bit,i);
                if(old>=45&&n!=old+1)good.emplace_back(i-old,i);
                hist[min(n,45)]++;
            }
        }
        path[e+P]={p,face};
        need(scan.len==L,"incorrect permanent entry");
        // The last 20-letter suffix starts at E+84. Convert to entry phase.
        phase=(scan.last+20)%L;
        need(word.compare(e,L,W+W,phase,L)==0,"incorrect phase");
        need(word.compare(e,P-L,word,e+L,P-L)==0,"later period mismatch");
        int prefix=0;
        for(int r=1;r<=45;++r){
            prefix+=hist[r-1];
            count[r]=prefix-r+1;
        }
        for(int j=0;j<active;++j)need(first[j]>=0,"unread seed");
    }
    // Between E and E+104 the visited parity is bit 2. Bit 3 records
    // later simulated toggles. Recover both earlier boards exactly.
    static int after(Point p){
        if(!p.valid())return 0;
        int b=p.cell();return (b^(b>>3))&1;
    }
    static int before(Point p){return after(p)^((p.cell()>>2)&1);}
    void certify(){
        Point a=path[e].p,b=path[e+L].p;
        dx=b.u-a.u;dy=b.v-a.v;
        need(path[e].face==path[e+L].face&&abs(dx)+abs(dy)==4&&
             (dx==0||dy==0),"standard displacement");
        for(int i=e;i<e+L;++i){
            Point y=path[i].p;
            while(y.valid()){
                Point next=y.offset(dx,dy);
                need(after(next)==before(y),"translated future board");
                y=next;
            }
        }
    }
    void range(int a,int b,bool high)const{
        need(a>=0&&a<=b&&b<=e+P,"range bounds");
        for(int t=a;t<b;++t){
            int h=height(t);
            need(high?h>=cut+24:h<cut,"cut clearance");
        }
    }
    void crossing(int a,int b,int p,int sign)const{
        need(b-a>=2*p,"short crossing");
        int u=sign*12*(sx[angle]+sy[angle]),v=sign*12*(sx[angle]-sy[angle]);
        for(int t=a;t<b-p;++t){
            need(path[t+p].p==path[t].p.offset(u,v)&&path[t+p].face==path[t].face&&
                 word[t+p]==word[t],"crossing drift or period");
        }
        range(a,a+p,sign<0);
        range(b-p,b,sign>0);
    }
    void check(vector<int> z,int id){
        if(z.size()==6){
            active=z[0];e=z[1];
            need(active>=0&&active<=2&&e>=0&&e<=2000000,"auxiliary bounds");
            for(int j=0;j<active;++j){
                int x=z[2+2*j],y=z[3+2*j];
                seed[j]={x+y,x-y};
            }
            replay();
            certify();
            cout<<id<<' '<<e<<' '<<phase;
            for(int r=5;r<=10;++r)cout<<' '<<count[r];
            cout<<'\n';
            for(int i=0;i<e+P;++i)path[i].p.cell()=0;
            return;
        }
        active=3;
        bool original=z.size()==29;
        vector<int> shortrow;
        if(z.size()==21){
            shortrow.assign(z.begin()+15,z.end());
            z.resize(15);
        }
        vector<Interval> extra;
        if(!original&&z.size()>=16){
            need(z[15]>=0&&int(z.size())==16+2*z[15],"extra crossing fields");
            for(int j=0;j<z[15];++j)extra.emplace_back(z[16+2*j],z[17+2*j]);
            z.resize(15);
        }
        if(original){
            vector<int> a(z.begin(),z.begin()+7);
            a.push_back(9977);
            a.insert(a.end(),z.begin()+7,z.begin()+13);
            a.push_back(0);
            z.insert(z.end(),a.begin(),a.end());
        }
        need(original||z.size()==15,"expected 15 or 29 integers");
        const int *v=z.data()+(original?29:0);
        e=v[6];angle=v[14];cut=v[13];
        int s=v[7],t=v[8],a=v[9],b=v[10],u=v[11],w=v[12];
        need(0<=s&&s<t&&t<=a&&a<b&&b<=u&&u<w&&w<=e&&e<=2000000,
             "crossing order or time guard");
        need(cut>0&&0<=angle&&angle<4,"cut or axis");
        upper=lower=-100000000;
        for(int j=0;j<3;++j){
            int x=v[2*j],y=v[2*j+1];
            seed[j]={x+y,x-y};
            int h=seed[j].height(angle);
            need(j==2?h<cut:h>=cut+24,"seed side");
            if(j==2)constant=max(abs(x),abs(y));
            else{
                upper=max({upper,sx[angle]*x,sy[angle]*y});
                lower=max({lower,-sx[angle]*x,-sy[angle]*y});
            }
        }
        replay();
        certify();
        range(0,s,false);crossing(s,t,P,1);
        range(t,a,true);crossing(a,b,P,-1);
        range(b,u,false);crossing(u,w,M,1);
        int start=w;
        bool high=true;
        for(auto [left,right]:extra){
            need(start<=left&&left<right&&right<=e,"extra crossing order");
            range(start,left,high);
            crossing(left,right,P,high?-1:1);
            high=!high;
            start=right;
        }
        range(start,e+P,high);
        need(wave.find(word.substr(u,M))<M,"wrong 1780-letter wave");
        vector<int> lengths;
        int found1=0,found2=0;
        size_t used=0;
        for(auto [left,right]:good){
            if(left==s&&right==t)++found1;
            else if(left==a&&right==b)++found2;
            else if(used<extra.size()&&extra[used]==Interval(left,right))++used;
            else lengths.push_back(right-left);
        }
        need(found1==1&&found2==1,"W crossings must be maximal finite matches");
        need(used==extra.size(),"nonmaximal extra crossing");
        sort(lengths.begin(),lengths.end());
        int expected=e-(t-s-44)-(b-a-44);
        for(auto [left,right]:extra)expected-=right-left-44;
        for(int length:lengths)expected-=length-44;
        need(expected==count[45],"long match count");
        if(!shortrow.empty()){
            need(phase==shortrow[0],"short-table phase");
            for(int r=6;r<=10;++r)need(count[r]==shortrow[r-5],"short-table price");
        }
        if(original){
            need(0<=z[13]&&z[13]<4,"heading value");
            int h=(z[13]+1)%4;
            need(dx==2*(sx[h]+sy[h])&&dy==2*(sx[h]-sy[h]),"tail heading");
            for(int r=5;r<=10;++r){
                need(count[r]==z[14+r-5]&&rate[r]==z[20+r-5],"recorded price");
            }
        }
        int R=max({upper,lower,constant});
        cout<<id<<' '<<e<<' '<<phase<<' '<<R<<' '<<upper<<' '<<lower<<' '<<constant;
        for(int q:first)cout<<' '<<q;
        for(int r=5;r<=45;++r)cout<<' '<<count[r];
        cout<<' '<<lengths.size();
        for(int n:lengths)cout<<' '<<n;
        cout<<'\n';
        for(int i=0;i<e+P;++i)path[i].p.cell()=0;
    }
};
} // namespace
int main(int argc,char**argv){
    ios::sync_with_stdio(false);
    int id=0;
    try{
        need(argc<=3,"usage: audit [input.txt|-] [wave.txt]");
        prepare(argc>2?argv[2]:"wave.txt");
        ifstream input;
        if(argc>1&&string(argv[1])!="-")input.open(argv[1]);
        istream& f=(argc>1&&string(argv[1])!="-")?static_cast<istream&>(input):cin;
        need(bool(f),"cannot read input");
        Auditor test;
        long long total=0;
        string line;
        while(getline(f,line)){
            if(line.empty()||line[0]=='#')continue;
            istringstream stream(line);
            vector<int> values;
            for(int x;stream>>x;){
                need(x>=-5000000&&x<=5000000,"input integer guard");
                values.push_back(x);
            }
            need(stream.eof(),"noninteger");
            test.check(values,id);
            ++id;total+=test.e;
        }
        cout.flush();
        need(id>0&&f.eof()&&cout.good(),"I/O check or no records");
        cerr<<"PASS rows "<<id<<" total E "<<total<<"\nN5..N45 increments";
        for(int r=5;r<=45;++r)cerr<<' '<<rate[r];
        cerr<<'\n';
    }catch(const exception& e){
        cerr<<"ERROR row "<<id<<" "<<e.what()<<'\n';
        return 1;
    }
}

