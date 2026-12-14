from shortfit import *
M="01000010"
B="010000111101000010"; C="1111000010010000111101000010"; D="1100111100110000110010110110101100001101000010"; A="000111101000010"
E="1100111100110000110010110110101100001101100001100001101000010"
L=dict(A=A,B=B,C=C,D=D,E=E)
def expand(p):
 return ''.join(L[k] for k in p)
def counts(w,h=0):
 return tuple([i-h for i in range(len(w)-j+1)if w[i:i+j]not in F[j]]for j in (9,10,11,12))
def parse(w):
 p='';x=w.find(M)
 ans=''
 if x<0:return w
 ans=w[:x]
 while x>=0:
    y=w.find(M,x+1)
    if y<0: break
    bit=w[x+len(M):y+len(M)]
    char=next((k for k,v in L.items()if v==bit),'['+bit+']')
    ans+=char;x=y
 return ans+';'+w[x+len(M):]
if __name__=='__main__':
 for p in ('BB','DB','CCDC','CCDB','CCCDBCC','CCCDBCCCDBCC','AAB','DBA','DBB','BCD','BCDC','ABA','ABC','CDBDB','DBD','DCDB'):
    z=M+expand(p)
    print(p,replay(z) and replay(z)[0],counts(z),parse(z))
 for s in (P/'shortmax.log').read_text().splitlines():
    if s.startswith('witness'): print(parse(s.split("'")[1]))

