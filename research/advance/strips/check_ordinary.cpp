// Stronger interior-period certificate for the ordinary square branches.
// C++17, one worker. Build and data preparation are in STANDARD.md.
#define main prior_audit_main
#include "../../audit/check.cpp"
#undef main

namespace interior {
constexpr int Window=20, Margin=124, Width=400;
constexpr uint32_t Mask=(1u<<Window)-1;
struct Check {
    Empty blank;
    Replay ant;
    vector<int> phases;
    vector<Byte> suffix;
    vector<array<uint16_t,Width>> blank_count;
    vector<int> blank_heading;
    array<int,Width> chosen{};
    array<int,7> roots{};
    array<int,7> failed{};
    int examples=0;
    int clean_fail=0;
    int least_initial=Bound;
    int branch_low=Bound;
    struct Match{int first,last,length;};
    vector<Match> long_matches;
    struct Witness{int length=Bound,m=0,x=0,y=0,e=0,count=0;};
    array<Witness,7> minima{};
    int total=0;
    int minCuts=Width;
    i64 visited=0;
    Check():ant(blank),phases(1<<Window,-1),suffix(1<<19,0) {
        for(int i=0;i<Period;++i) {
            int w=0;
            for(int k=0;k<Window;++k)w=w*2+blank.word[(i+k)%Period];
            require(phases[w]<0,"W phase uniqueness");
            phases[w]=i;
        }
        for(int r=5;r<=19;++r)for(int i=0;i<Period;++i) {
            int w=0;
            for(int k=0;k<r;++k)w=w*2+blank.word[(i+k)%Period];
            for(size_t j=w;j<suffix.size();j+=1u<<r)suffix[j]=Byte(r);
        }
        for(int t=0;t<Onset+Margin;++t)require(height(blank.path[t])<22,"early height");
        require(height(blank.path[Onset])==5 && blank.pat[3].delta==Point{-2,-2},
                "blank origin");
        array<uint16_t,Width> tally{};
        int d=0;
        blank_count.reserve(blank.path.size());
        for(int t=0;t<int(blank.path.size());++t){
            blank_count.push_back(tally);blank_heading.push_back(d);
            int h=height(blank.path[t]);
            if(unsigned(h)<Width)++tally[h];
            d=(d+1+2*blank.bits[t])&3;
        }
    }
    int locate(const Answer& a,int H,int p) {
        // Up to t0 all reads follow the blank path. Its early 124 centers
        // are below the lowest cut, and then every whole centered token
        // before t0 is periodic.
        const int t0=min(a.E,ant.hit);
        require(t0>=Onset+2*Margin+1,"unexpectedly early contact");
        int h=height(blank.path[t0]),d=blank_heading[t0];
        int last=(t0-Window-Onset)%104,len=t0-Onset;
        int start_height=5;
        long_matches.clear();
        uint32_t reg=0;
        array<int,256> ring{};
        for(int t=t0-Window;t<t0;++t)reg=2*reg+blank.bits[t];
        for(int t=t0-Margin;t<t0;++t)ring[t&255]=height(blank.path[t]);
        auto count=blank_count[t0];
        array<int,Width> bad{};
        int until=a.E+2*Margin;
        for(int t=t0;t<until;++t) {
            ring[t&255]=h;
            if(t<a.E && unsigned(h)<Width && !++count[h])
                throw runtime_error("height counter overflow");
            int bit=t<a.E?ant.read(t):blank.word[(t-a.S+Period)%Period];
            reg=(2*reg+bit)&Mask;
            int ph=phases[reg];
            bool extends=ph>=0 && len && ph==(last==103?0:last+1);
            if(!extends && len>=2*Margin+1)
                long_matches.push_back({start_height,ring[(t-1)&255],len});
            if(ph<0)len=0;
            else if(extends)++len;
            else {len=Window;start_height=ring[(t-Window+1)&255];}
            last=ph;
            if(len<2*Margin+1) {
                int at=ring[(t-Margin)&255];
                if(unsigned(at)<Width)bad[at]=1;
            }
            d=(d+1+2*bit)&3;
            h+=d<2?-1:1;
        }
        visited+=until-t0;
        int found=0,howmany=0;
        for(int c=22;c+4<=H;++c) {
            if(bad[c]||bad[c+1]||bad[c+2]||bad[c+3])continue;
            if(count[c]+count[c+1]+count[c+2]+count[c+3]!=104*p)
                throw runtime_error("unexpected clean strip mass");
            if(!found)found=c;
            ++howmany;
        }
        if(found) {
            minCuts=min(minCuts,howmany);
            int crossings=0;
            for(auto a:long_matches)
                if(min(a.first,a.last)<found && max(a.first,a.last)>=found+4){
                    ++crossings;
                    branch_low=min(branch_low,a.length);
                }
            require(crossings==p && branch_low>=352,"transition count");
        }
        return found;
    }
    struct Profile {
        vector<int> lengths;
        array<int,20> short_counts{};
    };
    Profile inspect(const Answer& a) {
        Profile out;
        uint32_t reg=0;
        int last=-1,begin=0;
        for(int t=0;t<a.E+19;++t){
            reg=(2*reg+ant.read(t))&Mask;
            int longest=min(t+1,int(suffix[reg&((1u<<19)-1)]));
            for(int r=5;r<=19;++r)
                out.short_counts[r]+=(t+1>=r && t+1-r<a.E && longest<r);
            int ph=t<19?-1:phases[reg];
            if(last>=0 && ph!=(last+1)%Period)out.lengths.push_back(t-begin);
            if(ph>=0 && (last<0 || ph!=(last+1)%Period))begin=t-19;
            last=ph;
        }
        if(last>=0)out.lengths.push_back(a.E+19-begin);
        require(out.short_counts[10]==a.D,"short profile");
        return out;
    }
    bool compare_early(const vector<Point>& shape,Point b,const Answer& a,int p){
        auto start=inspect(a);
        vector<int> slopes;
        int low=Bound;
        for(int n=1;n<=3;++n){
            auto nxt=ant.run(shape,b-Point{2*n,2*n});
            require(nxt.E==a.E+104*n*p,"onset increment");
            auto q=inspect(nxt);
            if(start.short_counts!=q.short_counts || start.lengths.size()!=q.lengths.size())return false;
            int howmany=0;
            for(size_t i=0;i<q.lengths.size();++i){
                int delta=q.lengths[i]-start.lengths[i];
                if(n==1)slopes.push_back(delta);
                if(delta!=n*slopes[i] || (delta && delta!=104*n))return false;
                if(delta){++howmany;low=min(low,start.lengths[i]);}
            }
            if(howmany!=p)return false;
        }
        least_initial=min(least_initial,low);
        branch_low=low;
        return true;
    }
    void test(const array<int,14>& row) {
        auto [m,x,y,e,s,D,dx,dy,cut,delay,extra,cross,mass,k]=row;
        if(extra)return;
        int p=delay/104;
        require(k==1 && p>=1 && p<=6 && p*104==delay,"branch format");
        vector<Point> shape;
        int H=Width;
        for(int i=0;i<16;++i)if(m>>i&1) {
            shape.push_back({i%4,i/4});
            H=min(H,-x-y-i%4-i/4);
        }
        require(!shape.empty()&&H>=256&&H<Width,"anchor separation");
        auto a=ant.run(shape,{x,y});
        require(ant.hit>=Onset && e>Onset && a.E==e && a.S==s && a.D==D
                && a.delta==Point{dx,dy},"census profile");
        branch_low=Bound;
        int c=locate(a,H,p);
        ++total;++roots[p];
        if(c)++chosen[c];
        else if((++clean_fail,compare_early(shape,{x,y},a,p)))++failed[p];
        else {
            if(examples++<16)cout<<"failed "<<m<<" "<<x<<" "<<y<<" E "<<e
                                 <<" cut "<<cut<<" p "<<p<<"\n";
            return;
        }
        auto& w=minima[p];
        if(branch_low<w.length)w={branch_low,m,x,y,e,1};
        else if(branch_low==w.length)++w.count;
    }
    void summary() {
        cout<<"total "<<total<<", centers scanned "<<visited<<", moves "<<ant.updates
            <<", minimum clean choices "<<minCuts<<'\n';
        cout<<"fallback "<<clean_fail<<" unresolved "<<examples<<" minimum length on fallback "<<least_initial<<'\n';
        for(int p=1;p<=6;++p)cout<<"p="<<p<<" roots="<<roots[p]<<" fallback="<<failed[p]<<'\n';
        for(int p=1;p<=6;++p)if(roots[p]){
            auto w=minima[p];
            cout<<"p="<<p<<" minimum="<<w.length<<" count="<<w.count
                <<" witness="<<w.m<<","<<w.x<<","<<w.y<<","<<w.e<<'\n';
        }
        cout<<"first cuts";
        for(int i=0;i<Width;++i)if(chosen[i])cout<<" "<<i<<":"<<chosen[i];
        cout<<'\n';
    }
};
}
int main(int argc,char** argv) {
    try {
#ifdef _WIN32
        require(SetPriorityClass(GetCurrentProcess(),BELOW_NORMAL_PRIORITY_CLASS)!=0,"priority");
#endif
        require(argc==2 || argc==3,"usage: check_ordinary branches.csv [step]");
        int stride=argc==3?stoi(argv[2]):1;
        require(stride>0,"stride");
        interior::Check run;
        int i=0;
        auto start=Clock::now();
        csv(argv[1],"mask,bx,by,E,S,D,dx,dy,c,delay,extra,cross,all,k",[&](const string& row){
            if(i++%stride==0)run.test(small<14>(row));
            if(i%250000==0 && stride==1)
                cerr<<i<<" rows in "<<chrono::duration<double>(Clock::now()-start).count()<<" s\n";
        });
        run.summary();
        cerr<<"elapsed "<<chrono::duration<double>(Clock::now()-start).count()<<" s\n";
        if(stride==1)require(i==1832969 && run.total==1832942,"number of rows");
        require(run.examples==0,"uncertified root");
    }catch(const exception& e){cerr<<"ERROR "<<e.what()<<'\n';return 1;}
}

