// Independent post-merge check for the three new menus.
// Only the proven comparison tests and search index come from coverage.
#include <coverage.inc>
#include <sstream>
struct Slots {
    vector<array<vector<int>,22>> bins;
    bool price_equal;
    Stats s,u;
    int exposed=0;
    explicit Slots(bool z):price_equal(z){bins.resize(8631);}
    int category(const Item& q){return q.p<0?q.r-5:15+q.p;}
    // Preserve the genuine placement in the equality lookup. Replace the ID
    // only for parsing the score with the square-specific reader.
    void parse(Item& q,string& row,int group){
        int count=row.front()=='C'?2:4;size_t start=0;
        for(int j=0;j<count;j++){
            start=row.find(',',start);
            require(start!=string::npos,"key");++start;
        }
        size_t end=row.find(',',start);
        require(end!=string::npos,"key end");
        int id=stoi(row.substr(start,end-start));
        if(group>=0){require(0<id&&id<65536,"raw id");id+=group*65536;}
        int m=id%65536,g=id>>16;
        const int width[]={4,1,12,2,6,3,5},height[]={4,12,1,6,2,5,3};
        require(m>0&&0<=g&&g<7,"group");
        int w=width[g];bool bottom=false,left=false;
        for(int j=0;j<16;j++)if((m>>j)&1){
            require(j/w<height[g],"shape bounds");
            left=left||j%w==0;bottom=bottom||j<w;
        }
        require(left&&bottom,"normalization");
        row.replace(start,end-start,"1");
        q.parse(row);
        row.replace(start,1,to_string(id));
    }
    void load(istream& in){
        Item q;string row;lineno=0;
        while(getline(in,row)){
            ++lineno;
            if(!row.empty()&&row.back()==13)row.pop_back();
            require(!row.empty(),"empty");
            if(row[0]!='S'&&row[0]!='C')continue;
            parse(q,row,-1);
            require(q.f<=8630&&(menu.empty()||menu.back().f<=q.f),"cost");
            int k=int(menu.size());
            require(exact.emplace(row,k).second,"duplicate");
            menu.push_back(q);found.push_back(0);
            if(price_equal)bins[q.f][category(q)].push_back(k);
            else if(q.p>=0)index_by_p[q.p].leaf.push_back(k);
        }
        require(in.eof()&&!menu.empty(),"menu");
        if(!price_equal){
            slot.resize(menu.size());for(auto& t:index_by_p){t.prepare(slot);t.clear();}
            for(auto& a:short_best)a.fill(-1);
        }
    }
    void check(string row,int group,Item& q){
        parse(q,row,group);require(q.f<=8630,"input cost");
        int id=-1;
        Stats st;st.records=1;
        auto hit=exact.find(row);
        if(hit!=exact.end()){id=hit->second;found[id]++;st.same=1;}
        else if(price_equal){
            for(int j:bins[q.f][category(q)]){
                if(menu[j].rho<=q.rho&&valid(j,q,st)){id=j;break;}
            }
        }else{
            while(exposed<int(menu.size())&&menu[exposed].f<=q.f)activate(exposed++);
            if(q.p<0)id=short_best[q.r-5][q.rho];
            else{
                const auto& tree=index_by_p[q.p];
                id=tree.find(q,st,1,0,tree.size);
            }
        }
        if(id<0){cerr<<row<<'\n';require(false,"uncovered");}
        const auto& z=menu[id];
        require(!price_equal||z.f==q.f,"different price");
        Stats tmp;
        require(valid(id,q,tmp),"dominance test");replay(z,q);
        st.cheaper=z.f<q.f;st.nearer=z.rho<q.rho;
        st.both=st.cheaper&&st.nearer;
        st.checks=tmp.checks;st.probes=tmp.probes;st.mobile=tmp.mobile;
        st.positive=tmp.positive;st.asymmetric=tmp.asymmetric;st.onsets=tmp.onsets;
        if(q.p<0)s.add(st);else u.add(st);
    }
    void unit(fs::path file,int group,bool blank=false){
        where=file.string();lineno=0;
        ifstream in(file);require(bool(in),"file");
        if(!price_equal){
            for(auto& a:short_best)a.fill(-1);
            for(auto& t:index_by_p)t.clear();
            exposed=0;
        }
        Item q;string row;int prev=-1;bool done=false;
        while(getline(in,row)){
            ++lineno;
            require(!row.empty()&&!done,"raw line");
            if(row.back()==13)row.pop_back();
            if(row[0]=='T'){done=true;continue;}
            if(row[0]!='S'&&row[0]!='C')continue;
            check(row,group,q);
            require(blank||prev<=q.f,"unit order");prev=q.f;
        }
        require(in.eof()&&done!=blank&&prev>=0,"unit trailer");
    }
    void report(){
        require(*min_element(found.begin(),found.end())==1&&*max_element(found.begin(),found.end())==1,
                "each selected placement needs one source");
        cout<<"kind,rows,identical,cheaper,nearer,both,curves,static,mobile,positive,asymmetric,onset\n";
        s.print("short");u.print("long");
        cout<<"PASS retained "<<found.size()<<'\n';
    }
};
int main(int argc,char** argv){
    ios::sync_with_stdio(false);
    require(argc==4,"cover square|extra|ceiling source_dir blank_file < menu_file");
    string mode=argv[1];fs::path path=argv[2];
    require(mode=="square"||mode=="extra"||mode=="ceiling","mode");
    Slots check(mode!="ceiling");
    check.load(cin);
    if(mode=="square"){
        for(int i=0;i<=16;i++)check.unit(path/(i==16?"rays.csv":to_string(i)+".csv"),0);
        check.unit(argv[3],0,true);
        require(check.s.records==3544157+15&&check.u.records==2452432+1,"square inputs");
    }else{
        int j=0;
        for(string g:{"1x12","12x1","2x6","6x2","3x5","5x3"}){
            ++j;
            for(string t:{"n","r"})check.unit(path/(t+g+".csv"),j);
        }
    }
    check.report();
}
