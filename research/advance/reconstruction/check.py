"""Short consistency checks on the shipped exact enumeration transcripts.
To regenerate the enumerations use the five C++ sources per README.md.
"""
from pathlib import Path
from bridges import need

def lines(s):
    return Path(__file__).with_name(s+'.txt').read_text(encoding='utf-8-sig').splitlines()
def table(s):
    return [tuple(map(int,w.split()))for w in lines(s)[1:]if w!='PASS']


def main():
    a=table('words');z=table('primitive')
    need([t[0]for t in a]==list(range(51)))
    need([t[0]for t in z]==list(range(1,63)))
    independent=table('renewal')
    need([t[0] for t in independent]==list(range(1,67)))
    need(independent[:len(z)]==z)
    print('two direct primitive-bridge enumerations agree 1..62')
    A=[t[1]for t in a];B=[t[2]for t in a];I=[0]+[t[1]for t in z]
    for n in range(1,63):
        b=sum(B[n-i]*I[i]for i in range(1,n+1))
        if n<len(B):need(b==B[n],('renewal',n,b,B[n]))
        else:B.append(b)
    print('renewal verified 1..50, count at 62 by renewal',B[62])
    need(all((n,A[n],B[n],I[n])==t for t in table('bridges')for n in [t[0]]))
    for n in (37,41):
        src=lines('upper'+str(n))
        x=[(int(s[1]),int(s[3])) for s in [w.split()for w in src]if s[0]=='length']
        need(x==[(j,A[j])for j in range(2,n+1)])
        need(src[-1]=='PASS')
        print('direct and forbidden counts agree 2..'+str(n),'(one-letter count 2)')
    def succeeds(n,p,q):
        return sum(I[i]*q**i*p**(n-i) for i in range(1,n+1))>p**n
    need(succeeds(62,1625,1000))
    need(succeeds(62,1625166,1000000))
    need(not succeeds(62,1625167,1000000))
    need(1599**1000*2**23 < 1625**1000)
    need(lines('upper41')[-2]=='best numerator 1656636 denominator 1000000')
    need(lines('weight37')[-2:] == ['best numerator 1599000 denominator 1000000','PASS'])
    print('finite renewal root strictly between 1.625166 and 1.625167')
    print('weighted exclusion below 1.625 by exact 1000th powers')
    print('n A B I')
    for n in (1,2,5,10,15,20,25,30,35,40,41,45,50,55,60,62):
        print(n,A[n] if n<=50 else '-',B[n],I[n])
    print('PASS')
if __name__=='__main__':main()
