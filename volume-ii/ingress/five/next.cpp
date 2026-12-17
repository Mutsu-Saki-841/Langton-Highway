// Fourth contact plans for a northward record. No calls to the fifth
// contact solvers. File format per row: two variable sites, two gaps,
// two pinned sites, all signed little-endian 16-bit Cartesian coordinates.
#ifndef GRID
#define GRID 4097
#endif
#include "../../triples/all/common.h"
#include <string>
#include <string_view>
#include <set>
using namespace ant;
struct Row{
    int site[4],dim;
    Gap gap[2];
    Row child(int j) const {
        Row u=*this; u.dim--; u.gap[j]=u.gap[u.dim]; return u;
    }
    void advance(int j){
        Gap& g=gap[j];
        for(int i=0;i<2;i++)if(g.m>>i&1){
            int& p=site[i+2];
            need(inside(p,8),"translation bounds");
            p+=inc(g.a);
        }
    }
    bool west_possible()const{
        for(int i=0;i<2;i++){
            bool ok=Y(site[i+2])<0;
            for(int j=0;j<dim;j++)if((gap[j].m>>i&1)&&inc(gap[j].a)<0)ok=true;
            if(!ok)return false;
        }
        return true;
    }
};
static bool valid[1<<21];
static unsigned token;
static int historyDepth=160, ceiling=50;
static U origin[3],written[3],tries[3],back_nodes,discarded,rejected,scans,unresolved,overflow,steps,pre;
static int max_depth[3],longest,small[2];
static FILE* output[3];
static signed char prior[COUNT];

// A zero prior means unconstrained, 1 white, 2 black.
// Undo the step into z without ever going north of the open boundary.
static bool precedes(int z,int heading,int n){
    if(!n)return true;
    ++back_nodes;
    int v=z-move[heading];
    if(v>=O-R)return false;
    int was=prior[v];
    for(int b=0;b<=1;b++)if(!was||was==2-b){
        prior[v]=1+b;
        bool ok=precedes(v,(heading+3+2*b)&3,n-1);
        prior[v]=was;
        if(ok)return true;
    }
    return false;
}

struct Trace{
    int z[HIGH+1],n,ax,B,last;
    int fresh[HIGH+1],nf;
    unsigned char ink[COUNT];
    std::vector<int> marks;
    void run(const Row& s,int len,bool check_marks){
        for(int k=0;k<len;k++){
            need(inside(s.site[k],1)&&!ink[s.site[k]],"initial overlap");
            ink[s.site[k]]=1;
        }
        int h=0,match=-1,first=-1,hi=0,read=0;
        unsigned key=0,sub=0;
        z[0]=O;n=0;nf=0;last=-1;marks.clear();
        while(true){
            int i=n,v=z[i];
            need(i<HIGH&&inside(v,2),"track guard");
            int u=ink[v],b=u&1;
            if(u<2)fresh[nf++]=i;
            if(u==1){
                need(read<len&&s.site[read]==v,"contact order");
                if(++read==len)last=i;
            }
            ink[v]=(u^1)|2;
            h=(h+1+2*b)&3;
            z[++n]=v+move[h];key=2*key+b;
            if(check_marks){
                sub=key&((1u<<21)-1);
                if(i>=20&&!valid[sub])marks.push_back(z[i-18]);
            }
            if(n>=104&&key==token&&read==len){
                bool exact=true;
                // Recover the turn from incoming/outgoing steps.
                for(int j=n-104;j<n;j++){
                    int a=j?z[j]-z[j-1]:WID;
                    int d=z[j+1]-z[j];
                    int bit=((a<0)!=(d<0))^(j&1);
                    if(bit!=W[j-n+104]-'0'){exact=false;break;}
                }
                if(!exact)continue;
                ax=axis[h];
                if(match!=n-104){
                    first=n-104;hi=0;
                    for(int j=0;j<first;j++)hi=std::max(hi,proj(z[j],ax));
                    for(int j=0;j<len;j++)hi=std::max(hi,proj(s.site[j],ax));
                }
                match=n;
                if(n-first>=312&&proj(z[n-104],ax)>hi){
                    B=proj(z[n],ax);
                    // Simulate the following literal period for the far list.
                    for(int j=0;j<104;j++){
                        int y=z[n];
                        need(inside(y,2)&&n<HIGH,"fourth period guard");
                        int val=ink[y],colour=val&1;
                        need(W[j]-'0'==colour,"white extension");
                        if(val<2)fresh[nf++]=n;
                        ink[y]=(val^1)|2;h=(h+1+2*colour)&3;
                        z[++n]=y+move[h];
                    }
                    need(proj(z[n],ax)==B+4,"incorrect stride");
                    break;
                }
            }
        }
        for(int i=0;i<nf;i++)ink[z[fresh[i]]]=0;
        need(read==len&&last>=0,"missing contact");
    }
    // The last extension adds only legal windows so no marks were lost.
    int cut(int a,int m,const Row& s,int len) const{
        int low=11,high=2*R;
        for(int i=0;i<len;i++){
            int k=proj(s.site[i],a);
            if(i>=2 && (m>>(i-2)&1))high=std::min(high,k-14);
            else low=std::max(low,k+11);
        }
        int c=low;
        while(c<=high){
            int old=c;
            for(int v:marks){
                int k=proj(v,a);
                if(k>c-11&&k<c+14)c=k+11;
                if(c>high)return 0;
            }
            if(c==old)return c;
        }
        return 0;
    }
};
static Trace triple,quad;
void emit(const Row& s){
    int16_t out[14]{};
    for(int i=0;i<4;i++){
        int p=s.site[i],pos=i<2?10+2*i:2*(i-2);
        out[pos]=X(p);out[pos+1]=Y(p);
    }
    for(int i=0;i<s.dim;i++){
        int k=4+3*i;Gap g=s.gap[i];
        out[k]=g.a;out[k+1]=g.m;out[k+2]=g.c;
        need(g.c>=11&&g.c<32000,"cut");
    }
    if(s.dim==2&&s.gap[0].a==s.gap[1].a)
        need(s.gap[0].m!=s.gap[1].m&&((s.gap[0].m&s.gap[1].m)!=0),"nested cuts");
    if(output[s.dim])need(std::fwrite(out,sizeof(out),1,output[s.dim])==1,"output");
    written[s.dim]++;
}
void refine(Row s){
    for(int n=0;;n++){
        tries[s.dim]++;
        if(!s.west_possible()){discarded++;return;}
        if(!s.dim){emit(s);return;}
        quad.run(s,4,true);scans++;steps+=quad.n;
        longest=std::max(longest,quad.n);
        int j=0;
        for(;j<s.dim;j++){
            auto& g=s.gap[j];
            g.c=quad.cut(g.a,g.m,s,4);
            if(!g.c)break;
        }
        if(j==s.dim){max_depth[j]=std::max(max_depth[j],n);emit(s);return;}
        if(n>=ceiling){
            if(unresolved++<40){
                std::printf("X %d %d %d %d",group,n,j,s.dim);
                for(int p:s.site)std::printf(" %d %d",X(p),Y(p));
                for(int i=0;i<s.dim;i++)std::printf(" %d %d",s.gap[i].a,s.gap[i].m);
                std::printf(" %d\n",quad.n);
            }
            return;
        }
        refine(s.child(j));
        s.advance(j);
    }
}

void process(const int16_t *raw,int dim){
    Row s{};
    s.site[0]=point(raw[7],raw[8]);s.site[1]=point(raw[0],raw[1]);
    s.site[2]=point(raw[2],raw[3]);
    s.dim=dim;
    triple.run(s,3,true);pre+=triple.n;
    Gap g={raw[4],1,raw[6]};
    if(dim){
        need(raw[5]==2&&g.c==triple.cut(g.a,1,s,3),"third clearance");
    }
    int far=0,band=0;
    for(int v=0;v<triple.nf;v++){
        int t=triple.fresh[v],z=triple.z[t];
        bool outer=proj(z,triple.ax)>=triple.B;
        bool use=t>triple.last&&proj(z,triple.ax)<triple.B+4;
        if(outer&&use)++far;
        if(!dim&&z<O-R&&use){
            prior[z]=outer?0:2;
            if(!precedes(O,0,historyDepth)){use=false;++rejected;}
        }
        if(!dim)prior[z]=1+(z==s.site[0]||z==s.site[1]||z==s.site[2]);
        if(!use)continue;
        Row r=s;r.site[3]=z;
        if(dim){
            int h=proj(z,g.a)-g.c;
            if(h>=0&&h<4){
                need(!outer,"two frontier strips");
                band++;r.gap[0]={g.a,3,0};r.gap[1]={g.a,1,0};r.dim=2;
            }else r.gap[0]={g.a,1+(h>=4?2:0),0};
        }
        if(outer)r.gap[r.dim++]={triple.ax,2,0};
        origin[r.dim]++;refine(r);
    }
    if(!dim)for(int i=0;i<triple.nf;i++)prior[triple.z[triple.fresh[i]]]=0;
    need(far==22,"terminal contacts");
    small[dim]++;
    if(dim&&band==0)++overflow;
}
int main(int argc,char**argv){
    if(argc!=7)return 2;
    // Usage: next folder history cap first stop list-mode(0,1,2=both)
    std::string root=argv[1];historyDepth=std::atoi(argv[2]);ceiling=std::atoi(argv[3]);
    int a=std::atoi(argv[4]),b=std::atoi(argv[5]),mode=std::atoi(argv[6]);
    need(historyDepth>=1&&historyDepth<500&&ceiling>=0&&a>=0&&b>=a,"arguments");
    for(int i=0;i<104;i++){
        unsigned u=0;for(int j=0;j<21;j++)u=2*u+W[(i+j)%104]-'0'; valid[u]=true;
    }
    for(int i=72;i<104;i++)token=2*token+W[i]-'0';
    for(int d=0;d<3;d++){
        output[d]=std::fopen((root+"/d"+std::to_string(d)+".tmp").c_str(),"wb");
        need(output[d],"output path");
    }
    for(int d=0;d<2;d++)if(mode==2||mode==d){
        FILE* f=std::fopen((root+"/third"+std::to_string(d)+".bin").c_str(),"rb");
        need(f,"open");
        int16_t row[10];
        group=0;
        while(std::fread(row,sizeof(row),1,f)==1){
            if(group>=a&&group<b)process(row,d);
            group++;
        }
        need(std::feof(f),"end input");
        std::fclose(f);
    }
    for(int d=0;d<3;d++){
        need(std::fclose(output[d])==0,"close");
        std::printf("dim %d initial %llu calls %llu saved %llu increment %d\n",d,origin[d],tries[d],written[d],max_depth[d]);
    }
    std::printf("groups %d %d no-crossing %llu prior %llu work %llu attempts %llu max %d reverse %llu excluded %llu skipped %llu unresolved %llu\n",
        small[0],small[1],overflow,pre,steps,scans,longest,back_nodes,rejected,discarded,unresolved);
    return unresolved?3:0;
}
