"""Run python -B guide/check_markdown.py from the repository root.

Offline heuristics for recurring Markdown defects and the series guides.
Only simple inline links and ATX headings are supported. This does not render
Markdown or TeX, open PDFs, or check external URLs.
"""
from functools import cache
import os
from pathlib import Path
import posixpath
import re
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
GUIDES = ("README.md", "README.en.md", "guide/claims.md", "guide/related.md")
GUIDES += ("guide/README.md", "guide/history.md", "guide/roadmap.md", "guide/progress.md", "guide/open-problems.md",
           "guide/methods.md", "volume-ii/README.md", "volume-ii/VERIFICATION.md",
           "volume-ii/guide/three.md", "volume-ii/guide/claims.md", "volume-ii/guide/topics.md",
           "volume-ii/guide/sources.md", "volume-ii/paper/README.md")
BOOK_PAGES = {"book/highway.pdf": 588, "volume-ii/output/pdf/volume-II.pdf": 313,
              "volume-ii/output/pdf/three-black-cells.pdf": 21}
CODE = re.compile(r"`[^`\n]*`")
LINK = re.compile(r'\]\(\s*<?([^\s)>]+)>?\s*\)|(?:src|href)="([^"]+)"')
TABLE = re.compile(r"\s*\|(?:\s*:?-+:?\s*\|)+\s*")
INNER = re.compile(r"\\begin\{(aligned|split)\}(.*?)\\end\{\1\}", re.S)


@cache
def prose(name):
    """Blank non-math fences without shifting line numbers."""
    lines = (ROOT / name).read_text(encoding="utf-8-sig").splitlines()
    fence = None
    for i, line in enumerate(lines):
        if fence:
            if line.strip() == fence:
                fence = None
            elif math:
                continue
            lines[i] = ""
        elif match := re.match(r"^ {0,3}(`{3,}|~{3,})(.*)", line):
            fence, info = match.groups()
            math = info.strip() == "math"
            lines[i] = ""
    return lines


def markup_errors(lines):
    # In a GFM table a literal pipe must be escaped even inside a code span.
    for i, line in enumerate(lines):
        if i and TABLE.fullmatch(line):
            width = line.count("|") - 1
            for j in range(i - 1, len(lines)):
                row = lines[j].strip()
                if not row.startswith("|"):
                    break
                cells = re.split(r"(?<!\\)\|", row[1:].removesuffix("|"))
                if len(cells) != width:
                    yield j + 1, f"table has {len(cells)} cells, expected {width}"

    # GitHub treats a display inside a paragraph as ordinary dollar signs.
    marks = [i for i, l in enumerate(lines) if l == "$$"]
    if len(marks) % 2:
        yield marks[-1] + 1, "unpaired display delimiter"
    for i, j in zip(marks[::2], marks[1::2]):
        if (i and lines[i-1].strip()) or (j+1 < len(lines) and lines[j+1].strip()):
            yield i + 1, "use a math fence or separate the display from its paragraph"

    text = CODE.sub("", "\n".join(lines))
    # In a<c and b>=c+4 the middle of the inequality is a valid HTML tag.
    for m in re.finditer(r"(?<!\\)<[A-Za-z]\w* +(?:and|or) +[A-Za-z]\w*>", text):
        yield text.count("\n", 0, m.start()) + 1, f"possible HTML in inequality {m[0]}"
    for m in INNER.finditer(text):
        if tag := re.search(r"\\tag\*?\s*\{", m[2]):
            number = text.count("\n", 0, m.start(2) + tag.start()) + 1
            yield number, f"move equation tag after {m[1]}"


@cache
def anchors(name):
    found = set()
    for line in prose(name):
        found.update(re.findall(r'<a\s+(?:id|name)="([^"]+)"', line))
        if m := re.match(r"^#{1,6}\s+(.+)", line):
            slug = re.sub(r"[^\w -]", "", m[1].strip().lower()).replace(" ", "-")
            key, i = slug, 0
            while key in found:
                i += 1
                key = f"{slug}-{i}"
            found.add(key)
    return found


@cache
def length(name):
    return len((ROOT / name).read_bytes().splitlines())


def valid_fragment(name, fragment):
    if not fragment:
        return True
    if not (ROOT / name).is_file():
        return False
    if name.endswith(".pdf"):
        page = re.fullmatch(r"page=([1-9][0-9]*)", fragment)
        return bool(page) and (name not in BOOK_PAGES or int(page[1]) <= BOOK_PAGES[name])
    if m := re.fullmatch(r"L(\d+)(?:-L(\d+))?", fragment):
        return 1 <= int(m[1]) <= int(m[2] or m[1]) <= length(name)
    return name.endswith(".md") and fragment in anchors(name)


def main():
    paths = set()
    for directory, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if not d.startswith(".") and d != "node_modules"]
        paths.update((Path(directory) / f).relative_to(ROOT).as_posix() for f in dirs + files)

    docs = sorted(p for p in paths if p.endswith(".md"))
    errors = [f"{p}:{n} {msg}" for p in docs for n, msg in markup_errors(prose(p))]
    links = 0
    for guide in GUIDES:
        if guide not in paths:
            errors.append(f"missing {guide}")
            continue
        for n, line in enumerate(prose(guide), 1):
            visible = CODE.sub("", line)
            if re.search(r"[，。、（　-]\$[^$\n]+\$", visible):
                errors.append(f"{guide}:{n} separate inline math from punctuation")
            for m in LINK.finditer(visible):
                ref = m[1] or m[2]
                url = urlsplit(ref)
                if url.scheme or url.netloc:
                    continue
                links += 1
                target = posixpath.join(posixpath.dirname(guide), unquote(url.path))
                name = posixpath.normpath(target) if url.path else guide
                if name not in paths or not valid_fragment(name, unquote(url.fragment)):
                    errors.append(f"{guide}:{n} broken target {ref}")

    print(f"Checked {len(docs)} Markdown files and {links} local links from {len(GUIDES)} guides")
    if errors:
        raise SystemExit("\n".join(errors))


if __name__ == "__main__":
    main()
