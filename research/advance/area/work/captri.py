from tricx import *
def cap(z,pat):
 for x,p in ((M+D,-2),(M+C+A,-1)):
    for t in (A+T22*2,A+T22+'1000010',A+'1100001101000010',A+'1100001100001101000010'+B,'1100001101000010'+A+B,'1100001100001101000010'+B):
        pat.add((x,p,4,'^'+t))
 return z,pat
if __name__=="__main__":
 z,pat=cap(*get("tri2"));save('caps',z,pat);rawtest(z,pat)
