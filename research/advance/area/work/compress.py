from allfold import *
def compress():
 pres={tuple(x):counts(*x) for x in json.loads((P/'profiles.json').read_text())}
 sizes=Counter()
 chosen=set()
 remaining={}
 for k in range(15,105):
    for r in range(k+1,180 if k<=20 else 106):
       val=max(Q(v[r],v[k])for v in pres.values())
       win=[key for key,v in pres.items()if val==Q(v[r],v[k])]
       if len(win)==1:chosen.add(win[0])
       remaining[k,r]=set(win)
       sizes[len(win)]+=1
 while True:
    yet={pair:set(w)for pair,w in remaining.items()if not(w&chosen)}
    if not yet:break
    n=Counter(u for z in yet.values()for u in z)
    chosen.add(n.most_common(1)[0][0])
 final=sorted(chosen,key=lambda e:(len(e[0]),e[0],e[1]))
 print(len(pres),len(final),sizes)
 for a,key in enumerate(final):
    vs=pres[key];w,j=key
    print(a,len(w),j,*(vs[k] for k in [14,15,16,17,18,19,20,21,104,179]),'n',sum(key in e for e in remaining.values()))
 (P/'final.json').write_text(json.dumps(final))
if __name__=='__main__':compress()
