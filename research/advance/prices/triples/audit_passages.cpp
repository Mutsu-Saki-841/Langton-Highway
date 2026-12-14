// Independent direct-coordinate audit of the twenty shortest histories.
// C++17. Invoke on waves.dat. No other inputs and no search database.
#include <algorithm>
#include <array>
#include <cstdint>
#include <deque>
#include <fstream>
#include <iostream>
#include <map>
#include <numeric>
#include <set>
#include <sstream>
#include <stdexcept>
#include <string>
#include <tuple>
#include <utility>
#include <vector>
using namespace std;
using Point = pair<int,int>;
using Pose = array<int,4>;   // source p, sign, transverse shift, axial phase
using Placed = vector<Pose>;
using Bits = array<uint64_t,3>;
const string W =
 "1011000011011000011000011010000101111000010010000111"
 "1010000100001111010000101100111100110000110010110110";
void need(bool b, const string& s="failed check") {
    if(!b) throw runtime_error(s);
}
int rem(int x,int m) {return (x%m+m)%m;}
Point operator+(Point a,Point b) {return {a.first+b.first,a.second+b.second};}
Point operator-(Point a,Point b) {return {a.first-b.first,a.second-b.second};}
Point turn(Point p,int rotations) {
    for(int j=0;j<rem(rotations,4);j++) p={p.second,-p.first};
    return p;
}
int upright(Point d) {
    need(abs(d.first)==abs(d.second) && d.first);
    for(int j=0;j<4;j++) {
        auto [x,y]=turn(d,j);
        if(x==y && x>0)return j;
    }
    throw runtime_error("invalid drift");
}
int least(const string& w) {
    string z=w+w;
    int t=0;
    for(int j=1;j<int(w.size());j++) {
        int d=z.compare(j,w.size(),z,t,w.size());
        need(d!=0,"imprimitive");
        if(d<0)t=j;
    }
    return t;
}

struct Trace {
    string bits;
    vector<Point> pos,head;
    Trace(const vector<Point>& marks,int E,int phase) {
        set<Point> ink(marks.begin(),marks.end()),prior,seen;
        need(ink.size()==marks.size());
        Point z{0,0},h{0,1};
        for(int t=0;t<E+104;t++){
            if(t==E)prior=ink;
            pos.push_back(z);head.push_back(h);
            bool bit=bool(ink.erase(z));
            if(bit)seen.insert(z);
            else ink.insert(z);
            bits.push_back(char('0'+bit));
            h=turn(h,bit?-1:1);
            z=z+h;
        }
        pos.push_back(z);head.push_back(h);
        for(auto x:marks)need(seen.count(x),"unread marker");
        if(phase<0)phase=int((W+W).find(bits.substr(E)));
        need(phase>=0 && phase<104 && (W+W).substr(phase,104)==bits.substr(E));
        need(bits[E-1]!=W[(phase+103)%104]);
        Point d=z-pos[E];
        need(abs(d.first)==2 && abs(d.second)==2 && h==head[E]);
        for(auto p:ink) {
            Point r=p-d;
            if(!prior.erase(r))prior.insert(r);
        }
        // Literal ray test on every point of the discrepancy set.
        for(auto p:prior)for(int i=E;i<E+104;i++) {
            auto [x,y]=p-pos[i];
            need(x*d.second!=y*d.first || x*d.first<0 || x%2,"tail");
        }
    }
};
struct Layer {
    int p,m,low,high,beg=0,end=0,period=0;
    string word;
    // Input labels and toggle indicators, indexed by (x-y, x mod m).
    map<Point,int> in;
    vector<vector<int>> mask;
    Layer(const string& w):p(int(w.size())),word(w) {
        Point z{0,0},h{1,0};
        vector<Point> a;
        for(char b:w){
            a.push_back(z);
            h=turn(h,b=='1'?-1:1);
            z=z+h;
        }
        need(h==Point{1,0});
        int dir=upright(z);
        m=abs(z.first);
        need(360%m==0);
        // Different representatives from passages.py. Take 0 <= x+y < 2m.
        map<Point,vector<int>> buckets;
        for(int t=0;t<p;t++) {
            auto [x,y]=turn(a[t],dir);
            int k=(x+y-rem(x+y,2*m))/(2*m);
            buckets[{x-y,rem(x,m)}].push_back(t-k*p);
        }
        low=buckets.begin()->first.first;
        high=buckets.rbegin()->first.first;
        mask.assign(high+1-low,vector<int>(m));
        for(auto& [key,v]:buckets) {
            sort(v.begin(),v.end());
            int prev=-1;
            for(int t:v) {
                int val=w[rem(t,p)]-'0';
                need(val!=prev,"inconsistent orbit");
                prev=val;
            }
            for(size_t j=1;j<v.size();j++)
                if(w[rem(v[j],p)]=='1')need(v[j]-v[j-1]<=2*p,"startup duration");
            int b=w[rem(v[0],p)]-'0';
            in[key]=b;
            beg+=b;
            end+=1-prev;
            mask[key.first-low][key.second]=int(v.size()%2);
        }
        for(int b=1;b<=m;b++)if(m%b==0) {
            bool good=true;
            map<Point,int> projection;
            for(auto [q,c]:in) {
                Point k{q.first,q.second%b};
                if(!projection.emplace(k,c).second && projection.at(k)!=c)good=false;
            }
            if(!period && good)period=b;
            if(period)need((b%period==0)==good);
        }
        need(period>0 && (p==104 || beg>0));
        cout<<p<<" "<<m<<" "<<period<<" "<<beg<<" "<<end;
        int floor=-1;
        for(int n=1;n<=3;n++) {
            auto r=range(n);
            int f=r.first-n*beg;
            if(floor<0)floor=f;
            need(f==floor,"phase minimum");
            cout<<" "<<f<<" "<<r.second-n*beg;
        }
        cout<<'\n';
    }
    pair<int,int> range(int n) const {
        // Slide a window of n p letters one step at a time. Each occupied
        // cell stores the actual ordered list of its visible visits.
        map<Point,deque<int>> seen;
        int expense=0,lo=1000000,hi=0;
        set<int> prices;
        vector<Point> path;
        Point z{0,0},h{1,0};
        for(int t=0;t<(n+1)*p;t++){
            if(t>=n*p){
                lo=min(lo,expense);hi=max(hi,expense);
                prices.insert(expense);
                auto& q=seen[path[t-n*p]];
                need(!q.empty());
                expense-=q.front();
                q.pop_front();
                if(!q.empty())expense+=q.front();
            }
            auto& q=seen[z];
            int c=word[t%p]-'0';
            if(q.empty())expense+=c;
            else need(q.back()!=c);
            q.push_back(c);
            path.push_back(z);
            h=turn(h,c?-1:1);
            z=z+h;
        }
        need(int(prices.size())==hi-lo+1);
        return {lo,hi};
    }
    int change(int y,int x,Pose a) const {
        int row=a[1]*y+a[2]-low;
        if(row<0 || row>high-low)return 0;
        return mask[row][rem(a[1]*x+a[3],m)];
    }
};
map<int,Layer> bank;
map<int,Placed> actual;
struct Frame {
    int p,dir;
    Point at;
    Pose relative(const Frame& target) const {
        Point v=turn(target.at-at,dir);
        int j=rem(dir-target.dir,4);
        need(j%2==0);
        return {p,j? -1:1,v.first-v.second,rem(v.first,bank.at(p).m)};
    }
};
void apply_row(const vector<int>& v) {
    need(v.size()>=12 && int(v.size())==12+4*v[11]);
    Trace t({{v[0],v[1]},{v[2],v[3]},{v[4],v[5]}},v[6],v[10]);
    vector<Frame> frames;
    for(int j=12;j<int(v.size());j+=4) {
        int a=v[j],b=v[j+1],P=v[j+2],p=v[j+3];
        need(a>=0 && b<=v[6] && p>0 && P>=p && b-a>=2*P && P%p==0);
        string w=t.bits.substr(a,p);
        int k=least(w);
        string canonical=(w+w).substr(k,p);
        if(!bank.count(p))bank.try_emplace(p,canonical);
        const auto& u=bank.at(p);
        need(canonical==u.word);
        if(p==104)need((W+W).find(w)!=string::npos);
        Point drift=t.pos[a+k+p]-t.pos[a+k];
        int dir=upright(drift);
        need(abs(drift.first)==u.m);
        for(int idx=a;idx<b-p;idx++){
            need(t.bits[idx]==t.bits[idx+p] && t.head[idx]==t.head[idx+p]);
            need(t.pos[idx+p]-t.pos[idx]==drift);
        }
        Frame now{p,dir,t.pos[a+k]};
        if(p!=104) {
            Placed history;
            for(auto& f:frames)if(f.p!=104)history.push_back(f.relative(now));
            if(!actual.emplace(p,history).second)need(actual.at(p)==history,"relative placement");
        }
        frames.push_back(now);
    }
    // Replay all the full passages independently from white on a cylinder.
    set<Point> black;
    for(auto& f:frames) {
        const auto& u=bank.at(f.p);
        auto [id,s,a,c]=f.relative(frames.back());
        for(auto [key,col]:u.in){
            int y=s*(key.first-a),r=rem(s*(key.second-c),u.m);
            for(int x=r;x<360;x+=u.m){
                Point z{y,x};
                need(int(black.count(z))==col,"incompatible full passages");
                if(u.mask[key.first-u.low][key.second]) {
                    if(col)black.erase(z);
                    else black.insert(z);
                }
            }
        }
    }
}

struct Test {int row,x,y,val;};
struct Trial {
    int p;
    vector<Test> constraints;
    vector<int> selection;
    Bits target{};
    Trial(int v,int b):p(v){
        auto& u=bank.at(v);
        // Work at period 360 throughout. Each observed residue is
        // compared to its first visible member modulo b.
        for(int row=u.low;row<=u.high;row++)for(int i=0;i<b;i++) {
            int x=-1,color=0;
            for(int j=i;j<360;j+=b){
                auto it=u.in.find({row,j%u.m});
                if(it==u.in.end())continue;
                if(x<0){x=j;color=it->second;}
                else constraints.push_back({row,x,j,color^it->second});
            }
        }
        // A deterministic 192-bit filter. Survivors face every equality.
        int size=int(constraints.size());
        need(size>0);
        for(int i=0;i<192;i++){
            int k=int((uint64_t(i+1)*2654435761ULL+uint64_t(i)*i*11003ULL)%size);
            selection.push_back(k);
            if(constraints[k].val)target[i/64]|=uint64_t(1)<<(i%64);
        }
    }
    bool test(Pose a,Pose b={}) const {
        const auto& q=bank.at(a[0]);
        const Layer* r=b[0]?&bank.at(b[0]):nullptr;
        for(auto [l,x,y,val]:constraints) {
            int d=q.change(l,x,a)^q.change(l,y,a);
            if(r)d^=r->change(l,x,b)^r->change(l,y,b);
            if(d!=val)return false;
        }
        return true;
    }
    template<class Func>
    void enumerate(int src,Func f) const {
        const auto& u=bank.at(src);
        const auto& v=bank.at(p);
        for(int s:{1,-1}){
            // Include one extra shift at each end as the zero effect.
            int low=u.low-max(s*v.low,s*v.high)-1;
            int high=u.high-min(s*v.low,s*v.high)+1;
            for(int a=low;a<=high;a++)for(int c=0;c<u.m;c++){
                Pose r{src,s,a,c};
                Bits out{};
                for(int i=0;i<192;i++){
                    auto t=constraints[selection[i]];
                    int d=u.change(t.row,t.x,r)^u.change(t.row,t.y,r);
                    if(d)out[i/64]|=uint64_t(1)<<(i%64);
                }
                f(r,out);
            }
        }
    }
    vector<Pose> singles(const vector<int>& choices) const {
        vector<Pose> found;
        for(int src:choices)enumerate(src,[&](Pose a,Bits w){
            if(w==target && test(a))found.push_back(a);
        });
        return found;
    }
    vector<Placed> doubles(const vector<int>& left,const vector<int>& right) const {
        map<Bits,vector<Pose>> dictionary;
        vector<Placed> found;
        for(int id:left)enumerate(id,[&](Pose a,Bits w){dictionary[w].push_back(a);});
        for(int id:right)enumerate(id,[&](Pose b,Bits w){
            for(int j=0;j<3;j++)w[j]^=target[j];
            auto x=dictionary.find(w);
            if(x==dictionary.end())return;
            for(auto a:x->second)if(test(a,b))found.push_back({a,b});
        });
        return found;
    }
};

void induction(){
    const int U=1780;
    vector<int> root,first,deep,many,all;
    for(auto& [p,t]:actual){
        auto& v=bank.at(p);
        all.push_back(p);
        if(40%v.period==0)root.push_back(p);
        else if(120%v.period==0)first.push_back(p);
        else deep.push_back(p);
        if(v.m%9==0)many.push_back(p);
        else need(120%v.m==0);
    }
    need(root==vector<int>{U});
    vector<int> next{U},twopass;
    for(int p:first) {
        auto x=Trial(p,40).singles({U});
        if(p==1624){need(x.empty());continue;}
        need(x.size()==1 && x==actual.at(p),"second");
        next.push_back(p);
        if(bank.at(p).m%9==0)twopass.push_back(p);
    }
    need(next.size()==11 && twopass.size()==6);
    need(Trial(1624,40).doubles({U},next)==vector<Placed>{actual.at(1624)});
    vector<int> third=next;
    third.push_back(1624);
    vector<int> last;
    for(int p:deep){
        auto x=Trial(p,120).singles(twopass);
        if(x.empty()){last.push_back(p);continue;}
        need(x.size()==1 && actual.at(p).size()==2 && x[0]==actual.at(p).back(),"third");
        third.push_back(p);
    }
    need(last==vector<int>{1516,5664});
    vector<int> can;
    for(int p:third)if(bank.at(p).m%9==0)can.push_back(p);
    need(can.size()==12);
    for(int p:last){
        Trial s(p,120);
        need(s.singles(can).empty());
        auto d=s.doubles(twopass,can);
        const auto& a=actual.at(p);
        need(a.size()==3 && d==vector<Placed>{{a[1],a[2]}},"fourth");
    }
    for(auto& [p,prior]:actual) {
        cout<<"history "<<p;
        for(auto [id,s,a,c]:prior)cout<<" ("<<id<<","<<s<<","<<a<<","<<c<<")";
        cout<<'\n';
    }
    cout<<"histories "<<root.size()<<" "<<next.size()-1<<" "<<third.size()-next.size()
        <<" "<<last.size()<<'\n';
}

void reference(const vector<Point>& input,int E,int t,int p){
    Trace q(input,E,-1);
    auto w=q.bits.substr(t,p);
    int j=least(w);
    need(w==q.bits.substr(t+p,p));
    bank.try_emplace(p,(w+w).substr(j,p));
}
#ifndef PASSAGES_AS_LIBRARY
int main(int argc,char** argv) {
    try{
        ifstream in(argc>1?argv[1]:"waves.dat");
        need(bool(in),"input");
        cout<<"p m d in out beta1 gamma1 beta2 gamma2 beta3 gamma3\n";
        int rows=0,total=0;
        for(string s;getline(in,s);){
            istringstream row(s);
            vector<int> values;
            for(int x;row>>x;)values.push_back(x);
            if(values.empty())continue;
            apply_row(values);
            ++rows;
            total+=values[6];
        }
        need(rows==31 && total==6839722 && actual.size()==20);
        reference({{-91,-59},{-91,-56},{-88,-59},{-86,-65},{-85,-59},{-84,-64}},19183,14723,116);
        reference({{-399,-372},{-600,-579},{-200,-217}},192508,167037,2752);
        induction();
        cout<<"rows "<<rows<<" entry sum "<<total<<"\nPASS\n";
    }catch(const exception& e){
        cerr<<"Audit failed: "<<e.what()<<'\n';return 1;
    }
}
#endif
