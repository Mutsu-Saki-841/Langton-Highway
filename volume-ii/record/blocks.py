"""Optional C specialisation of deterministic stretches of the 8-gram graph.

Run 'python -B blocks.py DIRECTORY'.  The two C files work without these
generated headers.  Enabling USE_BLOCKS only shortens their inner loops.
"""
from pathlib import Path
from collections import defaultdict
import sys

W = ("1011000011011000011000011010000101111000010010000111101000010000"
     "1111010000101100111100110000110010110110")
STEP = ((0,1),(1,0),(0,-1),(-1,0))
right = defaultdict(set)
for i in range(104):
    word = (W*2)[i:i+8]
    right[word[:-1]].add(word[-1])
branch = sorted(s for s in right if len(right[s]) == 2)


def stretch(start, bit):
    state, bits = start[1:] + bit, bit
    while len(right[state]) == 1:
        bits += next(iter(right[state]))
        state = state[1:] + bits[-1]
        if len(bits) > 7:
            raise ArithmeticError("unexpected chain")
    return state, bits


def emit(path, turns):
    def index(state):
        return int(state, 2) + (0 if turns else 128)

    def label(state):
        return "block_" + str(index(state))

    def declaration(state):
        return f"static void {label(state)}(int t,int z,int h,int c)"

    def position(x, y):
        return "z" + (f"+({x})*dx" if x else "") + (f"+({y})*dy" if y else "")

    board, letters, move = (("board", "bits", "step") if turns
                             else ("expected", "word", "move"))
    budget, counted, single = (("COST", "nodes", "visit") if turns
                                else ("budget", "visits", "extend"))
    lines = []
    add = lines.append

    def stop_at(i):
        statements = f"{counted}+={i}; "
        if i:
            statements += f"if (deepest<t+{i}) deepest=t+{i}; "
            if turns:
                statements += f"if (death<t+{i}) death=t+{i}; "
        return statements+"return;"

    def emit_edge(state, bit):
        nxt, bits = stretch(state, bit)
        x = y = h = 0
        known, sites = {}, []
        add(f"static inline void edge_{index(state)}_{bit}(int t,int z,int h,int c) {{")
        if len(bits) > 1:
            add(f"    int dx={move}[(h+1)%4],dy={move}[h];")
        for i, letter in enumerate(bits):
            sites.append(position(x, y))
            if (x,y) not in known:
                name = f"z{i}" if i else "z"
                if i:
                    add(f"    int {name}={position(x,y)};")
                add(f"    int a{i}={board}[{name}];")
                if letter == "0":
                    bad = f"a{i}==2"
                else:
                    guard = f"c=={budget}"
                    if not turns:
                        guard += f" || !maybe_black[{name}]"
                    bad = f"a{i}==1 || (!a{i} && ({guard}))"
                add(f"    if ({bad}) {{{stop_at(i)}}}")
                if letter == "1":
                    add(f"    c+=!a{i};")
                known[x,y] = (i, name, 2-int(letter))
            else:
                j, name, expected = known[x,y]
                if int(letter)+1 != expected:
                    add(f"    {stop_at(i)} }}")
                    return
                known[x,y] = (j, name, 2-int(letter))
            h = (h+1+2*int(letter)) % 4
            u, v = STEP[h]
            x, y = x+u, y+v
        for _, name, expected in known.values():
            add(f"    {board}[{name}]={expected};")
        if turns:
            for i, site in enumerate(sites):
                add(f"    sites[HISTORY+phase+t+{i}]={site};")
        add(f'    memcpy({letters}+t,"{bits}",{len(bits)});')
        add(f"    {counted}+={len(bits)-1};")
        end = position(x,y) if len(bits)>1 else f"z+{move}[(h+{h})%4]"
        add(f"    {label(nxt)}(t+{len(bits)},{end},(h+{h})%4,c);")
        for i, name, _ in known.values():
            add(f"    {board}[{name}]=a{i};")
        add("}")

    add(f"static void {single}(int t,int z,int h,int code,int c);")
    for state in branch:
        add(declaration(state)+";")
    for state in branch:
        for bit in "01":
            emit_edge(state, bit)
        add(declaration(state)+" {")
        add(f"    if (t>=720) {{{single}(t,z,h,{index(state)},c); return;}}")
        if turns:
            # Every queried position is at most six steps from the block start.
            add("    int lower=z/Q-z%Q-6; if(lower<low) low=lower;")
        add(f"    ++{counted};")
        add("    if (t>deepest) deepest=t;")
        for bit in "01":
            add(f"    edge_{index(state)}_{bit}(t,z,h,c);")
        add("}")
    add("static int compressed(int t,int z,int h,int code,int c) {")
    if not turns:
        add("    if(t<=SPLIT) return 0;")
    add("    if(t>=720) return 0;")
    add("    switch(code){")
    for state in branch:
        add(f"       case {index(state)}: {label(state)}(t,z,h,c); return 1;")
    add("       default:return 0;")
    add("    }")
    add("}")
    path.write_text("\n".join(lines)+"\n", encoding="ascii")


if __name__ == "__main__":
    root = Path(sys.argv[1]) if len(sys.argv)>1 else Path(".")
    emit(root / "front-blocks.inc", False)
    emit(root / "turn-blocks.inc", True)
    lengths = [len(stretch(s, b)[1]) for s in branch for b in "01"]
    print(len(branch), "branch states,", len(lengths), "edges, maximum length", max(lengths))
