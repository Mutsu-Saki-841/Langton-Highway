// Additional candidates for the exact radius problem.  Called only on
// records omitted by the inverse-spectrum inventory. s is the certificate
// slope in units of 1/4 time step per unit of Chebyshev radius.
namespace smallbox {
using namespace ant;
U saved=0, npt=0,nbox=0;
int maxt=0,maxs=0,big=0;
inline bool keep(int e,int s,int p,int q,int z){
    // rho is the least admissible radius. For rho<=R<=236 compare T+sR/4
    // to proved lower bounds on intervals. T<=381636, s<=1664 also
    // exclude all R>=237, by the 619472 and 715594+832t witnesses.
    if(e<40500)return false;
    int rho=std::max({std::abs(X(p)),std::abs(X(q)),std::abs(X(z)),
                      std::abs(Y(p)),std::abs(Y(q)),std::abs(Y(z))});
    if(rho>236)return false;
    if((rho<=1 &&4*e+s>=4*41982) ||
       (rho<=2 &&4*e+s*2>=4*49695) ||
       (rho<=3 &&4*e+s*3>=4*85742) ||
       (rho<=6 &&4*e+s*6>=4*117521) ||
       (rho<=57&&4*e+s*57>=4*185768) ||
       (rho<=169&&4*e+s*169>=4*267793) ||
       (rho<=236&&4*e+s*236>=4*410222)){
        saved++;return true;
    }
    return false;
}
inline void one(int e,int p,int q,int z){
    npt++;
    maxt=std::max(maxt,e);
    if(keep(e,0,p,q,z))
        std::printf("R %d 0 -1 %d %d %d %d %d %d\n",e,X(p),Y(p),X(q),Y(q),X(z),Y(z));
}
template<class S> void alternative(int e,int d,int order,const int* sites,const S* s,int twice){
    nbox++;maxt=std::max(maxt,e);maxs=std::max(maxs,twice);
    if(e>=381637||twice>1664){
        // No use of the inexpensive large-radius estimate in this case.
        big++;saved++;
    }else if(!keep(e,twice,sites[0],sites[1],sites[2]))return;
    std::printf("R %d %d %d",e,d,order);
    for(int j=0;j<3;j++)std::printf(" %d %d",X(sites[j]),Y(sites[j]));
    for(int j=0;j<d;j++)std::printf(" %d %d %d 1 %d",s[j].a,s[j].mask,s[j].b,s[j].len);
    std::printf("\n");
}
void totals(){
    std::printf("extra %llu %llu %llu %d %d %d\n",npt,nbox,saved,maxt,maxs,big);
}
}
