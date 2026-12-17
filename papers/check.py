"""Structural checks for the nine English volumes. Requires Python 3.10+."""
import argparse
from collections import Counter
import csv
from functools import lru_cache
from pathlib import Path
import re
from urllib.parse import unquote

from build import ROOT, VOLUMES, digest, source_digest

BOOK = ROOT.parent / "book/src"
ENV = re.compile(r"\\begin\{(defn|definition|lem|prop|thm|cor)\}(.*?)\\end\{\1\}", re.S)
GRAPHIC = re.compile(r"\\includegraphics(?:\[[^]]*\])?\{([^}]+)\}")


def require(ok, message):
    if not ok:
        raise ValueError(message)


@lru_cache(None)
def read(path):
    return path.read_text(encoding="utf-8-sig")


def sources(folder):
    files = {}

    def walk(path):
        require(path not in files, f"Repeated TeX input: {path}")
        text = re.sub(r"(?<!\\)%[^\n]*", "", read(path))
        files[path] = text
        for name in re.findall(r"\\(?:include|input)\{([^}]+)\}", text):
            if name != "../common/monograph":
                walk(folder / (name if name.endswith(".tex") else name + ".tex"))

    walk(folder / "main.tex")
    return files


def environments(files):
    return {(path, text.count("\n", 0, match.start()) + 1):
            (match[1], re.findall(r"\\label\{([^}]+)\}", match[2]))
            for path, text in files.items() for match in ENV.finditer(text)}


def location(link):
    match = re.fullmatch(r"\[([^]:]+):(\d+)\]\(([^#)]+)#L(\d+)\)", link)
    require(match and match[1] == Path(match[3]).name and match[2] == match[4], link)
    return (ROOT / match[3]).resolve(), int(match[4])


def concordance(book, english):
    rows = [[x.strip() for x in line.strip("|").split("|")]
            for line in read(ROOT / "COVERAGE.md").splitlines() if re.match(r"\| T\d{3} ", line)]
    require(len(rows) == len(book) == 233, "Source environment count changed")
    seen, targets, labels = set(), set(), set()
    volumes = dict(zip(VOLUMES, "I II III IV V VI VII VIII Handbook".split()))
    for i, (item, ch, src, desc, paper, dest, tag, status) in enumerate(rows, 1):
        orig, target = location(src), location(dest)
        label = tag.strip("`")
        require(item == f"T{i:03d}" and orig in book and target in english, item)
        folder = target[0].parent.parent
        require(paper == "Paper " + volumes[folder], f"{item} paper")
        kind, keys = book[orig]
        require(desc.startswith(f"`{kind}`") and all(f"`{k}`" in desc for k in keys[:1]), item)
        require((kind == "definition") == (status == "Definition"), item)
        require(label in english[target][1], f"{item} missing {label} inside its environment")
        seen.add(orig)
        labels.add((folder, label))
        targets.add(target)
    require(len(seen) == len(targets) == len(labels) == len(book), "Repeated source or destination")
    require(Counter(r[-1] for r in rows) == {"Rechecked": 30, "Definition": 6, "Compared": 197},
            "Review counts changed")
    print(f"PASS {len(seen)} source entries and distinct English destinations, {len(english)} English environments")


def bib(path):
    pairs = [(m[1], m[0]) for m in re.finditer(r"^@\w+\{([^,]+),.*?^}", read(path), re.M | re.S)]
    require(len(pairs) == len(dict(pairs)) == len(re.findall("^@", read(path), re.M)), path)
    return dict(pairs)


def series():
    book = sources(BOOK)
    base = environments(book)
    master = bib(ROOT / "common/master.bib")
    records, allfigs, english = set(), set(), {}
    citations = figures = pages = 0
    summary = list(csv.DictReader(read(ROOT / "build-summary.txt").splitlines()[1:], delimiter="\t"))
    require(len(VOLUMES) == len(summary) == 9, "Expected nine PDFs")
    for folder, row in zip(VOLUMES, summary):
        files = sources(folder)
        require(set(files) == set(folder.glob("sections/*.tex")) | {folder / "main.tex"}, folder)
        english.update(environments(files))
        text = "\n".join(files.values())
        names = set(GRAPHIC.findall(text)) | set(re.findall(r"\\fig\{([^}]+)\}", text))
        used = {Path(name).with_suffix(".pdf").name for name in names if not name.startswith("#")}
        require(used == {p.name for p in folder.glob("figures/*.pdf")}, f"{folder}: figures")
        figures += len(used)
        allfigs.update(used)
        cited = [k.strip() for group in re.findall(r"\\cite(?:\[[^]]*\])?\{([^}]+)\}", text)
                 for k in group.split(",")]
        local = bib(folder / "references.bib")
        require(local == {k: master[k] for k in cited}, f"{folder}: bibliography")
        records.update(local)
        citations += len(cited)
        require(row["volume"] == folder.name and row["input_sha256"] == source_digest(folder)
                and row["pdf_sha256"] == digest(folder / "main.pdf"), f"Rebuild {folder}")
        pages += int(row["pages"])
    require(set(master) == records, "Orphaned bibliography entries")
    body = {Path(n).with_suffix(".pdf").name for path, t in book.items()
            if path.name != "cover.tex" for n in GRAPHIC.findall(t) if not n.startswith("journey")}
    require(len(body) == 88 and body <= allfigs, f"Book body figures: {body - allfigs}")
    concordance(base, english)
    print(f"PASS {citations} citation keys, {len(master)} bibliography records, {figures} figures, {pages} pages")


def appendix():
    table = read(VOLUMES[-1] / "sections/06-appB-params.tex")
    actual = []
    for line in table.splitlines():
        line = line.removesuffix(r"\addlinespace[2pt]")
        if re.fullmatch(r"[\d&]+\\\\", line):
            cells = list(map(int, line[:-2].split("&")))
            require(len(cells) == 12, line)
            actual.extend(tuple(cells[i:i+3]) for i in range(0, 12, 3))
    data = csv.DictReader(read(ROOT.parent / "research/data/long-law.csv").splitlines())
    expected = [(int(row["r"]), int(row["N_j9_q0"]), int(row["d_G"])) for row in data
                if 5 <= int(row["r"]) <= 104]
    require(len(actual) == 100 and sorted(actual) == sorted(expected), "Handbook Appendix B")
    print("PASS Appendix B, r = 5..104")


def links():
    count = 0
    for path in ROOT.rglob("*.md"):
        for url in re.findall(r"\]\(([^)]+)\)", read(path)):
            if url.startswith(("https:", "http:", "mailto:")):
                continue
            name, _, anchor = unquote(url).partition("#")
            target = (path.parent / name).resolve() if name else path
            require(target.is_relative_to(ROOT.parent) and target.exists(), f"{path}: {url}")
            if anchor and target.suffix == ".md":
                headings = re.findall(r"^#+ +(.+)$", read(target), re.M)
                require(anchor in {re.sub(r"[^\w -]", "", h.lower()).replace(" ", "-")
                                   for h in headings} or anchor in re.findall(r'<a\s+(?:id|name)="([^"]+)"', read(target)), f"{path}: {url}")
            elif anchor and target.suffix != ".pdf":
                lines = re.fullmatch(r"L(\d+)(?:-L(\d+))?", anchor)
                require(lines and 1 <= int(lines[1]) <= int(lines[2] or lines[1]) <= len(read(target).splitlines()),
                        f"{path}: {url}")
            count += 1
    print(f"PASS {count} local Markdown links (PDF fragments checked only for file existence)")


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--write", action="store_true", help="Refresh papers/SHA256SUMS after checks pass")
    args = cli.parse_args()
    series()
    appendix()
    links()
    manifest = ROOT / "SHA256SUMS"
    paths = sorted(p.relative_to(ROOT).as_posix() for p in ROOT.rglob("*")
                   if p.is_file() and p != manifest and "__pycache__" not in p.parts)
    require(all(p.endswith((".pdf", ".md", ".tex", ".bib", ".py")) or p == "build-summary.txt"
                for p in paths), "Unexpected files under papers/")
    content = "".join(f"{digest(ROOT / p)}  {p}\n" for p in paths).encode()
    if args.write:
        manifest.write_bytes(content)
    require(content == manifest.read_bytes(), "papers/SHA256SUMS differs from local files")
    print(f"PASS {len(paths)} entries in papers/SHA256SUMS")


if __name__ == "__main__":
    main()
