static void visit(int t,int z,int h,int code,int c);
static void block_4(int t,int z,int h,int c);
static void block_6(int t,int z,int h,int c);
static void block_11(int t,int z,int h,int c);
static void block_12(int t,int z,int h,int c);
static void block_13(int t,int z,int h,int c);
static void block_22(int t,int z,int h,int c);
static void block_30(int t,int z,int h,int c);
static void block_33(int t,int z,int h,int c);
static void block_44(int t,int z,int h,int c);
static void block_54(int t,int z,int h,int c);
static void block_60(int t,int z,int h,int c);
static void block_66(int t,int z,int h,int c);
static void block_67(int t,int z,int h,int c);
static void block_97(int t,int z,int h,int c);
static inline void edge_4_0(int t,int z,int h,int c) {
    int dx=step[(h+1)%4],dy=step[h];
    int a0=board[z];
    if (a0==2) {nodes+=0; return;}
    int z1=z+(1)*dx;
    int a1=board[z1];
    if (a1==2) {nodes+=1; if (deepest<t+1) deepest=t+1; if (death<t+1) death=t+1; return;}
    int z2=z+(1)*dx+(-1)*dy;
    int a2=board[z2];
    if (a2==1 || (!a2 && (c==COST))) {nodes+=2; if (deepest<t+2) deepest=t+2; if (death<t+2) death=t+2; return;}
    c+=!a2;
    board[z]=2;
    board[z1]=2;
    board[z2]=1;
    sites[HISTORY+phase+t+0]=z;
    sites[HISTORY+phase+t+1]=z+(1)*dx;
    sites[HISTORY+phase+t+2]=z+(1)*dx+(-1)*dy;
    memcpy(bits+t,"001",3);
    nodes+=2;
    block_33(t+3,z+(2)*dx+(-1)*dy,(h+1)%4,c);
    board[z]=a0;
    board[z1]=a1;
    board[z2]=a2;
}
static inline void edge_4_1(int t,int z,int h,int c) {
    int dx=step[(h+1)%4],dy=step[h];
    int a0=board[z];
    if (a0==1 || (!a0 && (c==COST))) {nodes+=0; return;}
    c+=!a0;
    int z1=z+(-1)*dx;
    int a1=board[z1];
    if (a1==2) {nodes+=1; if (deepest<t+1) deepest=t+1; if (death<t+1) death=t+1; return;}
    int z2=z+(-1)*dx+(1)*dy;
    int a2=board[z2];
    if (a2==2) {nodes+=2; if (deepest<t+2) deepest=t+2; if (death<t+2) death=t+2; return;}
    int z3=z+(1)*dy;
    int a3=board[z3];
    if (a3==2) {nodes+=3; if (deepest<t+3) deepest=t+3; if (death<t+3) death=t+3; return;}
    board[z]=2;
    board[z1]=1;
    board[z2]=2;
    board[z3]=2;
    sites[HISTORY+phase+t+0]=z;
    sites[HISTORY+phase+t+1]=z+(-1)*dx;
    sites[HISTORY+phase+t+2]=z+(-1)*dx+(1)*dy;
    sites[HISTORY+phase+t+3]=z+(1)*dy;
    sites[HISTORY+phase+t+4]=z;
    sites[HISTORY+phase+t+5]=z+(-1)*dx;
    memcpy(bits+t,"100001",6);
    nodes+=5;
    block_33(t+6,z+(-1)*dx+(-1)*dy,(h+2)%4,c);
    board[z]=a0;
    board[z1]=a1;
    board[z2]=a2;
    board[z3]=a3;
}
static void block_4(int t,int z,int h,int c) {
    if (t>=720) {visit(t,z,h,4,c); return;}
    int lower=z/Q-z%Q-6; if(lower<low) low=lower;
    ++nodes;
    if (t>deepest) deepest=t;
    edge_4_0(t,z,h,c);
    edge_4_1(t,z,h,c);
}
static inline void edge_6_0(int t,int z,int h,int c) {
    int a0=board[z];
    if (a0==2) {nodes+=0; return;}
    board[z]=2;
    sites[HISTORY+phase+t+0]=z;
    memcpy(bits+t,"0",1);
    nodes+=0;
    block_12(t+1,z+step[(h+1)%4],(h+1)%4,c);
    board[z]=a0;
}
static inline void edge_6_1(int t,int z,int h,int c) {
    int a0=board[z];
    if (a0==1 || (!a0 && (c==COST))) {nodes+=0; return;}
    c+=!a0;
    board[z]=1;
    sites[HISTORY+phase+t+0]=z;
    memcpy(bits+t,"1",1);
    nodes+=0;
    block_13(t+1,z+step[(h+3)%4],(h+3)%4,c);
    board[z]=a0;
}
static void block_6(int t,int z,int h,int c) {
    if (t>=720) {visit(t,z,h,6,c); return;}
    int lower=z/Q-z%Q-6; if(lower<low) low=lower;
    ++nodes;
    if (t>deepest) deepest=t;
    edge_6_0(t,z,h,c);
    edge_6_1(t,z,h,c);
}
static inline void edge_11_0(int t,int z,int h,int c) {
    int a0=board[z];
    if (a0==2) {nodes+=0; return;}
    board[z]=2;
    sites[HISTORY+phase+t+0]=z;
    memcpy(bits+t,"0",1);
    nodes+=0;
    block_22(t+1,z+step[(h+1)%4],(h+1)%4,c);
    board[z]=a0;
}
static inline void edge_11_1(int t,int z,int h,int c) {
    int dx=step[(h+1)%4],dy=step[h];
    int a0=board[z];
    if (a0==1 || (!a0 && (c==COST))) {nodes+=0; return;}
    c+=!a0;
    int z1=z+(-1)*dx;
    int a1=board[z1];
    if (a1==1 || (!a1 && (c==COST))) {nodes+=1; if (deepest<t+1) deepest=t+1; if (death<t+1) death=t+1; return;}
    c+=!a1;
    int z2=z+(-1)*dx+(-1)*dy;
    int a2=board[z2];
    if (a2==2) {nodes+=2; if (deepest<t+2) deepest=t+2; if (death<t+2) death=t+2; return;}
    int z3=z+(-2)*dx+(-1)*dy;
    int a3=board[z3];
    if (a3==2) {nodes+=3; if (deepest<t+3) deepest=t+3; if (death<t+3) death=t+3; return;}
    board[z]=1;
    board[z1]=1;
    board[z2]=2;
    board[z3]=2;
    sites[HISTORY+phase+t+0]=z;
    sites[HISTORY+phase+t+1]=z+(-1)*dx;
    sites[HISTORY+phase+t+2]=z+(-1)*dx+(-1)*dy;
    sites[HISTORY+phase+t+3]=z+(-2)*dx+(-1)*dy;
    memcpy(bits+t,"1100",4);
    nodes+=3;
    block_60(t+4,z+(-2)*dx,(h+0)%4,c);
    board[z]=a0;
    board[z1]=a1;
    board[z2]=a2;
    board[z3]=a3;
}
static void block_11(int t,int z,int h,int c) {
    if (t>=720) {visit(t,z,h,11,c); return;}
    int lower=z/Q-z%Q-6; if(lower<low) low=lower;
    ++nodes;
    if (t>deepest) deepest=t;
    edge_11_0(t,z,h,c);
    edge_11_1(t,z,h,c);
}
static inline void edge_12_0(int t,int z,int h,int c) {
    int dx=step[(h+1)%4],dy=step[h];
    int a0=board[z];
    if (a0==2) {nodes+=0; return;}
    int z1=z+(1)*dx;
    int a1=board[z1];
    if (a1==2) {nodes+=1; if (deepest<t+1) deepest=t+1; if (death<t+1) death=t+1; return;}
    int z2=z+(1)*dx+(-1)*dy;
    int a2=board[z2];
    if (a2==1 || (!a2 && (c==COST))) {nodes+=2; if (deepest<t+2) deepest=t+2; if (death<t+2) death=t+2; return;}
    c+=!a2;
    board[z]=2;
    board[z1]=2;
    board[z2]=1;
    sites[HISTORY+phase+t+0]=z;
    sites[HISTORY+phase+t+1]=z+(1)*dx;
    sites[HISTORY+phase+t+2]=z+(1)*dx+(-1)*dy;
    memcpy(bits+t,"001",3);
    nodes+=2;
    block_97(t+3,z+(2)*dx+(-1)*dy,(h+1)%4,c);
    board[z]=a0;
    board[z1]=a1;
    board[z2]=a2;
}
static inline void edge_12_1(int t,int z,int h,int c) {
    int dx=step[(h+1)%4],dy=step[h];
    int a0=board[z];
    if (a0==1 || (!a0 && (c==COST))) {nodes+=0; return;}
    c+=!a0;
    int z1=z+(-1)*dx;
    int a1=board[z1];
    if (a1==2) {nodes+=1; if (deepest<t+1) deepest=t+1; if (death<t+1) death=t+1; return;}
    int z2=z+(-1)*dx+(1)*dy;
    int a2=board[z2];
    if (a2==1 || (!a2 && (c==COST))) {nodes+=2; if (deepest<t+2) deepest=t+2; if (death<t+2) death=t+2; return;}
    c+=!a2;
    int z3=z+(-2)*dx+(1)*dy;
    int a3=board[z3];
    if (a3==1 || (!a3 && (c==COST))) {nodes+=3; if (deepest<t+3) deepest=t+3; if (death<t+3) death=t+3; return;}
    c+=!a3;
    int z4=z+(-2)*dx;
    int a4=board[z4];
    if (a4==2) {nodes+=4; if (deepest<t+4) deepest=t+4; if (death<t+4) death=t+4; return;}
    board[z]=1;
    board[z1]=2;
    board[z2]=1;
    board[z3]=1;
    board[z4]=2;
    sites[HISTORY+phase+t+0]=z;
    sites[HISTORY+phase+t+1]=z+(-1)*dx;
    sites[HISTORY+phase+t+2]=z+(-1)*dx+(1)*dy;
    sites[HISTORY+phase+t+3]=z+(-2)*dx+(1)*dy;
    sites[HISTORY+phase+t+4]=z+(-2)*dx;
    memcpy(bits+t,"10110",5);
    nodes+=4;
    block_22(t+5,z+(-3)*dx,(h+3)%4,c);
    board[z]=a0;
    board[z1]=a1;
    board[z2]=a2;
    board[z3]=a3;
    board[z4]=a4;
}
static void block_12(int t,int z,int h,int c) {
    if (t>=720) {visit(t,z,h,12,c); return;}
    int lower=z/Q-z%Q-6; if(lower<low) low=lower;
    ++nodes;
    if (t>deepest) deepest=t;
    edge_12_0(t,z,h,c);
    edge_12_1(t,z,h,c);
}
static inline void edge_13_0(int t,int z,int h,int c) {
    int dx=step[(h+1)%4],dy=step[h];
    int a0=board[z];
    if (a0==2) {nodes+=0; return;}
    int z1=z+(1)*dx;
    int a1=board[z1];
    if (a1==2) {nodes+=1; if (deepest<t+1) deepest=t+1; if (death<t+1) death=t+1; return;}
    int z2=z+(1)*dx+(-1)*dy;
    int a2=board[z2];
    if (a2==2) {nodes+=2; if (deepest<t+2) deepest=t+2; if (death<t+2) death=t+2; return;}
    int z3=z+(-1)*dy;
    int a3=board[z3];
    if (a3==2) {nodes+=3; if (deepest<t+3) deepest=t+3; if (death<t+3) death=t+3; return;}
    board[z]=1;
    board[z1]=2;
    board[z2]=2;
    board[z3]=2;
    sites[HISTORY+phase+t+0]=z;
    sites[HISTORY+phase+t+1]=z+(1)*dx;
    sites[HISTORY+phase+t+2]=z+(1)*dx+(-1)*dy;
    sites[HISTORY+phase+t+3]=z+(-1)*dy;
    sites[HISTORY+phase+t+4]=z;
    memcpy(bits+t,"00001",5);
    nodes+=4;
    block_33(t+5,z+(-1)*dx,(h+3)%4,c);
    board[z]=a0;
    board[z1]=a1;
    board[z2]=a2;
    board[z3]=a3;
}
static inline void edge_13_1(int t,int z,int h,int c) {
    int dx=step[(h+1)%4],dy=step[h];
    int a0=board[z];
    if (a0==1 || (!a0 && (c==COST))) {nodes+=0; return;}
    c+=!a0;
    int z1=z+(-1)*dx;
    int a1=board[z1];
    if (a1==2) {nodes+=1; if (deepest<t+1) deepest=t+1; if (death<t+1) death=t+1; return;}
    board[z]=1;
    board[z1]=2;
    sites[HISTORY+phase+t+0]=z;
    sites[HISTORY+phase+t+1]=z+(-1)*dx;
    memcpy(bits+t,"10",2);
    nodes+=1;
    block_54(t+2,z+(-1)*dx+(1)*dy,(h+0)%4,c);
    board[z]=a0;
    board[z1]=a1;
}
static void block_13(int t,int z,int h,int c) {
    if (t>=720) {visit(t,z,h,13,c); return;}
    int lower=z/Q-z%Q-6; if(lower<low) low=lower;
    ++nodes;
    if (t>deepest) deepest=t;
    edge_13_0(t,z,h,c);
    edge_13_1(t,z,h,c);
}
static inline void edge_22_0(int t,int z,int h,int c) {
    int a0=board[z];
    if (a0==2) {nodes+=0; return;}
    board[z]=2;
    sites[HISTORY+phase+t+0]=z;
    memcpy(bits+t,"0",1);
    nodes+=0;
    block_44(t+1,z+step[(h+1)%4],(h+1)%4,c);
    board[z]=a0;
}
static inline void edge_22_1(int t,int z,int h,int c) {
    int dx=step[(h+1)%4],dy=step[h];
    int a0=board[z];
    if (a0==1 || (!a0 && (c==COST))) {nodes+=0; return;}
    c+=!a0;
    int z1=z+(-1)*dx;
    int a1=board[z1];
    if (a1==1 || (!a1 && (c==COST))) {nodes+=1; if (deepest<t+1) deepest=t+1; if (death<t+1) death=t+1; return;}
    c+=!a1;
    int z2=z+(-1)*dx+(-1)*dy;
    int a2=board[z2];
    if (a2==2) {nodes+=2; if (deepest<t+2) deepest=t+2; if (death<t+2) death=t+2; return;}
    board[z]=1;
    board[z1]=1;
    board[z2]=2;
    sites[HISTORY+phase+t+0]=z;
    sites[HISTORY+phase+t+1]=z+(-1)*dx;
    sites[HISTORY+phase+t+2]=z+(-1)*dx+(-1)*dy;
    memcpy(bits+t,"110",3);
    nodes+=2;
    block_54(t+3,z+(-2)*dx+(-1)*dy,(h+3)%4,c);
    board[z]=a0;
    board[z1]=a1;
    board[z2]=a2;
}
static void block_22(int t,int z,int h,int c) {
    if (t>=720) {visit(t,z,h,22,c); return;}
    int lower=z/Q-z%Q-6; if(lower<low) low=lower;
    ++nodes;
    if (t>deepest) deepest=t;
    edge_22_0(t,z,h,c);
    edge_22_1(t,z,h,c);
}
static inline void edge_30_0(int t,int z,int h,int c) {
    int a0=board[z];
    if (a0==2) {nodes+=0; return;}
    board[z]=2;
    sites[HISTORY+phase+t+0]=z;
    memcpy(bits+t,"0",1);
    nodes+=0;
    block_60(t+1,z+step[(h+1)%4],(h+1)%4,c);
    board[z]=a0;
}
static inline void edge_30_1(int t,int z,int h,int c) {
    int dx=step[(h+1)%4],dy=step[h];
    int a0=board[z];
    if (a0==1 || (!a0 && (c==COST))) {nodes+=0; return;}
    c+=!a0;
    int z1=z+(-1)*dx;
    int a1=board[z1];
    if (a1==2) {nodes+=1; if (deepest<t+1) deepest=t+1; if (death<t+1) death=t+1; return;}
    int z2=z+(-1)*dx+(1)*dy;
    int a2=board[z2];
    if (a2==2) {nodes+=2; if (deepest<t+2) deepest=t+2; if (death<t+2) death=t+2; return;}
    int z3=z+(1)*dy;
    int a3=board[z3];
    if (a3==2) {nodes+=3; if (deepest<t+3) deepest=t+3; if (death<t+3) death=t+3; return;}
    board[z]=2;
    board[z1]=1;
    board[z2]=2;
    board[z3]=2;
    sites[HISTORY+phase+t+0]=z;
    sites[HISTORY+phase+t+1]=z+(-1)*dx;
    sites[HISTORY+phase+t+2]=z+(-1)*dx+(1)*dy;
    sites[HISTORY+phase+t+3]=z+(1)*dy;
    sites[HISTORY+phase+t+4]=z;
    sites[HISTORY+phase+t+5]=z+(-1)*dx;
    memcpy(bits+t,"100001",6);
    nodes+=5;
    block_33(t+6,z+(-1)*dx+(-1)*dy,(h+2)%4,c);
    board[z]=a0;
    board[z1]=a1;
    board[z2]=a2;
    board[z3]=a3;
}
static void block_30(int t,int z,int h,int c) {
    if (t>=720) {visit(t,z,h,30,c); return;}
    int lower=z/Q-z%Q-6; if(lower<low) low=lower;
    ++nodes;
    if (t>deepest) deepest=t;
    edge_30_0(t,z,h,c);
    edge_30_1(t,z,h,c);
}
static inline void edge_33_0(int t,int z,int h,int c) {
    int a0=board[z];
    if (a0==2) {nodes+=0; return;}
    board[z]=2;
    sites[HISTORY+phase+t+0]=z;
    memcpy(bits+t,"0",1);
    nodes+=0;
    block_66(t+1,z+step[(h+1)%4],(h+1)%4,c);
    board[z]=a0;
}
static inline void edge_33_1(int t,int z,int h,int c) {
    int a0=board[z];
    if (a0==1 || (!a0 && (c==COST))) {nodes+=0; return;}
    c+=!a0;
    board[z]=1;
    sites[HISTORY+phase+t+0]=z;
    memcpy(bits+t,"1",1);
    nodes+=0;
    block_67(t+1,z+step[(h+3)%4],(h+3)%4,c);
    board[z]=a0;
}
static void block_33(int t,int z,int h,int c) {
    if (t>=720) {visit(t,z,h,33,c); return;}
    int lower=z/Q-z%Q-6; if(lower<low) low=lower;
    ++nodes;
    if (t>deepest) deepest=t;
    edge_33_0(t,z,h,c);
    edge_33_1(t,z,h,c);
}
static inline void edge_44_0(int t,int z,int h,int c) {
    int dx=step[(h+1)%4],dy=step[h];
    int a0=board[z];
    if (a0==2) {nodes+=0; return;}
    int z1=z+(1)*dx;
    int a1=board[z1];
    if (a1==2) {nodes+=1; if (deepest<t+1) deepest=t+1; if (death<t+1) death=t+1; return;}
    int z2=z+(1)*dx+(-1)*dy;
    int a2=board[z2];
    if (a2==1 || (!a2 && (c==COST))) {nodes+=2; if (deepest<t+2) deepest=t+2; if (death<t+2) death=t+2; return;}
    c+=!a2;
    board[z]=2;
    board[z1]=2;
    board[z2]=1;
    sites[HISTORY+phase+t+0]=z;
    sites[HISTORY+phase+t+1]=z+(1)*dx;
    sites[HISTORY+phase+t+2]=z+(1)*dx+(-1)*dy;
    memcpy(bits+t,"001",3);
    nodes+=2;
    block_97(t+3,z+(2)*dx+(-1)*dy,(h+1)%4,c);
    board[z]=a0;
    board[z1]=a1;
    board[z2]=a2;
}
static inline void edge_44_1(int t,int z,int h,int c) {
    int dx=step[(h+1)%4],dy=step[h];
    int a0=board[z];
    if (a0==1 || (!a0 && (c==COST))) {nodes+=0; return;}
    c+=!a0;
    int z1=z+(-1)*dx;
    int a1=board[z1];
    if (a1==1 || (!a1 && (c==COST))) {nodes+=1; if (deepest<t+1) deepest=t+1; if (death<t+1) death=t+1; return;}
    c+=!a1;
    int z2=z+(-1)*dx+(-1)*dy;
    int a2=board[z2];
    if (a2==1 || (!a2 && (c==COST))) {nodes+=2; if (deepest<t+2) deepest=t+2; if (death<t+2) death=t+2; return;}
    c+=!a2;
    int z3=z+(-1)*dy;
    int a3=board[z3];
    if (a3==1 || (!a3 && (c==COST))) {nodes+=3; if (deepest<t+3) deepest=t+3; if (death<t+3) death=t+3; return;}
    c+=!a3;
    board[z]=2;
    board[z1]=1;
    board[z2]=1;
    board[z3]=1;
    sites[HISTORY+phase+t+0]=z;
    sites[HISTORY+phase+t+1]=z+(-1)*dx;
    sites[HISTORY+phase+t+2]=z+(-1)*dx+(-1)*dy;
    sites[HISTORY+phase+t+3]=z+(-1)*dy;
    sites[HISTORY+phase+t+4]=z;
    memcpy(bits+t,"11110",5);
    nodes+=4;
    block_30(t+5,z+(1)*dx,(h+1)%4,c);
    board[z]=a0;
    board[z1]=a1;
    board[z2]=a2;
    board[z3]=a3;
}
static void block_44(int t,int z,int h,int c) {
    if (t>=720) {visit(t,z,h,44,c); return;}
    int lower=z/Q-z%Q-6; if(lower<low) low=lower;
    ++nodes;
    if (t>deepest) deepest=t;
    edge_44_0(t,z,h,c);
    edge_44_1(t,z,h,c);
}
static inline void edge_54_0(int t,int z,int h,int c) {
    int dx=step[(h+1)%4],dy=step[h];
    int a0=board[z];
    if (a0==2) {nodes+=0; return;}
    int z1=z+(1)*dx;
    int a1=board[z1];
    if (a1==2) {nodes+=1; if (deepest<t+1) deepest=t+1; if (death<t+1) death=t+1; return;}
    int z2=z+(1)*dx+(-1)*dy;
    int a2=board[z2];
    if (a2==2) {nodes+=2; if (deepest<t+2) deepest=t+2; if (death<t+2) death=t+2; return;}
    int z3=z+(-1)*dy;
    int a3=board[z3];
    if (a3==1 || (!a3 && (c==COST))) {nodes+=3; if (deepest<t+3) deepest=t+3; if (death<t+3) death=t+3; return;}
    c+=!a3;
    board[z]=2;
    board[z1]=2;
    board[z2]=2;
    board[z3]=1;
    sites[HISTORY+phase+t+0]=z;
    sites[HISTORY+phase+t+1]=z+(1)*dx;
    sites[HISTORY+phase+t+2]=z+(1)*dx+(-1)*dy;
    sites[HISTORY+phase+t+3]=z+(-1)*dy;
    memcpy(bits+t,"0001",4);
    nodes+=3;
    block_97(t+4,z+(-2)*dy,(h+2)%4,c);
    board[z]=a0;
    board[z1]=a1;
    board[z2]=a2;
    board[z3]=a3;
}
static inline void edge_54_1(int t,int z,int h,int c) {
    int dx=step[(h+1)%4],dy=step[h];
    int a0=board[z];
    if (a0==1 || (!a0 && (c==COST))) {nodes+=0; return;}
    c+=!a0;
    int z1=z+(-1)*dx;
    int a1=board[z1];
    if (a1==2) {nodes+=1; if (deepest<t+1) deepest=t+1; if (death<t+1) death=t+1; return;}
    int z2=z+(-1)*dx+(1)*dy;
    int a2=board[z2];
    if (a2==1 || (!a2 && (c==COST))) {nodes+=2; if (deepest<t+2) deepest=t+2; if (death<t+2) death=t+2; return;}
    c+=!a2;
    int z3=z+(-2)*dx+(1)*dy;
    int a3=board[z3];
    if (a3==1 || (!a3 && (c==COST))) {nodes+=3; if (deepest<t+3) deepest=t+3; if (death<t+3) death=t+3; return;}
    c+=!a3;
    int z4=z+(-2)*dx;
    int a4=board[z4];
    if (a4==2) {nodes+=4; if (deepest<t+4) deepest=t+4; if (death<t+4) death=t+4; return;}
    int z5=z+(-3)*dx;
    int a5=board[z5];
    if (a5==2) {nodes+=5; if (deepest<t+5) deepest=t+5; if (death<t+5) death=t+5; return;}
    board[z]=1;
    board[z1]=2;
    board[z2]=1;
    board[z3]=1;
    board[z4]=2;
    board[z5]=2;
    sites[HISTORY+phase+t+0]=z;
    sites[HISTORY+phase+t+1]=z+(-1)*dx;
    sites[HISTORY+phase+t+2]=z+(-1)*dx+(1)*dy;
    sites[HISTORY+phase+t+3]=z+(-2)*dx+(1)*dy;
    sites[HISTORY+phase+t+4]=z+(-2)*dx;
    sites[HISTORY+phase+t+5]=z+(-3)*dx;
    memcpy(bits+t,"101100",6);
    nodes+=5;
    block_44(t+6,z+(-3)*dx+(1)*dy,(h+0)%4,c);
    board[z]=a0;
    board[z1]=a1;
    board[z2]=a2;
    board[z3]=a3;
    board[z4]=a4;
    board[z5]=a5;
}
static void block_54(int t,int z,int h,int c) {
    if (t>=720) {visit(t,z,h,54,c); return;}
    int lower=z/Q-z%Q-6; if(lower<low) low=lower;
    ++nodes;
    if (t>deepest) deepest=t;
    edge_54_0(t,z,h,c);
    edge_54_1(t,z,h,c);
}
static inline void edge_60_0(int t,int z,int h,int c) {
    int dx=step[(h+1)%4],dy=step[h];
    int a0=board[z];
    if (a0==2) {nodes+=0; return;}
    int z1=z+(1)*dx;
    int a1=board[z1];
    if (a1==2) {nodes+=1; if (deepest<t+1) deepest=t+1; if (death<t+1) death=t+1; return;}
    int z2=z+(1)*dx+(-1)*dy;
    int a2=board[z2];
    if (a2==1 || (!a2 && (c==COST))) {nodes+=2; if (deepest<t+2) deepest=t+2; if (death<t+2) death=t+2; return;}
    c+=!a2;
    board[z]=2;
    board[z1]=2;
    board[z2]=1;
    sites[HISTORY+phase+t+0]=z;
    sites[HISTORY+phase+t+1]=z+(1)*dx;
    sites[HISTORY+phase+t+2]=z+(1)*dx+(-1)*dy;
    memcpy(bits+t,"001",3);
    nodes+=2;
    block_97(t+3,z+(2)*dx+(-1)*dy,(h+1)%4,c);
    board[z]=a0;
    board[z1]=a1;
    board[z2]=a2;
}
static inline void edge_60_1(int t,int z,int h,int c) {
    int dx=step[(h+1)%4],dy=step[h];
    int a0=board[z];
    if (a0==1 || (!a0 && (c==COST))) {nodes+=0; return;}
    c+=!a0;
    int z1=z+(-1)*dx;
    int a1=board[z1];
    if (a1==1 || (!a1 && (c==COST))) {nodes+=1; if (deepest<t+1) deepest=t+1; if (death<t+1) death=t+1; return;}
    c+=!a1;
    int z2=z+(-1)*dx+(-1)*dy;
    int a2=board[z2];
    if (a2==2) {nodes+=2; if (deepest<t+2) deepest=t+2; if (death<t+2) death=t+2; return;}
    int z3=z+(-2)*dx+(-1)*dy;
    int a3=board[z3];
    if (a3==2) {nodes+=3; if (deepest<t+3) deepest=t+3; if (death<t+3) death=t+3; return;}
    int z4=z+(-2)*dx;
    int a4=board[z4];
    if (a4==2) {nodes+=4; if (deepest<t+4) deepest=t+4; if (death<t+4) death=t+4; return;}
    board[z]=1;
    board[z1]=2;
    board[z2]=1;
    board[z3]=2;
    board[z4]=2;
    sites[HISTORY+phase+t+0]=z;
    sites[HISTORY+phase+t+1]=z+(-1)*dx;
    sites[HISTORY+phase+t+2]=z+(-1)*dx+(-1)*dy;
    sites[HISTORY+phase+t+3]=z+(-2)*dx+(-1)*dy;
    sites[HISTORY+phase+t+4]=z+(-2)*dx;
    sites[HISTORY+phase+t+5]=z+(-1)*dx;
    sites[HISTORY+phase+t+6]=z+(-1)*dx+(-1)*dy;
    memcpy(bits+t,"1100001",7);
    nodes+=6;
    block_97(t+7,z+(-1)*dy,(h+1)%4,c);
    board[z]=a0;
    board[z1]=a1;
    board[z2]=a2;
    board[z3]=a3;
    board[z4]=a4;
}
static void block_60(int t,int z,int h,int c) {
    if (t>=720) {visit(t,z,h,60,c); return;}
    int lower=z/Q-z%Q-6; if(lower<low) low=lower;
    ++nodes;
    if (t>deepest) deepest=t;
    edge_60_0(t,z,h,c);
    edge_60_1(t,z,h,c);
}
static inline void edge_66_0(int t,int z,int h,int c) {
    int a0=board[z];
    if (a0==2) {nodes+=0; return;}
    board[z]=2;
    sites[HISTORY+phase+t+0]=z;
    memcpy(bits+t,"0",1);
    nodes+=0;
    block_4(t+1,z+step[(h+1)%4],(h+1)%4,c);
    board[z]=a0;
}
static inline void edge_66_1(int t,int z,int h,int c) {
    int dx=step[(h+1)%4],dy=step[h];
    int a0=board[z];
    if (a0==1 || (!a0 && (c==COST))) {nodes+=0; return;}
    c+=!a0;
    int z1=z+(-1)*dx;
    int a1=board[z1];
    if (a1==1 || (!a1 && (c==COST))) {nodes+=1; if (deepest<t+1) deepest=t+1; if (death<t+1) death=t+1; return;}
    c+=!a1;
    board[z]=1;
    board[z1]=1;
    sites[HISTORY+phase+t+0]=z;
    sites[HISTORY+phase+t+1]=z+(-1)*dx;
    memcpy(bits+t,"11",2);
    nodes+=1;
    block_11(t+2,z+(-1)*dx+(-1)*dy,(h+2)%4,c);
    board[z]=a0;
    board[z1]=a1;
}
static void block_66(int t,int z,int h,int c) {
    if (t>=720) {visit(t,z,h,66,c); return;}
    int lower=z/Q-z%Q-6; if(lower<low) low=lower;
    ++nodes;
    if (t>deepest) deepest=t;
    edge_66_0(t,z,h,c);
    edge_66_1(t,z,h,c);
}
static inline void edge_67_0(int t,int z,int h,int c) {
    int a0=board[z];
    if (a0==2) {nodes+=0; return;}
    board[z]=2;
    sites[HISTORY+phase+t+0]=z;
    memcpy(bits+t,"0",1);
    nodes+=0;
    block_6(t+1,z+step[(h+1)%4],(h+1)%4,c);
    board[z]=a0;
}
static inline void edge_67_1(int t,int z,int h,int c) {
    int dx=step[(h+1)%4],dy=step[h];
    int a0=board[z];
    if (a0==1 || (!a0 && (c==COST))) {nodes+=0; return;}
    c+=!a0;
    int z1=z+(-1)*dx;
    int a1=board[z1];
    if (a1==1 || (!a1 && (c==COST))) {nodes+=1; if (deepest<t+1) deepest=t+1; if (death<t+1) death=t+1; return;}
    c+=!a1;
    int z2=z+(-1)*dx+(-1)*dy;
    int a2=board[z2];
    if (a2==2) {nodes+=2; if (deepest<t+2) deepest=t+2; if (death<t+2) death=t+2; return;}
    board[z]=1;
    board[z1]=1;
    board[z2]=2;
    sites[HISTORY+phase+t+0]=z;
    sites[HISTORY+phase+t+1]=z+(-1)*dx;
    sites[HISTORY+phase+t+2]=z+(-1)*dx+(-1)*dy;
    memcpy(bits+t,"110",3);
    nodes+=2;
    block_30(t+3,z+(-2)*dx+(-1)*dy,(h+3)%4,c);
    board[z]=a0;
    board[z1]=a1;
    board[z2]=a2;
}
static void block_67(int t,int z,int h,int c) {
    if (t>=720) {visit(t,z,h,67,c); return;}
    int lower=z/Q-z%Q-6; if(lower<low) low=lower;
    ++nodes;
    if (t>deepest) deepest=t;
    edge_67_0(t,z,h,c);
    edge_67_1(t,z,h,c);
}
static inline void edge_97_0(int t,int z,int h,int c) {
    int a0=board[z];
    if (a0==2) {nodes+=0; return;}
    board[z]=2;
    sites[HISTORY+phase+t+0]=z;
    memcpy(bits+t,"0",1);
    nodes+=0;
    block_66(t+1,z+step[(h+1)%4],(h+1)%4,c);
    board[z]=a0;
}
static inline void edge_97_1(int t,int z,int h,int c) {
    int a0=board[z];
    if (a0==1 || (!a0 && (c==COST))) {nodes+=0; return;}
    c+=!a0;
    board[z]=1;
    sites[HISTORY+phase+t+0]=z;
    memcpy(bits+t,"1",1);
    nodes+=0;
    block_67(t+1,z+step[(h+3)%4],(h+3)%4,c);
    board[z]=a0;
}
static void block_97(int t,int z,int h,int c) {
    if (t>=720) {visit(t,z,h,97,c); return;}
    int lower=z/Q-z%Q-6; if(lower<low) low=lower;
    ++nodes;
    if (t>deepest) deepest=t;
    edge_97_0(t,z,h,c);
    edge_97_1(t,z,h,c);
}
static int compressed(int t,int z,int h,int code,int c) {
    if(t>=720) return 0;
    switch(code){
       case 4: block_4(t,z,h,c); return 1;
       case 6: block_6(t,z,h,c); return 1;
       case 11: block_11(t,z,h,c); return 1;
       case 12: block_12(t,z,h,c); return 1;
       case 13: block_13(t,z,h,c); return 1;
       case 22: block_22(t,z,h,c); return 1;
       case 30: block_30(t,z,h,c); return 1;
       case 33: block_33(t,z,h,c); return 1;
       case 44: block_44(t,z,h,c); return 1;
       case 54: block_54(t,z,h,c); return 1;
       case 60: block_60(t,z,h,c); return 1;
       case 66: block_66(t,z,h,c); return 1;
       case 67: block_67(t,z,h,c); return 1;
       case 97: block_97(t,z,h,c); return 1;
       default:return 0;
    }
}
