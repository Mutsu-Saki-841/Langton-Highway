// Full re-evaluation of the direct part of the three-cell argument.
// The pair projection and all U bindings are shared with the second,
// independently written contact verifier. No search generator is linked.
// Compile once per group with -DNEAR_CHECK, -DLINE_CHECK, or -DHIGH_CHECK.
#include <fstream>
#include <limits>
#include <set>
#include <cmath>
#define main contact_only_main
#include "../all/contact_check.cpp"
#undef main
#if (defined(NEAR_CHECK) + defined(LINE_CHECK) + defined(HIGH_CHECK)) != 1
#error "Select one replay target"
#endif
#ifdef NEAR_CHECK
#include "near/core.hpp"
namespace engine = nearproof;
constexpr int firstfamily=0,lastfamily=0;
#elif defined(LINE_CHECK)
#include "lines/core.hpp"
namespace engine = lineproof;
constexpr int firstfamily=1,lastfamily=2;
#else
#include "surface/core.hpp"
namespace engine = highproof;
constexpr int firstfamily=3,lastfamily=4;
#endif
namespace {
void recheck() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);
    std::string format;
    check(bool(std::cin>>format) && format=="REPLAY1","data format");
    const int f=get(), j=get(), last=get();
    check(firstfamily<=f && f<=lastfamily && j>=0 && j<parts[f],"target");
    const int d=dimensions[f];
    check(j<last && last<=sizes[d],"range");
    derive_word();
    int rows=0;
    I total=0;
    for(int i=j;i<last;i+=parts[f]) {
        dim=get(); group=get(); family=f; serial=-1;
        check(dim==d && group==i,"nonconsecutive parent");
        auto requests=get();check(requests>=0,"negative requests");
        Parent p=parse_parent();
        End e=pair_trace(p);
        classes.partition(p,e,true);
        clear_board();
        prior.clear();
        for(int k=0;k<requests;k++){
            review(p,e);
            check(family==f,"extraneous handoff");
        }
        std::map<int,std::vector<Region>> pending;
        for(const auto& it:prior){
            check(it.first.first==f && !it.second.empty(),"incomplete U binding");
            pending.emplace(it.first.second,it.second);
        }
        engine::parent(p,e,classes.root[f],pending);
        total+=e.n;++rows;
    }
    check(get()==-1,"missing end marker");
    check(!(std::cin>>format)&&std::cin.eof(),"trailing bytes");
    const auto& a=stats[f][j];
    check(rows==a.rows && total==a.pre,"row count");
    std::cout<<"DIRECT "<<f<<" "<<j<<" ";
    engine::report(std::cout);
    std::cout<<"\n";
    for(auto& s:handoff)std::cout<<s<<'\n';
    std::cout<<"A "<<f<<' '<<j<<' '<<a.rows<<' '<<a.pre<<' '
             <<a.outside<<' '<<a.slab<<' '<<a.far<<'\n';
    std::cout<<"OK "<<rows<<' '<<total<<' '<<handoff.size()
             <<' '<<contact_steps<<' '<<max_contact<<'\n';
    std::cout.flush();check(bool(std::cout),"output");
}
}
int main(){
    try{recheck();return 0;}
    catch(const std::exception& e){
        std::cerr<<"Rejected d="<<dim<<" group="<<group<<" family="<<family
                 <<" U#="<<serial<<" ("<<e.what()<<")\n";
        return 1;
    }
}
