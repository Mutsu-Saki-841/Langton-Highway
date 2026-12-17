// Small stand-alone integration check only. Run from Highway-II.
// It expects the selected roots to have no deferred subregions.
// Arguments: parent dimension, parent index, number of leading roots.
#define main contacts_program_entry
#include "../../all/contact_check.cpp"
#undef main
#include "core.hpp"
#include <chrono>
#include <fstream>

int main(int argc,char** argv) {
    try {
        dim=argc>1 ? std::stoi(argv[1]) : 1;
        group=argc>2 ? std::stoi(argv[2]) : 0;
        int take=argc>3 ? std::stoi(argv[3]) : 3;
        check(argc<=4 && (dim==1 || dim==2) && group>=0 && group<sizes[dim] &&
              0<take && take<=32,"smoke arguments");
        family=dim+2;
        std::ifstream rows("bin/all/d"+std::to_string(dim)+".bin",std::ios::binary);
        rows.seekg(20LL*group);
        std::int16_t raw[10];
        check(bool(rows.read(reinterpret_cast<char*>(raw),sizeof(raw))),"parent input");
        std::stringstream record;
        for(auto x:raw) record<<x<<' ';
        auto* prior_input=std::cin.rdbuf(record.rdbuf());
        Parent p=parse_parent();
        std::cin.rdbuf(prior_input);
        derive_word();
        End e=pair_trace(p);
        classes.partition(p,e,true);
        clear_board();
        auto& selected=classes.root[family];
        if(int(selected.size())>take) selected.resize(take);
        check(!selected.empty(),"empty root list");
        auto start=std::chrono::steady_clock::now();
        highproof::parent(p,e,selected,{});
        double dt=std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count();
        std::cout<<"SMOKE "<<dim<<' '<<group<<' ';
        highproof::report(std::cout);
        std::cout<<" seconds "<<dt<<'\n';
        return 0;
    } catch(const std::exception& ex) {
        std::cerr<<"Rejected smoke input: "<<ex.what()<<'\n';
        return 1;
    }
}

