// Exact finite encoding of the desired joint coverage; deterministic greedy reduction.
// Compile only this file. Shares the unmodified projection routine of residues.cpp.
#define main projection_main
#include "residues.cpp"
#undef main
#include <queue>
#include <set>
#include <cstdint>

namespace {
using namespace std;
const pair<int,int> extra[]={
    {68,133639},{68,146099},{68,154999},{68,158559},{68,165679},{120,110723},
    {183,158757},{183,164097},{183,167657},{183,169437},{183,174777},{183,176557}
};
struct Goal {int r,e,price;};
vector<Goal> goals;
vector<vector<int>> rows,cols;
int64_t edges=0;

void targets(const char* path) {
    set<pair<int,int>> holes;
    ifstream t(path);
    int r0,a0;
    while(t>>r0>>a0)check(holes.insert({r0,a0}).second,"duplicate first hole");
    check(t.eof()&&holes.size()==313,"expected 313 first classes");
    int64_t joint=0,finite=0,empty=0;
    for(int r=START;r<=LAST;r++) {
        int b=rate(r),parts=b/gcd(b,F),L=parts*F;
        vector<int> lim(b,INF);
        auto add=[&](int n) {
            int e=n%b;
            check(n>=second[r][e],"unattainable demand");
            lim[e]=min(lim[e],n);
        };
        for(int a=0;a<F;a++) {
            int z=first[r][a];
            check((z==INF)==(holes.count({r,a})!=0),"incompatible first coverage");
            if(z==INF) {
                for(int j=0;j<parts;j++) {
                    int w=a+F*j,e=w%b,v=second[r][e];
                    if(v==INF){empty++;continue;}
                    // The first price in this CRT progression reachable by the full bank.
                    int n=w+max(0,(v-w+L-1)/L)*L;
                    check(n>=v && n-L<v,"nonminimal first CRT price");
                    add(n);
                    joint++;
                }
            } else {
                // Every point already reached by the first bank stays reached.
                for(int n=z-F;n>=B;n-=F) if(second[r][n%b]<=n) {
                    add(n);
                    finite++;
                }
            }
        }
        for(auto [r1,n]:extra)if(r1==r)add(n);
        // Replace the second threshold table by an index into a vector of conditions.
        for(int e=0;e<b;e++) {
            second[r][e]=-1;
            if(lim[e]<INF) {
                second[r][e]=int(goals.size());
                goals.push_back({r,e,lim[e]});
            }
        }
    }
    check(joint+empty>0,"no CRT conditions");
    cols.resize(goals.size());
    cerr<<"reachable CRT progressions "<<joint<<", absent "<<empty
        <<", repaired nonempty classes "<<finite<<", pinned points "<<size(extra)
        <<", coalesced conditions "<<goals.size()<<"\n";
}

void incidence(const char* input,const char* scores) {
    ifstream roots(input),table(scores);
    string line,t;
    int id=0;
    while(getline(roots,line)) {
        check(bool(getline(table,t)),"score rows");
        istringstream root(line),out(t);
        int x,base=-1,m=0;
        for(int i=0;i<6;i++)root>>x;
        root>>base>>x>>x>>m;
        int index=-1,E=-1;
        out>>index>>E;
        check(index==id && E==base && m>=2,"mismatched row");
        for(int i=2;i<9;i++)out>>x;
        rows.emplace_back();
        auto apply=[&](int r,int n) {
            int b=rate(r),c=second[r][n%b];
            if(c>=0 && n<=goals[c].price) {
                check(goals[c].r==r&&goals[c].e==n%b,"column mismatch");
                rows.back().push_back(c);
                cols[c].push_back(id);
                edges++;
            }
        };
        int n=0;
        for(int r=5;r<=66;r++){
            out>>n;
            if(r>=START)apply(r,n);
        }
        int count=-1;
        out>>count;
        check(0<=count&&count<=E,"bad fixed length count");
        vector<int> fixed(count);
        for(auto& i:fixed)out>>i;
        check(out&&root&&is_sorted(fixed.begin(),fixed.end()),"profile");
        // Derive the forward difference from a descending list of lifetimes.
        int left=0;
        for(int r=67;r<=LAST;r++) {
            while(left<count && fixed[left]+1<r)left++;
            n+=m-2+count-left;
            check(n<=E,"invalid monotone cost");
            apply(r,n);
        }
        id++;
    }
    check(roots.eof()&&!getline(table,t)&&table.eof()&&id>0,"record count");
    for(const auto& c:cols)check(!c.empty(),"unwitnessed condition");
    cerr<<"rows "<<id<<", edges "<<edges<<"\n";
}

vector<int> choose(int method) {
    vector<int> degree(rows.size()),price(cols.size()),count(cols.size()),picked;
    vector<unsigned char> used(rows.size());
    for(int c=0;c<int(cols.size());c++) {
        int size=int(cols[c].size());
        price[c]=method==0?1:method==1?1+8192/size:1+65536/size/size;
        for(int j:cols[c])degree[j]+=price[c];
    }
    int remain=int(cols.size());
    auto include=[&](int i) {
        check(!used[i] && degree[i]>0,"double pick");
        used[i]=1;picked.push_back(i);
        for(int c:rows[i])if(count[c]++==0) {
            remain--;
            for(int j:cols[c])degree[j]-=price[c];
        }
    };
    for(const auto& col:cols)if(col.size()==1&&!used[col[0]])include(col[0]);
    size_t forced=picked.size();
    priority_queue<pair<int,int>> heap;
    for(int i=0;i<int(rows.size());i++) if(degree[i]>0)heap.push({degree[i],-i});
    while(remain) {
        check(!heap.empty(),"uncovered");
        auto [bound,neg]=heap.top();heap.pop();
        int i=-neg;
        if(!degree[i])continue;
        if(bound==degree[i])include(i);
        else heap.push({degree[i],-i});
    }
    size_t pre=picked.size();
    // Delete redundant choices, preserving coverage.
    for(auto it=picked.rbegin();it!=picked.rend();++it) {
        int i=*it;
        if(all_of(rows[i].begin(),rows[i].end(),[&](int c){return count[c]>=2;})) {
            for(int c:rows[i])count[c]--;
            used[i]=0;
        }
    }
    picked.clear();
    for(int i=0;i<int(rows.size());i++)if(used[i]) {
        check(any_of(rows[i].begin(),rows[i].end(),[&](int c){return count[c]==1;}),
              "redundant root");
        picked.push_back(i);
    }
    check(all_of(count.begin(),count.end(),[](int v){return v>0;}),"lost condition");
    cerr<<"method "<<method<<", forced "<<forced<<", initial "<<pre
        <<", after pruning "<<picked.size()<<"\n";
    return picked;
}
}
int main(int argc,char**argv)try {
    check(argc==6,"usage: greedy single scores1 double scores2 first_holes");
    for(int r=START;r<=LAST;r++){fill(first[r],first[r]+F,INF);fill(second[r],second[r]+D,INF);}
    load(argv[1],argv[2],false);
    load(argv[3],argv[4],true);
    targets(argv[5]);
    incidence(argv[3],argv[4]);
    vector<int> ans;
    for(int m=0;m<3;m++) {
        auto p=choose(m);
        if(ans.empty() || p.size()<ans.size())ans=std::move(p);
    }
    for(int i:ans)cout<<i<<'\n';
    cout.flush();check(bool(cout),"write failure");
    cerr<<"selected "<<ans.size()<<"\n";
    return 0;
} catch(const exception& e) {
    cerr<<"greedy: "<<e.what()<<"\n";
    return 1;
}
