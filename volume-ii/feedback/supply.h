/* Contact forced after an exactly saturated pair of four-site folds.
 * Used only via folds.c. Coordinates are D=x+y, F=y-x.
 */
enum { K=768, WID=2*K+1, SM=90, SW=2*SM+1, TMAX=2048 };
static unsigned char wake[WID][WID],incoming[SW][SW],frozen[SW][SW];
static int jf[104],jd[104];
static int jlist[22],nlist,MC;
static int nextF[WID][2],nextJ[WID][2];
static uint64_t ncontact,too_many,too_costly;
static int obs_radius,obs_time;
static void init_contact(void){
    int x=0,y=0,h=0;
    for(int t=0;t<195;t++){
        int q=slot(x,y),bit=W[(64+t)%104]-'0';
        if(t>=91&&!old[q]){
            int j=t-91;
            must(nlist<22&&bit==0,"marked site");
            jlist[nlist++]=j;
            jd[j]=x+y;jf[j]=y-x;
        }
        if(!old[q])old[q]=2;
        h=(h+(bit?3:1))&3;x+=dx[h];y+=dy[h];
    }
    must(nlist==22,"first contact phases");
    for(int d=-SM;d<=SM;d++)for(int f=-SM;f<=SM;f++){
        if((d-f)%2)continue;
        int q=slot((d-f)/2,(d+f)/2);
        if(old[q]==2)old[q]=0;
        incoming[d+SM][f+SM]=board[q]&1;
        frozen[d+SM][f+SM]=old[q];
    }
}
static void forced(int X,int F,int j){
    int last[SW*SW]={0};
    unsigned char colour[SW*SW];
    int a[28]={0};for(int k=1;k<28;k++)a[k]=-1;
    int d=0,f=0,h=0;
    ++ncontact;
    int imports=0;
    const int dd[]={1,1,-1,-1},ff[]={1,-1,-1,1};
    for(int t=0;t<TMAX;t++){
        int rad=abs(d-jd[j]);if(abs(f-jf[j])>rad)rad=abs(f-jf[j]);
        if(rad>obs_radius)obs_radius=rad;
        must(abs(d)<=SM&&abs(f)<=SM&&abs(X+d)<=K&&abs(F+f)<=K,"forced radius");
        if(t+1>obs_time)obs_time=t+1;
        int u=d+SM,v=f+SM,q=u*SW+v,m=last[q]-1;
        int b=m>=0?colour[q]:incoming[u][v];
        if(m<0&&wake[K+X+d][K+F+f]){
            must(!frozen[u][v],"incoming black conflict");
            b=1;
            must(imports||t==j+91,"first contact mismatch");
            if(++imports>4){++too_many;return;}
        }
        if(b){
            if(a[27]>m){++too_costly;return;}
            for(int l=27;l>0;l--)if(a[l-1]>m)a[l]=a[l-1];
        }
        a[0]=last[q]=t+1;
        colour[q]=!b;
        h=(h+(b?3:1))&3;d+=dd[h];f+=ff[h];
    }
    fprintf(stderr,"position %d %d phase %d imports %d\n",X,F,j+91,imports);
    must(0,"contact unresolved");
}
static void prepare_contact(int t,int x,int y){
    int delta=x+y;
    const int tail=104*32;
    for(int i=0;i<t;i++){
        int d=walk[i].x+walk[i].y,f=walk[i].y-walk[i].x;
        must(abs(d)<=K&&abs(f)<=K&&f<=y-x+32,"fold too far");
        wake[d+K][f+K]=board[idx[i]]&1;
    }
    int startx=x,starty=y,h=0;
    for(int i=0;i<tail;i++){
        int d=x+y,f=y-x;
        must(abs(d)<=K&&abs(f)<=K,"tail too far");
        int b=W[i%104]-'0';
        wake[d+K][f+K]=!b;
        h=(h+(b?3:1))&3;x+=dx[h];y+=dy[h];
    }
    for(int i=0;i<WID;i++)nextF[i][0]=nextF[i][1]=-10000;
    for(int i=0;i<t;i++){
        int d=walk[i].x+walk[i].y,f=walk[i].y-walk[i].x;
        if(!wake[d+K][f+K])continue;
        if((-7<=d&&d<=3)||(delta-7<=d&&d<=delta+3))continue;
        for(int l=0;l<nlist;l++){
            int j=jlist[l],X=d-jd[j],F=f-jf[j];
            if(X%2||abs(X)<12||abs(X-delta)<12)continue;
            must(abs(X)<=K,"lateral contact");
            int s=((F%4)+4)%4/2;
            if(F>nextF[K+X][s]||(F==nextF[K+X][s]&&j<nextJ[K+X][s])){
                nextF[K+X][s]=F;
                nextJ[K+X][s]=j;
            }
        }
    }
    for(int i=0;i<WID;i++)for(int s=0;s<2;s++)if(nextF[i][s]!=-10000){
        forced(i-K,nextF[i][s],nextJ[i][s]);
    }
    for(int i=0;i<t;i++){
        int d=walk[i].x+walk[i].y,f=walk[i].y-walk[i].x;
        wake[d+K][f+K]=0;
    }
    x=startx;y=starty;h=0;
    for(int i=0;i<tail;i++){
        wake[x+y+K][y-x+K]=0;
        h=(h+(W[i%104]=='1'?3:1))&3;x+=dx[h];y+=dy[h];
    }
}
