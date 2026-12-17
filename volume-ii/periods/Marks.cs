using System;
using System.Linq;
class Marks {
 const string W = "10110000110110000110000110100001011110000100100001111010000100001111010000101100111100110000110010110110";

 const int R=512,Q=1025,O=R*(Q+1);
 static int[] delta={Q,1,-Q,-1};
 static string[] heads;
 static byte[] open=new byte[Q*Q],forced=new byte[Q*Q];
 static int[] legal=new int[128];
 static int[,] trie=new int[50000,2];
 static int[] nodeHead=new int[50000];
 static int[,,] maxRise=new int[389,4,128];
 static StreamWriter writer;
 static int rootN=1,limit,first;
 static char[] bits=new char[4096];
 static long visits=0;
 static bool middle;
 static Dictionary<int,long> byDx=new();
 static void Join(int u,int x,int h,int q,int n,int dx){
    if(nodeHead[u]!=0){
       writer.WriteLine($"{first} {nodeHead[u]-1} {dx} {new string(bits,0,n)}"); if(!byDx.ContainsKey(dx)){
          Console.WriteLine($"d={dx} n={n} first={first} second={nodeHead[u]-1} word={new string(bits,0,n)}");
          byDx[dx]=0;
       }
       byDx[dx]++;
       return;
    }
    var old=forced[x];
    int mask=(old!=0?old:open[x])&legal[q];
    for(int b=0;b<=1;b++)if((mask&(1<<b))!=0&&trie[u,b]>0){
       int g=(h+1+2*b)&3;
       forced[x]=(byte)(2-b);
       Join(trie[u,b],x+delta[g],g,(2*q+b)&127,n,dx);
    }
    forced[x]=old;
 }
 static void Search(int x,int h,int q,int s,int n){
   visits++;
   if(s==2){Join(0,x,h,q,n,(x%Q-x/Q)/2);return;}
   if(n>=limit||s+maxRise[limit-n,h,q]<2)return;
   var old=forced[x];
   int mask=(old!=0?old:open[x])&legal[q];
   for(int b=0;b<=1;b++)if((mask&(1<<b))!=0){
       int g=(h+1+2*b)&3;
       forced[x]=(byte)(2-b);bits[n]=(char)('0'+b);
       Search(x+delta[g],g,(2*q+b)&127,s+(g<2?1:-1),n+1);
   }
   forced[x]=old;
 }
 static void Main(string[] args){
  writer=new StreamWriter(args[3]);
  heads=File.ReadAllLines(args[0]);
  limit=int.Parse(args[1]);middle=args[2]=="1";
  if(limit>380||W.Length!=104)throw new Exception();
  for(int x=0;x<Q*Q;x++)open[x]=(byte)(x%Q+x/Q<2*R && x!=O-Q?3:1);
  for(int i=0;i<104;i++){
    var w=(W+W).Substring(i,8);
    legal[Convert.ToInt32(w[..7],2)]|=1<<(w[7]-'0');
  }
  for(int j=0;j<heads.Length;j++) {
    int u=0;
    foreach(char c in (middle?"0000111101":"")+heads[j]){
      int b=c-'0';
      if(trie[u,b]==0)trie[u,b]=rootN++;
      u=trie[u,b];
    }nodeHead[u]=j+1;
  }
  for(int r=0;r<=limit;r++)for(int h=0;h<4;h++)for(int q=0;q<128;q++){
    int m=h==0?0:-1000;
    if(r>0)for(int b=0;b<=1;b++)if((legal[q]&(1<<b))!=0){
      int g=(h+1+2*b)&3;
      m=Math.Max(m,maxRise[r-1,g,(2*q+b)&127]+(g<2?1:-1));
    }
    maxRise[r,h,q]=m;
  }
  for(first=0;first<heads.Length;first++){
     Array.Clear(forced);
     int x=O,h=0,q=0;
     foreach(char c in heads[first]){
       int b=c-'0';
       forced[x]=(byte)(2-b);
       h=(h+1+2*b)&3;x+=delta[h];q=(2*q+b)&127;
     }
     heads[first].CopyTo(0,bits,0,heads[first].Length);
     Search(x,h,q,x/Q+x%Q-R*2,heads[first].Length);
  }
  writer.Close(); Console.WriteLine($"nodes {visits} marks {string.Join(',',byDx)}");
 }
}



