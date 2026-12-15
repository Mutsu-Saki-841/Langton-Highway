"""Build the 6 by 3 diagram of exceptional translation classes in Chapter 4.

Run python -B guide/make_atlas.py to compare the book, Lean list and SVG.
Add --write to regenerate the diagram. This checks the illustration only.
"""
import argparse
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
ATLAS = HERE / "atlas.svg"


def representatives():
    """Read each mask, mass and cycle type from the Chapter 4 table in print order."""
    book = (ROOT / "book/src/families.tex").read_text(encoding="utf-8")
    table = book.split(r"\label{fam:masks}", 1)[1].split(r"\end{table}", 1)[0]
    rows = re.findall(r"^\\hx\{([0-9A-F]{4})\} & (\d+) & .*? & \$([VG])\$", table, re.M)
    masks = [int(name, 16) for name, _, _ in rows]
    if len(rows) != 18 or len(set(masks)) != 18:
        raise ValueError("Expected 18 distinct masks in the book")

    lean = (ROOT / "research/advance/lean-exclusion/ExBoxKernel.lean").read_text(encoding="utf-8")
    cases = lean.split("def cases18 ", 1)[1].split("def special ", 1)[0]
    if masks != [int(v, 16) for v in re.findall(r"0x[0-9A-Fa-f]+", cases)]:
        raise ValueError("The mask order in the book and Lean cases18 differs")
    if masks[-1] != 0x4238:
        raise ValueError("The long-cycle representative should be last")
    for mask, (_, mass, cycle) in zip(masks, rows):
        if not (mask & 0x000F and mask & 0x1111) or mask.bit_count() != int(mass):
            raise ValueError(f"Check the anchor and black-cell count of {mask:#06x}")
        if (cycle == "G") != (mask == 0x4238):
            raise ValueError(f"Unexpected cycle type for {mask:#06x}")
    return masks


def draw(masks):
    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="462" '
        'viewBox="0 0 1080 462" role="img" aria-labelledby="title desc">',
        '  <title id="title">The 18 exceptional translation classes</title>',
        '  <desc id="desc">Each lit square is an initial black cell. '
        'Read each 4 by 4 mask from the bottom left, east then north. '
        'The first 17 masks have a 116-step return word. '
        'The gold mask 0x4238 has a 2752-step return word.</desc>',
        '  <rect width="1080" height="462" rx="12" fill="#0b2230"/>',
        '  <g font-family="Consolas, Liberation Mono, monospace" font-size="24" '
        'font-weight="bold" text-anchor="middle">',
    ]
    for index, mask in enumerate(masks):
        row, col = divmod(index, 6)
        x0, y0 = 58 + 174 * col, 21 + 150 * row
        name = f"0x{mask:04X}"
        ink = "#e9be67" if mask == 0x4238 else "#f7f1df"
        svg.append(f'    <g id="mask-{name}" transform="translate({x0} {y0})">')
        for y in range(4):
            for x in range(4):
                # Lean's decoded uses x + 4*y. SVG's vertical axis points down.
                fill = ink if mask & (1 << (x + 4*y)) else "#244352"
                svg.append(f'      <rect x="{24*x}" y="{24*(3-y)}" width="21" height="21" '
                           f'rx="2" fill="{fill}"/>')
        svg.append(f'      <text x="46.5" y="121" fill="{ink}">{name}</text>')
        svg.append('    </g>')
    return "\n".join([*svg, '  </g>', '</svg>', '']).encode("utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="regenerate guide/atlas.svg")
    args = parser.parse_args()
    data = draw(representatives())
    if args.write:
        ATLAS.write_bytes(data)
    if not ATLAS.is_file() or ATLAS.read_bytes() != data:
        raise SystemExit("Atlas differs. Run python -B guide/make_atlas.py --write to refresh it.")
    print("PASS 18 masks match Chapter 4, Lean cases18 and guide/atlas.svg.")
