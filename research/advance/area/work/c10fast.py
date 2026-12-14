from learnfast import *
def contexts():
   pat=basic2()
   for x in (M+A+A,M+B+A,M+C+A):
    for y in (D,A+B,A+A,A+B+A,A+B+B,A+B+C):
        for q in range(4):
            if any(x==v and p==-1 and q==b and y.startswith(z)for v,p,b,z in pat):continue
            if accept(x,y,-1,q):pat.add((x,-1,q,y))
   return pat
def init10():
 z,pat=get("min11")
 pat.update(contexts())
 return z,pat
if __name__=="__main__":
 z,pat=init10()
 save("cx10",z,pat)
 rawtest(z,pat)
