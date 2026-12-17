using System.Numerics;
using System.Diagnostics;

class Order {
 const string W = "10110000110110000110000110100001011110000100100001111010000100001111010000101100111100110000110010110110";
 static int B,Len,Size,Ports;
 static int[] LowNext;
 static int At(int s,int d)=>s/2*(B+1)+(s%2)*(B/2+1)+d/2;
 static void Require(bool v,string e) {if(!v) throw new Exception(e);}
 static int LowAction(int m,int side,int p){
   int s=side, d=2*p+side, z=1-2*side;
   for(int i=0;i<10000;i++){
     if((uint)d>(uint)B)return -1;
     if(s<0)return m;
     if(s==2)return Size*(1+d/2)+m;
     int bit=1<<At(s,d);
     if((m&bit)!=0){if(d==0||d==B)return -1; z=-z;}
     m^=bit; d+=z; if(d%2==0)z=-z; s+=z;
   }
   throw new Exception("low guard");
 }
 record struct Packet(UInt128 High, int Port, ushort[] Bag);
 static long PendingBytes=0;
 static PriorityQueue<Packet,(long val,UInt128 high)> q=new();
 static long Potential(UInt128 high){
   long p=0;
   int evenMask=(1<<(Ports+1))-1, mask=(1<<B+1)-1;
   for(int k=Len/2-1;k>=0;k--) {
     int b=(int)(high>>(k*(B+1)))&mask;
     p=p*9+3*BitOperations.PopCount((uint)(b>>(Ports+1)))-BitOperations.PopCount((uint)(b&evenMask));
   }
   return p;
 }
 static void Push(UInt128 h,int j,ushort[] bag){
    q.Enqueue(new(h,j,bag),(Potential(h),h));
    PendingBytes+=bag.Length*2+128;
    if(PendingBytes>1000000000)throw new Exception("pending limit");
 }
 static int popcount=0;
 static long nExt=0,nEnter=0,nHits=0,nKill=0,nLate=0;
 static int[] counts;
 static ushort[][] front;
 static ulong[] sent;
 static ulong[] ext;
 static ushort[] stack;
 static int nStack;
 static void Emit(int action){
   if(action<0)return;
   int which=action/Size;
   int m=action&(Size-1);
   ulong bit=1UL<<(m&63);
   if(which==0){
     if((ext[m>>6]&bit)!=0)return;
     ext[m>>6]|=bit;
     stack[nStack++]=(ushort)m;
   }else {
     int i=which-1;
     if(i>=Ports)throw new Exception("port");
     int off=(action-Size)>>6;
     if((sent[off]&bit)!=0)return;
     sent[off]|=bit;
     front[i][counts[i]++]=(ushort)m;
   }
 }
 static void Consume(Packet packet){
   PendingBytes-=packet.Bag.Length*2+128;
   if(packet.Port<0){Emit(0);return;}
   int off=(Ports+packet.Port)*Size;
   if(packet.Bag.Length==Size/16) {
     for(int k=0;k<packet.Bag.Length;k++){
        uint bits=packet.Bag[k];
        while(bits!=0){int u=BitOperations.TrailingZeroCount(bits);bits&=bits-1;Emit(LowNext[off+16*k+u]);}
     }
   }else foreach(int m in packet.Bag)Emit(LowNext[off+m]);
 }
 static ushort[] Packetize(int i,int n){
   if(n<Size/16)return front[i][..n];
   ushort[] bits=new ushort[Size/16];
   Buffer.BlockCopy(sent,i*(Size/8),bits,0,Size/8);
   return bits;
 }
 static int[] p45={45,55};
 static int maxReach=0;
 static bool Verify(bool[] ink0,int level,int d0){
    if(d0<4||d0>B-6)return false;
    foreach(int phase in p45){
      var ink=(bool[])ink0.Clone();
      int s=level,d=d0,z=1;
      int q0=100000;
      bool[] before=null;
      bool ok=true;
      for(int i=0;i<312;i++){
         if(s<0 || (uint)d>(uint)B) {ok=false;break;}
         if(i==208)before=(bool[])ink.Clone();
         if(i>=208)q0=Math.Min(q0,s);
         int cell=s*(B+1)+d;
         bool b=ink[cell];
         if(b!=(W[(phase+i)%104]=='1')){ok=false;break;}
         if(b)z=-z;ink[cell]=!b;
         d+=z;if(d%2==0)z=-z;s+=z;
      }
      if(!ok)continue;
      Require(s==level+12&&d==d0&&z==1&&q0>=level,"period");
      for(int j=q0*(B+1);j<before.Length;j++){
         int k=j+4*(B+1);
         if(before[j]!=(k<ink.Length&&ink[k]))throw new Exception("board");
      }
      return true;
    }
    return false;
 }
 static int Probe(UInt128 p,int d){
    bool[] ink=new bool[512*(B+1)];
    for(int s=0;s<Len;s++)for(int j=s%2;j<=B;j+=2)ink[s*(B+1)+j]=(p&(UInt128.One<<At(s,j)))!=0;
    int t=Len,z=1,hi=Len-1;
    int old=d;
    for(int i=0;i<100000;i++){
       if((uint)d>(uint)B)return -1;
       if(t<0)throw new Exception($"left again high={p:X} d0={old} prefix={t} hi={hi} i={i}");
       if(t>450)throw new Exception("too far");
       if(t>hi){
          if(t%2==0&&Verify(ink,t,d)){maxReach=Math.Max(maxReach,t);return t;}
          hi=t;
       }
       int k=t*(B+1)+d;
       if(ink[k]){if(d==0||d==B)return -1;z=-z;}
       ink[k]=!ink[k];d+=z;if(d%2==0)z=-z;t+=z;
    }
    throw new Exception("probe guard");
 }
 static void Explore(UInt128 h,int port,int n){
    UInt128 p=h;
    int s=0,d=port*2,z=1;
    for(int i=0;i<1000000;i++){
       if((uint)d>(uint)B)return;
       if(s<0){
          Require(Potential(p)>Potential(h),"potential");
          Push(p,d/2,Packetize(port,n));return;
       }
       if(s==Len){
          int a=Probe(p,d);
          if(a<0)nKill+=n; else {nHits+=n;if(a>Len)nLate+=n;}
          return;
       }
       UInt128 bit=UInt128.One<<At(s,d);
       if((p&bit)!=0){if(d==0||d==B)return;z=-z;}
       p^=bit;d+=z;if(d%2==0)z=-z;s+=z;
    }
    throw new Exception("upper guard");
 }
 static void Main(string[] args){
    B=int.Parse(args[0]);Len=int.Parse(args[1]);Ports=B/2;
    Require(B%2==0&&Len%2==0&&Len/2*(B+1)<=128&&B<=14,"parameters");
    Size=1<<(B+1);
    LowNext=new int[B*Size];
    for(int i=0;i<B;i++)for(int j=0;j<Size;j++)LowNext[i*Size+j]=LowAction(j,i/Ports,i%Ports);
    counts=new int[Ports];front=new ushort[Ports][];
    for(int i=0;i<Ports;i++)front[i]=new ushort[Size];
    sent=new ulong[Ports*Size/64];ext=new ulong[Size/64];stack=new ushort[Size];
    Push(0,-1,new ushort[0]);
    Stopwatch clock=Stopwatch.StartNew();
    while(q.Count>0) {
       Array.Clear(sent);Array.Clear(ext);Array.Clear(counts);
       var high=q.Peek().High;
       while(q.Count>0&&q.Peek().High==high)Consume(q.Dequeue());
       while(nStack>0){
          int m=stack[--nStack];
          nExt++;
          for(int i=0;i<Ports;i++) Emit(LowNext[Size*i+m]);
       }
       for(int i=0;i<Ports;i++)if(counts[i]>0){nEnter+=counts[i];Explore(high,i,counts[i]);}
       popcount++;
       if(popcount%200000==0)Console.WriteLine($"upper={popcount} exterior={nExt} entries={nEnter} pass={nHits} late={nLate} rejected={nKill} q={q.Count} MB={PendingBytes/1000000} t={clock.Elapsed.TotalSeconds:f1}");
    }
    Console.WriteLine($"CLOSED width={B} high={Len} upper={popcount} exterior={nExt} entries={nEnter} pass={nHits} late={nLate} rejected={nKill} reach={maxReach} t={clock.Elapsed.TotalSeconds:f1}");
 }
}
