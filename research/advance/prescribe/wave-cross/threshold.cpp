// C++17: exact simultaneous thresholds for both published wave banks.
// Inputs are the roots and the corresponding stdout of wavecheck.
// Independent axis choices for the finite part: r, or n with --transpose.
// No trajectory code is imported. Read the proof in THRESHOLDS.md.
#include <algorithm>
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <sstream>
#include <stdexcept>
#include <string>
#include <utility>
#include <vector>

namespace scan {
using namespace std;
using U=uint64_t;
constexpr int FIRST=201, START=1413, FAR=12537;
constexpr int STEP=1780, GAP=119166, CAP=290426, LINE=6100000;
constexpr int MAXD=7, RGUARD=100000, INF=1000000000;
void need(bool value,const char* message) {if(!value)throw runtime_error(message);}

struct Row {
    int e=0,k=0,h=0;
    array<int,5> x{}; // moving lengths + 1
    array<int,7> z{}; // static lengths + 1, only those >START
    int base=0;       // e - sum(x)
    int first()const {
        int n=base+k*START;
        for(int j=0;j<h;j++)n-=z[j]-START;
        return n;
    }
};
struct Answer {
    vector<int> t;
    vector<vector<int>> missing;
    vector<pair<int,int>> gaps;
    int last=START;
    Answer():t(RGUARD+1),missing(START) {}
    void early(int r,const int* first) {
        int worst=-1;
        for(int d=0;d<STEP;d++) {
            if(first[d]==INF) {missing[r].push_back(d);continue;}
            worst=max(worst,first[d]-STEP);
            for(int n=first[d]-STEP;n>=GAP;n-=STEP)gaps.emplace_back(r,n);
        }
        t[r]=worst+1;
    }
    void print() {
        int top=0,at=0,diff=0,empty=0;
        for(int r=FIRST;r<=last;r++) {
            cout<<"T "<<r<<' '<<t[r];
            if(r<START) {
                for(int d:missing[r]){cout<<' '<<d;empty++;}
            } else {
                if(t[r]>top)top=t[r],at=r;
                if(t[r]!=t[last])diff=r;
            }
            cout<<'\n';
        }
        int shortGaps=0;
        sort(gaps.begin(),gaps.end());
        need(adjacent_find(gaps.begin(),gaps.end())==gaps.end(),"duplicate hole");
        for(auto [r,n]:gaps) {
            cout<<"G "<<r<<' '<<n<<'\n';
            if(r<START)shortGaps++;
        }
        cout.flush();need(bool(cout),"output failed");
        cerr<<"r 201..1412, absent residue classes "<<empty
            <<", finite gaps at or above "<<GAP<<" = "<<shortGaps<<'\n';
        cerr<<"r >= 1413, uniform threshold "<<top<<", first at "<<at
            <<", finite gaps at or above "<<GAP<<" = "<<gaps.size()-shortGaps<<'\n';
        cerr<<"Last tested length "<<last<<", threshold "<<t[last]<<" from "<<diff+1<<"\n";
    }
};
struct Bank {
    vector<Row> rows;
    void load(const string& source,const string& output,Answer& res) {
        ifstream roots(source),scores(output);
        need(roots && scores,"cannot open files");
        vector<array<int,STEP>> early(START);
        for(auto& a:early)a.fill(INF);
        string raw,ans;
        while(getline(roots,raw)) {
            need(bool(getline(scores,ans)),"missing score");
            istringstream a(raw),b(ans);
            int skip,m=0,ID=-1,E=0;
            Row p;
            for(int i=0;i<6;i++)a>>skip;
            a>>p.e>>skip>>skip>>m;
            need(a && 0<p.e && p.e<=10000000 && 3<=m && m<=6,"row bounds");
            p.base=p.e;
            for(int i=0;i<m;i++) {
                int s=0,t=0,P=0;
                a>>s>>t>>P;
                need(a && 0<=s && s<t && t<=p.e,"span");
                if(P==624) {
                    int x=t-s+1;
                    need(p.k<5 && x>=START,"short moving interval");
                    p.x[p.k++]=x;
                    p.base-=x;
                } else need(P==STEP,"period");
            }
            need(p.k==m-1,"wave count");
            sort(p.x.begin(),p.x.begin()+p.k);
            b>>ID>>E;
            need(b && ID==int(rows.size()) && E==p.e,"score alignment");
            for(int i=2;i<48;i++)b>>skip;
            int l=0;
            b>>l;
            need(b && l>=0 && l<=p.e,"length count");
            int64_t start=int64_t(p.base)+p.k*FIRST;
            vector<int> fixed;
            for(int j=0;j<l;j++) {
                int v=0;b>>v;
                need(b && v>=45 && v<=E+19,"length entry");
                if(v>=FIRST) {
                    fixed.push_back(v+1);
                    start-=v+1-FIRST;
                }
                if(v+1>START) {
                    need(p.h+p.k<MAXD,"slope exceeds capacity");
                    p.z[p.h++]=v+1;
                }
            }
            string extra;
            need(!(a>>extra) && !(b>>extra),"trailing data");
            need(start>=0 && start<=E,"invalid first price");
            need(is_sorted(fixed.begin(),fixed.end()),"unsorted matches");
            // Every moving match already covers r < START at q=0.
            // All q simply add STEP. Static matches switch off at l+1.
            int n=int(start);
            size_t next=0;
            for(int r=FIRST;r<START;r++) {
                int& f=early[r][n%STEP];
                f=min(f,n);
                n+=p.k+int(fixed.size()-next);
                while(next<fixed.size() && fixed[next]<=r+1)next++;
            }
            need(n==p.first(),"fixed knot sweep");
            rows.push_back(p);
        }
        need(roots.eof()&&!getline(scores,ans)&&scores.eof()&&!rows.empty(),"input alignment");
        for(int r=FIRST;r<START;r++)res.early(r,early[r].data());
        cerr<<"Aligned profiles "<<rows.size()<<"\n";
    }

    void bound()const {
        array<int,3028> smallH;
        array<int,STEP> largeH;
        smallH.fill(INF);largeH.fill(INF);
        for(const Row&p:rows)if(p.k==2) {
            int x=p.x[1],y=p.x[0],e=p.e;
            need(p.base>=0 && (p.h==0||p.z[p.h-1]<=FAR),"large-length certificate bounds");
            if(156LL*e-757LL*x>=LINE) smallH[e%3028]=min(smallH[e%3028],e);
            if(156LL*(e-x)-601LL*y<=LINE) largeH[p.base%STEP]=min(largeH[p.base%STEP],e);
        }
        int s=*max_element(smallH.begin(),smallH.end());
        int l=*max_element(largeH.begin(),largeH.end());
        need(s<=CAP && l<=CAP,"uncovered asymptotic cone");
        cerr<<"Two-cone E bounds "<<s<<' '<<l<<"\n";
        int worst=0,at=0;
        for(int r=START;r<FAR;r++) {
            array<int,STEP> first;first.fill(INF);
            for(const Row& p:rows) {
                int a=p.base+p.k*r;
                for(int j=0;j<p.h;j++)a-=max(0,p.z[j]-r);
                need(a>=0,"negative terminal intercept");
                int q=max(0,(r-p.x[0]+623)/624);
                int& f=first[a%STEP];
                f=min(f,a+q*STEP);
            }
            int t=*max_element(first.begin(),first.end())-STEP+1;
            need(t<=CAP,"uncovered terminal residue");
            if(t>worst)worst=t,at=r;
        }
        cerr<<"Terminal-only upper bound for 1413..12536 "<<worst<<", at "<<at<<"\n";
    }
};

inline int top(U v) {
    int answer=0;
    for(int step:{32,16,8,4,2,1})if(v>>step){v>>=step;answer+=step;}
    return answer;
}
inline U read64(const U *p,int pos) {
    if(pos<0)return pos<=-64?0:p[0]<<(-pos);
    int i=pos>>6,k=pos&63;
    return (p[i]>>k)|(k?p[i+1]<<(64-k):0);
}

// Sweep increasing length. Each affine slope has its own dynamic bit set
// of intercepts, with multiplicities so deletion is exact.
class ByLength {
    static constexpr int OFF=256,WIDTH=CAP+OFF,WORDS=(WIDTH+63)/64+2;
    vector<int> count;
    vector<U> supports;
    vector<vector<int>> remove;
    int64_t parameters=0,events=0;
    void add(int d,int a) {
        need(0<=d && d<=MAXD && -OFF<=a && a<CAP,"intercept capacity");
        int i=a+OFF;
        if(count[d*WIDTH+i]++==0)supports[d*WORDS+(i>>6)]|=U(1)<<(i&63);
    }
    void change(int code,int r) {
        int d=code&7,i=code>>3;
        need(d>0 && count[d*WIDTH+i]>0,"stale intercept");
        if(--count[d*WIDTH+i]==0)supports[d*WORDS+(i>>6)]^=U(1)<<(i&63);
        add(d-1,i-OFF+r);
    }
public:
    ByLength():count((MAXD+1)*WIDTH),supports((MAXD+1)*WORDS),remove(RGUARD+1) {}
    void solve(const Bank& bank,Answer& res) {
        for(const Row& p:bank.rows) {
            int n=p.first();
            for(int q=0;n+STEP*q<CAP;q++) {
                parameters++;
                int d=p.k+p.h;
                int a=n+STEP*q-d*START;
                array<int,MAXD> knots;
                for(int i=0;i<p.k;i++)knots[i]=p.x[i]+624*q;
                for(int i=0;i<p.h;i++)knots[p.k+i]=p.z[i];
                sort(knots.begin(),knots.begin()+d);
                need(knots[0]>=START && knots[d-1]<=RGUARD,"length capacity");
                res.last=max(res.last,knots[d-1]);
                add(d,a);
                for(int i=0;d;i++) {
                    int t=knots[i];
                    // If the old line is already out of range, both it and
                    // every later branch remain outside the price box.
                    if(a+d*t>=CAP)break;
                    remove[t].push_back((a+OFF)*8+d);
                    events++;
                    a+=t;d--;
                }
            }
        }
        cerr<<"Length sweep parameters "<<parameters<<", changes "<<events<<"\n";
        for(int r=START;r<=res.last;r++) {
            for(int code:remove[r])change(code,r);
            int threshold=0;
            for(int start=(CAP-1)&~63;start>=0;start-=64) {
                U hits=0;
                for(int d=0;d<=MAXD;d++)
                    hits|=read64(supports.data()+d*WORDS,start+OFF-d*r);
                if(start+64>CAP)hits|=~U(0)<<(CAP-start);
                if(~hits) {
                    if(!threshold)threshold=start+top(~hits)+1;
                    for(U v=~hits;v;v&=v-1) {
                        int n=start+top(v&-v);
                        if(n>=GAP)res.gaps.emplace_back(r,n);
                    }
                    if(start<GAP)break;
                }
            }
            res.t[r]=threshold;
        }
    }
};

// Transposed verification. Scan decreasing n. For an active interval with
// n=n0+d(r-r0), store r0-floor(n0/d) in class (d,n0 mod d). A price
// selects one class per positive slope. Plateaus are handled separately.
class ByPrice {
    static constexpr int GROUPS=MAXD*(MAXD+1)/2,BIAS=CAP+64;
    static constexpr int WIDTH=BIAS+RGUARD+64,WORDS=(WIDTH+63)/64+2;
    vector<int> counts,tail;
    vector<U> active;
    vector<vector<int>> updates;
    int64_t parameters=0,chunks=0;
    static int bucket(int d,int rem){return d*(d-1)/2+rem;}
    void emit(int a,int b,int first,int last,int d) {
        need(0<=first && first<CAP && last-first==d*(b-a),"transposed segment");
        int p=BIAS+a-first/d;
        need(0<=p && p<WIDTH && d>=1 && d<=MAXD,"transposed offset");
        int code=bucket(d,first%d)*WIDTH+p;
        updates[min(last,CAP-1)].push_back(code);
        if(first)updates[first-1].push_back(-code-1);
        chunks++;
    }
    void modify(int tag) {
        int key=tag<0?-tag-1:tag;
        int pos=key%WIDTH,b=key/WIDTH;
        U& v=active[b*WORDS+(pos>>6)];
        if(tag>=0) {
            if(counts[key]++==0)v|=U(1)<<(pos&63);
        } else {
            need(counts[key]>0,"empty transposed event");
            if(--counts[key]==0)v^=U(1)<<(pos&63);
        }
    }
public:
    ByPrice():counts(GROUPS*WIDTH),tail(CAP,INF),active(GROUPS*WORDS),updates(CAP) {}
    void solve(const Bank& bank,Answer& res) {
        for(const Row& p:bank.rows) {
            for(int q=0;q<=CAP/STEP;q++) {
                int entry=p.e+q*(STEP+624*p.k);
                auto evaluate=[&](int r) {
                    int n=entry;
                    for(int j=0;j<p.k;j++)n-=max(0,p.x[j]+624*q-r);
                    for(int j=0;j<p.h;j++)n-=max(0,p.z[j]-r);
                    return n;
                };
                if(evaluate(START)>=CAP)break;
                parameters++;
                int last=p.x[p.k-1]+624*q;
                if(p.h)last=max(last,p.z[p.h-1]);
                need(last<=RGUARD,"transposed length capacity");
                res.last=max(res.last,last);
                if(entry<CAP)tail[entry]=min(tail[entry],last);
                int a=START;
                while(a<last) {
                    int b=last,d=0;
                    auto include=[&](int t){if(t>a){d++;b=min(b,t);}};
                    for(int j=0;j<p.k;j++)include(p.x[j]+624*q);
                    for(int j=0;j<p.h;j++)include(p.z[j]);
                    int first=evaluate(a);
                    if(first>=CAP)break;
                    emit(a,b-1,first,evaluate(b-1),d);
                    a=b;
                }
            }
        }
        cerr<<"Price sweep parameters "<<parameters<<", finite progressions "<<chunks<<"\n";
        vector<U> empty((res.last-START)/64+1,~U(0));
        int open=res.last-START+1;
        for(int n=CAP-1;n>=0 && (n>=GAP || open>0);n--) {
            for(int event:updates[n])modify(event);
            array<const U*,MAXD> block;
            array<int,MAXD> shift;
            for(int j=0;j<MAXD;j++) {
                int d=j+1;
                block[j]=active.data()+bucket(d,n%d)*WORDS;
                shift[j]=BIAS-n/d;
            }
            int stop=min(tail[n],res.last+1);
            for(int r=START,j=0;r<stop;r+=64,j++) {
                if(n<GAP && !empty[j])continue;
                U hits=0;
                for(int z=0;z<MAXD;z++)hits|=read64(block[z],r+shift[z]);
                if(r+64>stop)hits|=~U(0)<<(stop-r);
                U holes=~hits;
                if(n<GAP)holes&=empty[j];
                for(U bits=holes;bits;bits&=bits-1) {
                    int idx=r+top(bits&-bits);
                    if(n>=GAP)res.gaps.emplace_back(idx,n);
                    if(!res.t[idx]){res.t[idx]=n+1;open--;}
                }
                empty[j]&=hits;
            }
        }
    }
};

int run(int argc,char**argv) {
    bool dual=argc==4 && string(argv[3])=="--transpose";
    need(dual || argc==3,"usage: threshold INPUT SCORES [--transpose]");
    Answer answer;
    Bank bank;
    bank.load(argv[1],argv[2],answer);
    bank.bound();
    if(dual)ByPrice().solve(bank,answer);
    else ByLength().solve(bank,answer);
    answer.print();
    return 0;
}
}
int main(int argc,char**argv)try {
    std::ios::sync_with_stdio(false);
    return scan::run(argc,argv);
} catch(const std::exception& e) {std::cerr<<e.what()<<'\n';return 1;}
