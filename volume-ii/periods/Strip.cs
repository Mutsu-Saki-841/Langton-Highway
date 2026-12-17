using System.Diagnostics;
class Strip {
    const string W = "10110000110110000110000110100001011110000100100001111010000100001111010000101100111100110000110010110110";
    static int Width, Length, Height;
    static int Address(int s, int d) => s/2*Height+(s%2)*(1+Width/2)+d/2;
    static (int d, UInt128 mask, UInt128 ones)[] templates;
    static bool[] legal = new bool[512];
    static void Prepare() {
        if (W.Length!=104 || Length<10 || Length%2!=0 || Width%2!=0 || Length/2*Height>128) throw new Exception("Dimensions");
        for(int i=0;i<104;i++) {
            int m=1;
            for(int k=0;k<8;k++) {m=m*2+W[(i+k)%104]-'0';legal[m]=true;}
        }
        List<(int, UInt128, UInt128)> patterns = new();
        for(int off=0;off+10<=Width;off+=2) foreach(int ph in new int[]{45,55}) {
          int s=Length,d=4+off,z=1;
          UInt128 mask=0,ones=0;
          for(int i=0;i<312;i++) {
            int b=W[(i+ph)%104]-'0';
            if(s<Length) {
              UInt128 bit=UInt128.One<<Address(s,d);
              if(b==1 && (mask&bit)==0) ones|=bit;
              mask|=bit;
            }
            if(b!=0) z=-z;
            d+=z;
            if(d%2==0) z=-z;
            s+=z;
          }
          patterns.Add((4+off, mask, ones));
        }
        templates=patterns.ToArray();
    }
    static bool IsStandard(UInt128 p, int d) {
      foreach(var t in templates) if(t.d==d && (p&t.mask)==t.ones) return true;
      return false;
    }
    public static void Main(string[] args) {
       Width=int.Parse(args[0]); Length=int.Parse(args[1]); Height=Width+1;
       bool eight=args[2]=="8";
       int cap=int.Parse(args[3]);
       Prepare();
       HashSet<UInt128> seen=new(cap);
       List<UInt128> fifo=new(cap);
       long steps=0,standard=0,unknown=0;
       int maxdepth=0,head=0;
       seen.Add(0); fifo.Add(0);
       Stopwatch t=Stopwatch.StartNew();
       for(;head<fifo.Count && fifo.Count<cap;head++) {
         for(int ds=0;ds<Width;ds+=2) {
            int s=0,d=ds,z=1,f=1,n=0;
            UInt128 p=fifo[head];
            while((uint)d<=(uint)Width) {
              if(s<0) {if(seen.Add(p)) fifo.Add(p); break;}
              if(s==Length) {
                 if(IsStandard(p,d)) standard++; else {
                    if(unknown<3)Console.WriteLine($"? d{d} board{p:X} n{n}");
                    unknown++;
                 }
                 break;
              }
              UInt128 bit=UInt128.One<<Address(s,d);
              bool b=(p&bit)!=0;
              if(b && (d==0||d==Width)) break;
              if(eight){
                 f=f*2+(b?1:0);
                 if(!legal[f]) break;
                 if(f>=256) f=128+(f&127);
              }
              p^=bit;
              if(b) z=-z;
              d+=z;
              if(d%2==0) z=-z;
              s+=z;
              if(++n>=1000000)throw new Exception("depth");
            }
            maxdepth=Math.Max(n,maxdepth);
            steps+=n;
         }
       }
       Console.WriteLine($"W{Width} L{Length} eight={eight} masks={fifo.Count} processed={head} steps={steps} deep={maxdepth} std={standard} unknown={unknown} sec={t.Elapsed.TotalSeconds:f2}");
    }
}
