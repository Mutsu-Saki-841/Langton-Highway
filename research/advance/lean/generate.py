"""Produce finite hints for GuardData.lean. The kernel checks their
properties against Standard.letter. The generator need not be trusted."""
from pathlib import Path
import sys
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'local'))
from locality import W,factors,replay
def tree(d,default,i=1):
    keys=sorted(d)
    if len(keys)==1:return f'if x = {keys[0]} then {d[keys[0]]} else {default}'
    j=keys[len(keys)//2]
    indent='  '*i
    a=tree({k:v for k,v in d.items() if k<j},default,i+1)
    b=tree({k:v for k,v in d.items() if k>=j},default,i+1)
    return f'if x < {j} then\n{indent}  {a}\n{indent}else\n{indent}  {b}'
def gen():
    allowed=factors(W,14)
    m={int(x,2):'true' for x in allowed}
    p={int((W+W)[i:i+20],2):str(i) for i in range(104)}
    assert len(p)==104
    words=allowed
    for n in range(15,22):words={u+b for u in words for b in '01' if u[-13:]+b in allowed}
    exceptions=sorted(int(w,2) for w in words-factors(W,21))
    assert len(exceptions)==2
    words=words-factors(W,21)
    for n in range(22,94):words={u+b for u in words for b in '01' if u[-13:]+b in allowed}
    bad=[]
    for w in sorted(words):
        spans=[]
        for i in range(93):
            if replay(w[i:]):continue
            j=next(t for t in range(i+1,94) if not replay(w[i:t]))
            if replay(w[i+1:j]):spans.append((j-i,i,j-1))
        _,i,j=min(spans)
        bad.append(f'(0x{int(w,2):x}, {i}, {j})')
    assert len(bad)==6
    return '\n'.join([
        'import ReplayWindows','',
        '/-! Finite hints. All necessary properties are proved in Guard.lean. -/',
        'namespace Langton.Guard','',
        'def admit14 (x : Nat) : Bool :=\n  '+tree(m,'false'),'',
        'def phase (x : Nat) : Nat :=\n  '+tree(p,'104'),'',
        'def exceptional : List Nat := ['+', '.join(map(str,exceptions))+']','',
        'def impossible : List (Nat × Nat × Nat) :=\n  ['+',\n   '.join(bad)+']','',
        'end Langton.Guard',''])
if __name__=='__main__':
    f=here/'GuardData.lean'
    if '--check' in sys.argv:
        assert f.read_text(encoding='utf-8')==gen()
    else:f.write_text(gen(),encoding='utf-8',newline='\n')
