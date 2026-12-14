// Separate one-cell proof. No ant or atlas source is imported here.
// Read only the raw profiles. Sweep every ray in the forward direction,
// retain *all* prices, and count ordered-prefix completions via intervals.
#include <algorithm>
#include <array>
#include <bitset>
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
void require(bool ok,const string&msg) {if(!ok) throw runtime_error(msg);}
constexpr int MAXPRICE=106258, LAST=MAXPRICE+21, SHORT=106, CORE=46;
constexpr int STOP=LAST+1;
using Set=vector<int>;
using Groups=vector<Set>;
using Segs=vector<pair<int,int>>; // sorted half-open intervals
struct Row {
    bitset<SHORT+1> low;
    Set spots;
    int tail=STOP;
    void absorb(int r) {
        if(r<=SHORT) low.set(r);
        else spots.push_back(r);
    }
    void finish() {
        sort(spots.begin(),spots.end());
        spots.erase(unique(spots.begin(),spots.end()),spots.end());
        while(!spots.empty() && spots.back()>=tail) spots.pop_back();
        while(!spots.empty() && spots.back()+1==tail) {
            --tail;
            spots.pop_back();
        }
    }
    bool has(int r)const {
        if(r<=SHORT) return low[r];
        return r>=tail || binary_search(spots.begin(),spots.end(),r);
    }
};
array<Row,MAXPRICE+1> row;
int largeE,largeShort;
void price(int n,int r) {
    require(n>=0 && r>=5 && r<=LAST,"range error");
    if(r<CORE) largeShort=max(largeShort,n);
    if(n<=MAXPRICE) row[n].absorb(r);
}
void plateau(int E,int r) {
    if(E>MAXPRICE) return;
    for(;r<=SHORT;r++) price(E,r);
    require(r<=LAST,"plateau is too late");
    row[E].tail=min(row[E].tail,r);
}
void build(const string &file) {
    ifstream f(file);
    int charts=0,nray=0;
    string line;
    while(getline(f,line)) {
        istringstream in(line);
        int m,x,y,E;
        require(bool(in>>m>>x>>y>>E),"missing header");
        require(m==(charts!=0),"cardinality");
        largeE=max(largeE,E);
        for(int r=5,n;r<=19;r++) {
            require(bool(in>>n),"missing small price");
            price(n,r);
        }
        Set mobile,all;
        int fixedEnd=19;
        for(int v;in>>v;) {
            require(abs(v)>=20 && abs(v)<=MAXPRICE,"bad match");
            all.push_back(abs(v));
            if(v<0) mobile.push_back(-v);
            else fixedEnd=max(fixedEnd,v);
        }
        require(in.eof(),"bad character in input");
        charts++;
        // Evaluate N_r = E - sum (ell+1-r)_+ directly, for the base profile.
        sort(all.begin(),all.end(),greater<int>());
        int last=all.empty()?19:all[0];
        for(int r=20;r<=last;r++) {
            int n=E;
            for(int len:all) {
                if(len<r) break;
                n-=len+1-r;
            }
            price(n,r);
        }
        plateau(E,last+1);
        if(mobile.empty()) continue;
        nray++;
        int first=*min_element(mobile.begin(),mobile.end());
        require(first>=125 && fixedEnd<first,"separated moving intervals");
        // Where r<=first+1 the current and next k give the same cost.
        // Stop when even the shortest moving match covers the whole box.
        for(int k=1;first+1<LAST;k++) {
            int start=first+2;
            first+=104;
            last+=104;
            int end=E+104*k*int(mobile.size());
            for(int r=start;r<=min(LAST,last);r++) {
                int n=end;
                for(int len:mobile) n-=max(0,len+104*k+1-r);
                price(n,r);
            }
            plateau(end,last+1);
        }
    }
    require(f.eof() && charts==2059 && nray==22 && largeE==MAXPRICE && largeShort==105763,
            "chart totals");
    for(Row& a:row) a.finish();
    cout<<"Forward profiles "<<charts<<", rays "<<nray<<", largest E at base "<<largeE
        <<", largest price through 45 "<<largeShort<<".\n";
}

int tail_of(const Set&s,int end) {
    for(int i:s) end=min(end,row[i].tail);
    return end;
}
Set hits(const Set&s,int lo,int end) {
    Set out;
    for(int i:s) {
        auto& v=row[i].spots;
        for(auto it=lower_bound(v.begin(),v.end(),lo);it!=v.end() && *it<end;it++) out.push_back(*it);
    }
    sort(out.begin(),out.end());
    out.erase(unique(out.begin(),out.end()),out.end());
    return out;
}
Segs meet(const Segs&a,const Segs&b) {
    Segs out;
    size_t i=0,j=0;
    while(i<a.size() && j<b.size()) {
        int l=max(a[i].first,b[j].first),r=min(a[i].second,b[j].second);
        if(l<r) out.emplace_back(l,r);
        if(a[i].second<b[j].second) i++;
        else j++;
    }
    return out;
}
Segs allowed(const Groups& witnesses,int lo,int end) {
    Segs result={{lo,end}};
    for(const Set&w:witnesses) {
        int t=tail_of(w,end);
        if(t<=lo) continue;
        Segs v;
        for(int r:hits(w,lo,t)) {
            if(!v.empty() && v.back().second==r) v.back().second++;
            else v.emplace_back(r,r+1);
        }
        if(t<end) v.emplace_back(t,end);
        result=meet(result,v);
        if(result.empty()) break;
    }
    return result;
}

array<array<int64_t,STOP+1>,9> changes;
int64_t nodes;
void add(int size,int lo,int end) {
    if(lo>=end) return;
    require(size>=3 && size<=8 && end<=STOP,"unexpected cardinality or maximum");
    changes[size][lo]++;
    changes[size][end]--;
}
void visit(int last,const Set&alive,const Groups&priv) {
    ++nodes;
    int size=int(priv.size())+1;
    auto step=[&](int r) {
        Set keep,lost;
        for(int n:alive) (row[n].has(r)?keep:lost).push_back(n);
        if(lost.empty()) return;
        Groups next;
        for(const auto& w:priv) {
            Set v;
            for(int n:w) if(row[n].has(r)) v.push_back(n);
            if(v.empty()) return;
            next.push_back(std::move(v));
        }
        if(keep.empty()) add(size,r,r+1);
        else {
            next.push_back(std::move(lost));
            visit(r,keep,next);
        }
    };
    // Low part: explicit steps. High part: retain private witnesses by
    // intersecting unions of spots and tails. Inside these intervals every
    // length except a common spot is a terminal choice for the list.
    for(int r=last+1;r<=SHORT;r++) step(r);
    int lo=max(SHORT+1,last+1),end=tail_of(alive,STOP);
    if(lo>=end) return;
    auto ranges=allowed(priv,lo,end);
    if(ranges.empty()) return;
    auto common=hits(alive,lo,end);
    auto it=common.begin();
    for(auto [a,b]:ranges) {
        while(it!=common.end() && *it<a) ++it;
        while(it!=common.end() && *it<b) {
            int r=*it++;
            add(size,a,r);
            if(alive.size()>1) step(r);
            a=r+1;
        }
        add(size,a,b);
    }
}
void count_all(const string&file) {
    int core=0;
    bitset<SHORT+1> covered;
    for(int n=0;n<=7501;n++) {
        auto& p=row[n];
        if(p.tail>SHORT+1) continue;
        bool all=true;
        for(int r=CORE;r<=SHORT;r++) if(!p.low[r]) all=false;
        if(all) {core++;covered|=p.low;}
    }
    require(core==67 && covered.count()==SHORT-4,"universal tail core");
    cout<<"Common core size "<<core<<", all prices retained through "<<MAXPRICE<<".\n"<<flush;
    for(int i=5;i<CORE;i++) for(int j=i+1;j<CORE;j++) {
        if(j==i+1 && i%5==0) cerr<<"first length "<<i<<", nodes "<<nodes<<endl;
        Set both,only_i,only_j;
        for(int n=0;n<=MAXPRICE;n++) {
            bool a=row[n].low[i],b=row[n].low[j];
            if(a && b) both.push_back(n);
            else if(a) only_i.push_back(n);
            else if(b) only_j.push_back(n);
        }
        require(!both.empty(),"two tests suffice");
        if(!only_i.empty() && !only_j.empty())
            visit(j,both,Groups{std::move(only_i),std::move(only_j)});
    }
    ofstream out(file,ios::binary);
    out<<"maximum,3,4,5,6,7,8\n";
    for(int r=5;r<=LAST;r++) {
        out<<r;
        for(int k=3;k<=8;k++) {
            auto &v=changes[k];
            v[r]+=v[r-1];
            require(v[r]>=0,"negative count");
            out<<','<<v[r];
        }
        out<<'\n';
    }
    out.close();
    require(bool(out),"write failure");
    cout<<"Unpruned price-family nodes "<<nodes<<".\n";
    for(int k=3;k<=8;k++) {
        auto& v=changes[k];
        int64_t total=0;
        int final_difference=0;
        for(int r=5;r<=LAST;r++) {
            if(v[r]!=v[LAST]) final_difference=r;
            total+=v[r];
        }
        cout<<"Size "<<k<<", count through "<<LAST<<" = "<<total
            <<", slope "<<v[LAST]<<", last difference "<<final_difference<<".\n";
    }
}
}
int main(int argc,char**argv)try {
    require(argc==3,"usage: dual roots.txt dual.csv");
    build(argv[1]); count_all(argv[2]);
    return 0;
} catch(const exception&e) {cerr<<e.what()<<"\n";return 1;}
