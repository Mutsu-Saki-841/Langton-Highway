/*
   Five-letter restriction in transverse span 12. C++17, no input.
   Every completed profile has no high exit. A dash is an explicit
   exception to the exclusion, not a proof of any surviving trajectory.
*/
#include <algorithm>
#include <cstdint>
#include <iostream>
#include <set>
#include <stdexcept>
#include <string>
#include <utility>
#include <vector>
using namespace std;
using U = uint64_t;
constexpr int H=12,L=16;
const string rows[]={"32211120123","31122210213","32102111223","31201222113"};
const string phases=
  "-0220-2220022200002000002021111313333330000000000000000000002000020220200200220021311111330000000000000031311333330000200200200000031111333133313";

// Generate on the physical d interval [b,b+12]. There is room for
// at most two intersecting eleven-lane wakes (three need span 24).
using Cases=set<pair<string,int>>;
Cases profiles(){
    Cases a;
    for (int b=0;b<2;++b) {
        auto lay=[&](string c,int start,const string& row){
            for (int k=0;k<=H;++k) {
                int i=b+k-start;
                if (0<=i && i<=10) c[k]=row[i];
            }
            return c;
        };
        string w(H+1,'0');
        a.emplace(w,b);
        for (int j=-10+2*b;j<=b+H;j+=2) for (const auto& p:rows) {
            auto c=lay(w,j,p);
            a.emplace(c,b);
            for (int k=j+12;k<=b+H;k+=2) for (const auto& q:rows)
                a.emplace(lay(c,k,q),b);
        }
    }
    return a;
}
bool use(string c,int b) {
    char forbidden=b ? '0':'3';
    if (c.front()==forbidden || c.back()==forbidden) return false;
    for (char k:c) {
        if (k=='1') return true;
        if (k=='2') return false;
    }
    return true;
}

// The two words hold layers 0..7 and 8..15 respectively.
struct Board {
    U z[2]{};
    bool empty()const{return !z[0]&&!z[1];}
    bool operator==(Board s)const{return z[0]==s.z[0]&&z[1]==s.z[1];}
    int read_flip(int f,int d){
        U bit=U(1)<<(7*(f%8)+d/2);
        U &u=z[f/8];
        int b=(u&bit)!=0;u^=bit;return b;
    }
};
class Set {
    vector<Board> slots;
    bool zero=false;
    static bool put(vector<Board>& a,Board s){
        U u=s.z[0]+s.z[1]*0x9e3779b97f4a7c15ULL;
        u=(u^(u>>30))*0xbf58476d1ce4e5b9ULL;
        u=(u^(u>>27))*0x94d049bb133111ebULL;
        size_t mask=a.size()-1,i=size_t(u^(u>>31))&mask;
        while(!a[i].empty()){
            if(a[i]==s)return false;
            i=(i+1)&mask;
        }
        a[i]=s;return true;
    }
public:
    size_t size=0;
    Set():slots(256){}
    bool insert(Board s){
        if(s.empty()){
            if(zero)return false;
            zero=true;
        }else{
            if(4*size>=3*slots.size()){
                vector<Board> bigger(slots.size()*2);
                for(Board q:slots)if(!q.empty())put(bigger,q);
                slots.swap(bigger);
            }
            if(!put(slots,s))return false;
        }
        ++size;
        if(size>24000000)throw runtime_error("unfinished closure");
        return true;
    }
};
struct Result { U states=0,steps=0;int top=0; };

Result prove(const string& c,int b,int t){
    Board start;
    for(int f=0;f<L;++f)for(int d=(f+t+b)%2;d<=H;d+=2){
        int y=(f+t-b-d+64)/2;
        if(((c[d]-'0')>>(y%2))&1)start.read_flip(f,d);
    }
    Set seen;
    seen.insert(start);
    vector<Board> stack{start};
    Result r;
    while(!stack.empty()){
        Board initial=stack.back();
        stack.pop_back();
        for(int i=b;i<H;i+=2){
            Board z=initial;
            int f=0,head=t%2,d=i+head,suffix=15,count=0;
            for(;;){
                if(++count>1000000)throw runtime_error("unfinished excursion");
                ++r.steps;
                int bit=z.read_flip(f,d);
                if(suffix==5 && !bit)break; // only 01010 wholly inside this excursion
                suffix=(2*suffix+bit)%16;
                head=(head+1-2*bit)&3;
                f+=head<2?1:-1;
                d+=head==1||head==2?1:-1;
                if(d<0||d>H)break;
                if(f<0){
                    if(seen.insert(z))stack.push_back(z);
                    break;
                }
                r.top=max(r.top,f);
                if(f==L)throw runtime_error("unresolved high arrival: "+c);
            }
        }
    }
    r.states=seen.size;
    return r;
}

int main(){
    auto cases=profiles();
    size_t index=0;
    Result sum;
    U largest=0;
    int tested=0;
    for(const auto& [c,b]:cases)if(use(c,b)){
        char t=phases.at(index++);
        if(t=='-'){
            cout<<"open "<<c<<' '<<b<<'\n';
            continue;
        }
        if(t<'0'||t>'3')throw runtime_error("phase range");
        auto r=prove(c,b,t-'0');
        cout<<c<<' '<<b<<' '<<t<<' '<<r.states<<' '<<r.steps<<' '<<r.top<<'\n';
        ++tested;
        sum.states+=r.states;sum.steps+=r.steps;
        sum.top=max(sum.top,r.top);largest=max(largest,r.states);
    }
    if(index!=phases.size())throw runtime_error("profile count changed");
    cout<<"profiles "<<cases.size()<<" candidates "<<index<<" tested "<<tested
        <<" boards "<<sum.states<<" steps "<<sum.steps<<" largest "<<largest
        <<" blocked_peak "<<sum.top<<"\nPASS\n";
}
