// Check that the truncated initial W periods cannot cause a false
// rejection in the second-visit corner test. This is a span calculation
// on the old templates, not a repetition of the extension search.
#include <iostream>
#include <string>
#include <algorithm>
#include <stdexcept>

using std::string;
const string W="10110000110110000110000110100001011110000100100001111010000100001111010000101100111100110000110010110110";
void check(bool b){if(!b) throw std::logic_error("extent check failed");}

struct State{
    int d=0,f=0,h=0;
    void step(char c){
        check(c=='0'||c=='1');
        h=(h+(c=='1'?-1:1)+4)%4;
        d+=(h==0||h==1)?1:-1;
        f+=(h==0||h==3)?1:-1;
    }
};
struct Bound {
    int low=0,high=0;
    void add(int x){
        low=std::min(low,x);
        high=std::max(high,x);
    }
};
int main(int argc,char** argv){
    std::ios_base::sync_with_stdio(false); std::cin.tie(nullptr);
    check(argc==2);
    int cap=std::stoi(argv[1]);
    check(13<=cap&&cap<=22);
    State net[4];
    Bound D[4],F[4];
    for(int h=0;h<4;h++){
        State p{0,0,h};
        for(auto c:W){
            D[h].add(p.d);
            F[h].add(p.f);
            p.step(c);
        }
        check(p.h==h);
        net[h]=p;
        std::cout<<"arm "<<h<<" drift "<<p.d<<' '<<p.f<<" d "<<D[h].low<<' '<<D[h].high
                 <<" f "<<F[h].low<<' '<<F[h].high<<'\n';
    }
    check(net[0].f==4&&net[0].d==0&&F[0].low==0&&F[0].high==10);
    for(int a:{-12,12}){
        check(a>0 ? a+D[0].low>D[0].high : a+D[0].high<D[0].low);
        // a here denotes base_d+tail.d+4.
        check(a>0 ? a-4+D[2].low>D[0].high : a-4+D[2].high<D[0].low);
    }
    long long num[23]{};
    int maxspan[23]{},q,H,h,rows=0,expected;
    string body;
    while(std::cin>>q && q){
        check(13<=q&&q<=cap&&bool(std::cin>>H>>h>>body));
        check(0<=H&&H<4&&1<=h&&h<=3);
        int G=(H+h)%4;
        check(H!=2&&G!=0);
        State p{0,0,H};
        Bound range;
        auto arm=[&](int start,int k,bool incoming){
            int jump=net[k].f;
            check(incoming?jump>=0:jump<=0);
            int off=incoming?start-jump:start;
            if(jump==0)range.add(off+F[k].low);
            range.add(off+F[k].high);
        };
        arm(0,H,true);
        for(auto c:body){ range.add(p.f);p.step(c); }
        check(p.h==G);
        arm(p.f,G,false);
        maxspan[q]=std::max(maxspan[q],range.high-range.low);
        num[q]++;rows++;
    }
    check(q==0&&bool(std::cin>>expected)&&expected==rows&&!(std::cin>>body));
    int margin=100;
    std::cout<<"cost count span probe-min guaranteed-min margin-over-minus58\n";
    for(int i=13;i<=cap;i++){
        // From the corresponding corner_replay 'min-f incl zero' row.
        int p=-2*std::max(0,cap-i-3);
        std::cout<<i<<' '<<num[i]<<' '<<maxspan[i]<<' '<<p<<' '
                 <<p-maxspan[i]<<' '<<58+p-maxspan[i]<<'\n';
        margin=std::min(margin,58+p-maxspan[i]);
    }
    std::cout<<rows<<" templates, minimum margin "<<margin<<std::endl;
    check(margin>0);
}
