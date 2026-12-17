// Histogram of the longest legal suffix up to 20. Lengths 5..20
// are exact even at the initial boundary. Positions beyond the end
// of the finite record are supplied by the certified continuation.
using Counts=std::array<int,22>;
static unsigned char suffix[1<<20];
void suffixes(){
    for(int n=1;n<=20;n++){
        for(int i=0;i<104;++i){
            int x=0;
            for(int j=0;j<n;j++)x=2*x+target[(i+j)%104]-'0';
            for(int a=x;a<(1<<20);a+=1<<n)suffix[a]=(unsigned char)n;
        }
    }
}
struct Scores {
    Counts diff{};
    void add(int buf,int n){
        int q=suffix[buf&((1<<20)-1)];
        if(q<20&&q<n){diff[q+1]++;diff[min(n,20)+1]--;}
    }
    void merge(const Scores& a){
        for(int i=1;i<=20;++i)diff[i]+=a.diff[i];
    }
    void print()const{
        int h=0;
        for(int i=1;i<=20;++i){
            h+=diff[i];insist(h>=0,"suffix census");
            if(i>=5)cout<<' '<<h;
        }
    }
};
Scores prices[3];
