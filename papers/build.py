"""Build all nine English working papers without adding engine logs to the tree."""
from argparse import ArgumentParser
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
import os
import re
import shutil
import subprocess
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent
VOLUMES = sorted(ROOT.glob("0[1-9]-*"))


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def source_digest(folder):
    h = sha256()
    inputs = [ROOT / "common/monograph.tex", folder / "main.tex", folder / "references.bib",
              *folder.glob("sections/*.tex"), *folder.glob("figures/*.pdf")]
    for path in sorted(inputs):
        h.update((path.relative_to(ROOT).as_posix() + "\0" + digest(path) + "\n").encode())
    return h.hexdigest()


def compile_one(folder, work, cached):
    out = work / folder.name
    out.mkdir(parents=True, exist_ok=True)
    args = ["tectonic", "--keep-logs", "--outdir", str(out)]
    if cached:
        args.append("--only-cached")
    env = dict(os.environ, SOURCE_DATE_EPOCH="1797292800")
    if os.name == "nt" and not env.get("FONTCONFIG_FILE"):
        cfg = out / "fonts.conf"
        fonts = (Path(os.environ["WINDIR"]) / "Fonts").as_posix()
        cfg.write_text(f'<fontconfig><dir>{fonts}</dir><cachedir>{out.as_posix()}</cachedir></fontconfig>',
                       encoding="utf-8")
        env["FONTCONFIG_FILE"] = str(cfg)
    with (out / "console.txt").open("wb") as log:
        run = subprocess.run(args + ["main.tex"], cwd=folder, env=env, stdout=log, stderr=subprocess.STDOUT)
    if run.returncode:
        print((out / "console.txt").read_text(encoding="utf-8", errors="replace")[-1600:])
        raise RuntimeError(f"{folder.name}: Tectonic failed")
    text = (out / "main.log").read_text(encoding="utf-8", errors="replace")
    pages = re.search(r"Output written on .*?\((\d+) pages?", text)
    issues = re.findall(r"^.*(?:Warning:|Overfull \\[hv]box|Missing character:|^!).*$", text, re.M)
    if not pages or issues:
        print(folder.name, (pages and pages[1]), *issues[:20], sep="\n")
        raise RuntimeError(f"{folder.name}: check final TeX log")
    underfull = len(re.findall(r"^Underfull \\[hv]box", text, re.M))
    print(folder.name, pages[1], "pages,", underfull, "underfull boxes", flush=True)
    return f"{folder.name}\t{pages[1]}\t{underfull}\t{source_digest(folder)}\t{digest(out / 'main.pdf')}"


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("--logs", type=Path, help="Keep logs and a second PDF set in an external directory.")
    cli.add_argument("--cached", action="store_true", help="Use only cached TeX resources.")
    cli.add_argument("--jobs", type=int, default=1)
    cli.add_argument("--check", action="store_true", help="Compare output hashes without replacing PDFs.")
    args = cli.parse_args()
    if args.logs and (args.logs.resolve() == ROOT.parent or ROOT.parent in args.logs.resolve().parents):
        cli.error("Choose a log directory outside the repository.")
    if len(VOLUMES) != 9:
        raise RuntimeError("Expected nine volume directories")
    version = subprocess.check_output(["tectonic", "--version"], text=True).strip()
    with TemporaryDirectory() as tmp, ThreadPoolExecutor(max_workers=args.jobs) as pool:
        work = args.logs.resolve() if args.logs else Path(tmp)
        jobs = [pool.submit(compile_one, f, work, args.cached) for f in VOLUMES]
        lines = [job.result() for job in jobs]
        if args.check:
            different = [f.name for f in VOLUMES if digest(work / f.name / "main.pdf") != digest(f / "main.pdf")]
            if different:
                raise SystemExit("PDF bytes differ for " + ", ".join(different))
            return
        for f in VOLUMES:
            shutil.copyfile(work / f.name / "main.pdf", f / "main.pdf")
        header = [version, "volume\tpages\tunderfull_boxes\tinput_sha256\tpdf_sha256"]
        (ROOT / "build-summary.txt").write_bytes(("\n".join(header + lines) + "\n").encode())


if __name__ == "__main__":
    main()
