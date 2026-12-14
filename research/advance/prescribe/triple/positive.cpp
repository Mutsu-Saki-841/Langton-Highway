// Positive certificates for the part above the small rectangle.
// Each input line: mass, coordinates, number of claims, pairs (width,total).
// Width 201 is a code for all widths at least 201. The checker requires
// earliest entry, exact tail-ray agreement and no long match in this case.
#define main rectangle_main
#include "../grid.cpp"
#undef main
#include <sstream>
#include <set>
int main(int argc,char**argv)try{
#ifdef _WIN32
 SetPriorityClass(GetCurrentProcess(),BELOW_NORMAL_PRIORITY_CLASS);
#endif
 need(argc==4,"usage: positive input jobs output");
 ifstream src(argv[1]);
 int jobs=stoi(argv[2]);need(bool(src)&&jobs>=1&&jobs<=48,"input");
 vector<vector<pair<int,int>>> claims;
 string s;
 set<pair<int,int>> keys;
 while(getline(src,s)){
    istringstream f(s);
    Entry a{};
    need(bool(f>>a.count)&&1<=a.count&&a.count<=3,"mass");
    for(int j=0;j<a.count;j++){
       int x,y;need(bool(f>>x>>y),"site");
       a.p[j]=site(x,y);
    }
    int n;need(bool(f>>n)&&n>0&&n<=191,"claim count");
    claims.emplace_back();
    for(int j=0;j<n;j++){
       int r,t;need(bool(f>>r>>t)&&11<=r&&r<=201&&t>=stop(r),"case");
       need(keys.emplace(r,t).second,"repeated claim");
       claims.back().emplace_back(r,t);
    }
    f>>ws;need(f.eof(),"extra data");
    seeds.push_back(a);
 }
 need(src.eof()&&!seeds.empty(),"input read");
 prepare();
 vector<thread> pool;
 for(int j=0;j<jobs;j++)pool.emplace_back(worker);
 for(auto&t:pool)t.join();
 need(!failure,"failed physical replay");
 ofstream out(argv[3],ios::binary);
 int64_t sum=0;
 int nr[4]{},cost[4]{},bound[2]{};
 for(int i=0;i<int(seeds.size());i++){
   auto &a=seeds[i];sum+=a.steps;
   ++nr[a.count];
   for(auto [r,t]:claims[i]){
      if(a.v[r]!=t){
         cerr<<"seed "<<i<<" width "<<r<<" expected "<<t<<" actual "<<a.v[r]<<"\n";
         throw runtime_error("claim");
      }
      ++cost[a.count];++bound[r==last];
   }
   out<<a.E<<" "<<a.phase<<" "<<a.longest<<" "<<a.count;
   for(int j=0;j<a.count;j++)out<<" "<<X(a.p[j])<<" "<<Y(a.p[j]);
   out<<" "<<claims[i].size();
   for(auto [r,t]:claims[i])out<<" "<<r<<" "<<t;
   out<<"\n";
 }
 out.close();need(bool(out),"output");
 cout<<"seeds "<<seeds.size()<<" steps "<<sum<<" claims "<<keys.size()<<"\n";
 for(int m=1;m<=3;m++)cout<<"mass "<<m<<" seeds "<<nr[m]<<" claims "<<cost[m]<<"\n";
 cout<<"individual widths "<<bound[0]<<" uniform from 201 "<<bound[1]<<"\nPASS\n";
 return 0;
}catch(const exception&e){cerr<<e.what()<<"\n";return 2;}
