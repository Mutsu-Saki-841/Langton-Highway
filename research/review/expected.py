"""Published numerical examples, independently compared to command output."""
import json
from pathlib import Path

def require(a,b):
    if a!=b:
        raise ValueError(f'expected {b!r}, received {a!r}')

def verify(argv,text):
    path,*args=argv
    fields=text.strip().splitlines()
    if path=='output/seven.py':
        vals={'0':('anchor=(-42,-15)','E=22875 N5=466 N10=10308'),
              '1':('anchor=(-44,-17)','E=23095 N5=467 N10=10355')}
        require(tuple(fields[-2:]),vals[args[0]])
    elif path=='advance/link/twins.py':
        k=1 if args[0]=='0,1' else 0
        require(fields[0],f'k 1 H 1 P {k} mass 3946 radius 401 E 247333 N5 3623 N6 7731')
        require(fields[1:],['N_5 3623','N_6 7731','N_10 11217','N_45 15262'])
    elif path=='advance/thesis-cn/words.py':
        require([tuple(map(int,v.split())) for v in fields],[
            (1,2,2,0),(2,4,4,0),(3,8,8,0),(4,16,16,0),(5,28,27,1),
            (6,50,42,8),(7,88,59,29),(8,154,73,81),(9,262,79,183),(10,448,84,364)])
    elif path=='tools/placement.py':
        t=json.loads(text)
        require([t[k] for k in ('E','N5','N6','N10','N104','N85501','N85502','inserted')],
                [698988,8717,34964,181173,359868,698987,698988,75])
    elif path=='tools/sharp.py':
        s=json.loads(text[text.index('{'):])
        want={1663:(692076,34715,'0xB2F3',[-92,-75]),
              1664:(698988,34964,'0x4238',[-1664,-1635])}
        r=int(args[1])
        require((s['R'],s['r']),(r,6))
        require(tuple(s[k] for k in ('H','F','mask','anchor')),want[r])
    elif path=='advance/prescribe/total.py':
        t,u=map(json.loads,fields[:2])
        r,n=map(int,args[:2])
        require((t['r'],t['n']),(r,n))
        want={(56,212):(2,2,2,276,True,[]),
              (297,381637):(3,3,3,541561,True,[]),
              (463,381969):(4,3,4,711722,False,[463])}
        require((t['mass'],t['lower_bound'],t['upper_bound'],t['entry'],
                 t['minimum_proved'],u['unresolved_windows']),want[r,n])
        if '--replay' in args:
            require(json.loads(fields[2]),dict(check='PASS',steps=t['entry']+104,visited_initial=t['mass']))
    elif path=='advance/prescribe/pairs/scale.py':
        s=json.loads(text)
        require((s['r'],s['at_most_2']['change_to_next'],s['first_missed_from_955']),
                (312150,-11755,703794))
    elif path=='advance/prescribe/pairs/switches.py':
        s=json.loads(text)
        require((s['n'],s['switches_lower'],s['switches_upper']),(1872569,183837,183837))
    elif path=='advance/budget/test_checkers.py':
        require([s[15:] for s in fields if s.startswith('PASS. Rejected ')],
                ['sidecar root mismatch','finalist mismatch','missing co-winner','spurious co-winner'])
    elif path=='advance/rank/verify.py':
        require([line.split()[:3] for line in fields if line.startswith('recount ')],
            [['recount',str(r),str(v)] for r,v in zip(range(5,9),(183,447,581,685))])
    elif path=='advance/lean-nine/check.py' and args==['--list']:
        require(sum(x.endswith('.lean') for x in fields),72)
    elif path=='advance/lean-nine/check_examples.py':
        require(any('16 cells, n=17, E=1846, defective nine-starts 41,49,54,1845' in x for x in fields),True)
    elif path=='advance/lean13/inspect13.py':
        require(any('99 legal starts insufficient' in x for x in fields),True)
    elif path=='advance/reconstruction/check.py':
        require(fields, (Path(__file__).resolve().parents[1]/'advance/reconstruction/check.txt').read_text(encoding='utf8').splitlines())
    else:
        return False
    return True
