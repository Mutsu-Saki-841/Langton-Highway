// Edges at time k take p[k-1] to p[k].  Keep occurrences distinct.
struct Half{int k,other,side;};
struct LoopData {
    std::vector<Half> cuts;
    int n9=0,other=0,count=0;
    unsigned long long h=0;
    void cross(int k,int side,int other){
        cuts.push_back({k,other,side});
    }
    void finish(int exposure,int units){
        std::vector<int> seq[2];int last=-1;
        for(auto x:cuts){
            need(last<x.k&&int(seq[x.side].size())==x.other,"edge order");
            seq[x.side].push_back(int(seq[0].size()+seq[1].size()));last=x.k;
        }
        need(seq[0].size()==seq[1].size()&&!seq[0].empty(),"counts");
        int n=int(seq[0].size());
        std::vector<char> used(n);
        int total=0;
        for(int l=0;l<n;l++)if(!used[l]){
            int j=l,offset=0;
            std::string u;
            do{
                need(0<=j&&j<n&&!used[j],"boundary permutation");used[j]=1;
                auto entry=cuts[2*j];auto exit=cuts[2*j+1];
                need(entry.k<exit.k,"empty piece");
                u.append(word+entry.k,exit.k-entry.k);
                int mate=seq[1-exit.side][exit.other];
                need(mate%2==0,"wrong direction");
                j=mate/2;
                offset+=exit.side?1:-1;
            }while(j!=l);
            int len=int(u.size());total+=len;
            need(std::abs(offset)==1&&len>0,"winding");
            bool standard=(len==104*units);
            if(standard){
                static auto ww=std::string(W)+W;
                standard=ww.find(u.data(),0,104)!=std::string::npos;
                for(int i=104;i<len&&standard;i++)if(u[i]!=u[i-104])standard=false;
            }
            if(!standard){
                int v=0,hits=0;
                for(int i=0;i<len+8;i++){
                    v=(v*2+(u[i%len]-'0'))&511;
                    if(i>=8&&!factors[v])++hits;
                }
                n9+=hits;other+=len;
                h=h*1000003u+len;
                for(char y:u)h=h*1000003u+y;
            }
            ++count;
        }
        need(total==exposure,"visits");
    }
};
