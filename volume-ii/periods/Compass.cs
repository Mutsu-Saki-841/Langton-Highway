using System.Diagnostics;
using System.Numerics;
class Compass {
 const string W="10110000110110000110000110100001011110000100100001111010000100001111010000101100111100110000110010110110";
 static int B,L,R;
 static readonly (int dx,int dy)[] Moves={(0,1),(1,0),(0,-1),(-1,0)};
 record struct Node(UInt128 bit,long weight,int onWhite,int onBlack);
 static List<(int x,int y)> cells=new();
 static Dictionary<(int x,int y),int> id=new();
 static Node[] nav;
 static int[] starts;
 static UInt128[] on;
 static void Test(bool ok,string e){if(!ok)throw new Exception(e);}
 static int Label(int x,int y,int h){
   int s=x+y,d=x-y;
   if(d<0||d>B)return -1;
   if(s==0){Test(h==2&&d>=2,"back");return -10-d/2;}
   if(s==L){Test(h==0,"finish");return -100-d;}
   Test((d&1)==(h&1),"axis");
   return 2*id[(x,y)]+h/2;
 }
 static int Exit(int x,int y,int h,int turn){
    int g=(h+turn)&3;
    return Label(x+Moves[g].dx,y+Moves[g].dy,g);
 }
 static void Setup(){
    Test(B==10||B==12,"width");Test(L>=6&&L%2==0,"length");
    for(int x=0;x<=L+B;x++)for(int y=-B;y<L;y++)if(x+y>=1&&x+y<L&&x-y>=0&&x-y<=B){
       id[(x,y)]=cells.Count;cells.Add((x,y));
    }
    Test(cells.Count<=128,"board size");
    nav=new Node[cells.Count*2];
    int i=0;
    foreach(var (x,y) in cells) {
       int d=x-y; long w=1;for(int k=1;k<x+y;k++)w*=-3;
       for(int h=d%2;h<=3;h+=2){
         nav[i++]=new(UInt128.One<<id[(x,y)],w,Exit(x,y,h,1),(d==0||d==B)?-1:Exit(x,y,h,3));
       }
    }
    on=new UInt128[R+1];starts=new int[R];
    for(int j=0;j<=R;j++){
      for(int m=0;m<1<<(R+1);m++)if((m&(1<<j))!=0)on[j]|=UInt128.One<<m;
      if(j<R)starts[j]=Label(j+1,-j,1);
    }
 }
 static long exterior=0,passes=0,dead=0,highCount=0,direct=0;
 static int deepest=0;
 static void Replay(UInt128 mask,int d0,int multiplicity){
    HashSet<(int,int)> black=new();
    for(int j=0;j<cells.Count;j++)if(((mask>>j)&1)!=0)black.Add(cells[j]);
    int x=(L+d0)/2,y=(L-d0)/2,h=0;
    for(int k=0;k<60;k++){
       int a=x,b=y,incoming=h,q0=int.MaxValue;
       var old=new HashSet<(int,int)>(black);
       char[] word=new char[104];
       for(int i=0;i<104;i++){
         int d=x-y;
         Test(x+y>=1,"undecided return to first column");
         if(d<0||d>B){dead+=multiplicity;return;}
         q0=Math.Min(q0,x+y);
         bool ink=black.Remove((x,y));
         if(ink&&(d==0||d==B)){dead+=multiplicity;return;}
         if(!ink)black.Add((x,y));
         word[i]=ink?'1':'0';
         h=(h+(ink?3:1))&3;
         x+=Moves[h].dx;y+=Moves[h].dy;
       }
       if(q0>=L&&x==a+2&&y==b+2&&h==incoming&&(W+W).Contains(new string(word),StringComparison.Ordinal)) {
          old.RemoveWhere(p=>p.Item1+p.Item2<q0);
          if(old.Select(p=>(p.Item1+2,p.Item2+2)).ToHashSet().SetEquals(black.Where(p=>p.Item1+p.Item2>=q0+4))) {
             passes+=multiplicity;
             if(k<=2)direct+=multiplicity;
             deepest=Math.Max(deepest,k+1);return;
          }
       }
    }
    throw new Exception("long undecided terminal");
 }
 record struct In(UInt128 group,int edge);
 static PriorityQueue<In,(long value,UInt128 board)> q=new();
 static void Walk(UInt128 board,long start,int port,UInt128 group){
    int step=starts[port];long value=start;
    int depth=0;
    while(step>=0){
       ref Node m=ref nav[step];
       bool black=(board&m.bit)!=0;
       step=black?m.onBlack:m.onWhite;
       value+=black?-m.weight:m.weight;
       board^=m.bit;
       if(++depth>1000000)throw new Exception("depth");
    }
    if(step==-1)return;
    if(step<=-100) {Replay(board,-100-step,(int)UInt128.PopCount(group));return;}
    if(value<=start)throw new Exception("order");
    q.Enqueue(new In(group,-10-step),(value,board));
 }
 static void Main(string[] args) {
    B=int.Parse(args[0]);L=int.Parse(args[1]);R=B/2;
    Setup();
    q.Enqueue(new In(1,0),(0,0));
    UInt128[] next=new UInt128[R];
    Stopwatch clock=Stopwatch.StartNew();
    while(q.TryPeek(out _,out var key)){
       Array.Clear(next);
       UInt128 left=0;
       while(q.TryPeek(out var message,out var k)&&k==key){
          q.Dequeue();
          int j=message.edge;
          UInt128 g=message.group;
          if(j==0){left|=g;continue;}
          left|=(g&~on[j])<<(1<<j);
          if(j<R)next[j]|=(g&on[j])>>(1<<j);
       }
       for(int j=1;j<R;j++)left|=(left&on[j])>>(1<<j);
       exterior+=(int)UInt128.PopCount(left);
       for(int j=0;j<R;j++){
          var g=next[j]|((left&~on[j])<<(1<<j));
          if(g!=0)Walk(key.board,key.value,j,g);
       }
       highCount++;
       if(q.Count>8000000)throw new Exception("queue guard");
       if(highCount%5000000==0)Console.WriteLine($"boards {highCount} exterior {exterior} right {passes} queue {q.Count} time {clock.Elapsed.TotalSeconds:F2}");
    }
    Console.WriteLine($"CLOSED B{B} L{L} boards {highCount} exterior {exterior} right {passes} direct {direct} dead {dead} periods {deepest} time {clock.Elapsed.TotalSeconds:F2}");
 }
}

