"""Clean Lean 4.30.0 checks for the eighteen exceptional translations.

Run --list to inspect a mode, --extract EMPTY_DIR to materialize its
sources, --part ExAllNearPart00000 for one independent native test or
--mode all for every theorem. The default sample is intentionally small.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
from contextlib import nullcontext
import hashlib
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time

import mark
import parts

HERE = Path(__file__).resolve().parent
FORMAL = HERE.parents[1] / "formal"
KERNELS = ("ExKernel", "ExRayKernel", "ExBoxKernel", "ExFastKernel", "ExFullKernel")
NATIVE = {"ExConnectedRun", "ExSample", "ExTotals", "ExNearSix", "ExNearSeven", "ExAllRays", "ExAllNear"}
GROUPS = {
    "ExNearSix": parts.near_six, "ExNearSeven": parts.near_seven,
    "ExAllRays": parts.all_rays, "ExAllNear": parts.all_near,
}
MAIN = {
    "sample": ("ExSample", "ExBandWitness"),
    "kernel": ("MainKernel",),
    "totals": ("ExTotals",),
    "six": ("ExSix",),
    "connected": ("MainConnected",),
    "rays": ("MainRays",),
    "catalogue": ("MainExclusion",),
    "all": ("ExSample", "MainTogether", "MainExclusion", "ExTotals"),
}
PURE = ("step_view same_run Guide.verified Guide.forever near_sound "
        "Mark.pump bridge_sound oneRay_sound defects_le Fast.find_sound "
        "Fast.checked_sound domain_cover "
        "White.checked White.reads White.displacement White.before_ne first_contact "
        "trichotomy").split()
PURE_LARGE = "arithmetic identify distinct_cases distinct_locations".split()
PURE_COVER = "Coverage.or_tail Coverage.locations Coverage.exclusion Coverage.necessary".split()
PURE_CORE = "SixChecks.small uniform_seven SixChecks.sharp".split()
PURE_STEP = ("hits_description special_mem place_hit Coverage.odd_skips spatial_data "
             "deep_floor locations453A prefix_mono radius_step distance_step "
             "congruent_iff same_iff shifts_complete hitTest_iff at_zero unbounded_code "
             "divergence_code").split()
PURE_SEVEN = "Ledger.synchronized Ledger.paid Ledger.family_grows".split()
GENERAL = ("report_values short_values deep_values grows_special along_special finite_iff full_iff "
           "Coverage.entry Coverage.classification Coverage.all_shapes "
           "Coverage.sharp_side Coverage.sharp_area Coverage.sharp_square_mass").split()
MORE = {
    "ExSample": "sample_ok",
    "ExTotals": "sizes_connected sizes_square sizes_catalogue",
    "ExSix": "size_data six sharp_connected",
    "MainConnected": "connected_iff seven_connected connected_classification",
    "MainTogether": "verifiedSix simultaneous_connected",
    "MainRays": "far_checked finite_classification far_reduction distant_iff tends_iff",
    "ExSpace": "Flagged.spatial values453A spatial_sharp",
    "ExProgression": "unit_values unit_lower Coverage.direction_iff Coverage.divergence_iff",
    "MainExclusion": ("verified all_enter catalogue_iff classification sharp_side sharp_area "
                      "sharp_square_mass area_minimizers mass_minimizers high_unique "
                      "off_tails ray_iff growth_iff direction_iff divergence_iff zero_step "
                      "alternation unit_odd spatial_iff radius_iff unbounded_test divergence_test "
                      "spatial_test"),
}
STANDARD = {"propext", "Classical.choice", "Quot.sound"}


def sha(p: Path) -> str:
    """Canonical UTF-8 source digest, independent of the host line ending."""
    return hashlib.sha256(p.read_text(encoding="utf-8").encode("utf-8")).hexdigest()


def core_source(name: str, text: str) -> str:
    """Delete unused declarations in the optional pure-kernel build.

    This only takes slices of original source. No statement is replaced
    by a hypothesis and no proof is weakened. The usual builds always
    use the untrimmed originals.
    """
    def omit(start, stop):
        left = text.index(start)
        right = text.index(stop, left)
        return text[:left] + text[right:]

    if name == "Standard":
        return omit("theorem dictionary_size", "theorem letter_period")
    if name == "Replay":
        return omit("namespace Replay\n", "theorem replay1176_white")
    if name == "Seven":
        text = omit("import Tail\n", "namespace Langton\n")
        return omit("theorem seven_prefix", "end Langton")
    return text


def materialize(work, roots, generators, native, part=None, projection=None):
    """Copy the transitive source closure with an optional kernel-only projection."""
    done, seen, order, groups = set(), set(), [], {}
    # Temporary directory for generated sources not selected by this run.
    with tempfile.TemporaryDirectory(dir=work) as t:
        aux = Path(t)
        mark.generate(FORMAL, aux)
        for name, gen in generators.items():
            groups[name] = gen(aux)
        shards = {s for names in groups.values() for s in names}
        if part and part not in shards:
            raise ValueError("Unrecognized shard name " + part + ". Use --mode all --list.")

        def visit(name):
            if name in done or name == "Std":
                return
            if name in seen:
                raise ValueError("Circular dependency at " + name)
            seen.add(name)
            files = [d / (name + ".lean") for d in (HERE, FORMAL, aux)
                     if (d / (name + ".lean")).is_file()]
            if len(files) != 1:
                raise ValueError(f"Expected one source for {name}, got {files}")
            src, = files
            text = src.read_text(encoding="utf-8")
            if projection:
                text = projection(name, text)
                if "native_decide" in text:
                    raise ValueError("Unexpected computation in the kernel-only mode: " + name)
            if re.search(r"\b(axiom|sorry|admit|unsafe|sorryAx|ofReduceBool|trustCompiler|"
                         r"implemented_by|extern)\b", text):
                raise ValueError("Unexpected proof mechanism in " + str(src))
            if ("native_decide" in text and src.parent != FORMAL and name not in shards
                    and name not in native):
                raise ValueError("Unexpected native check in " + str(src))
            for line in text.splitlines():
                if line.startswith("import "):
                    m = re.fullmatch(r"import ([A-Za-z][A-Za-z0-9_]*)", line.strip())
                    if not m:
                        raise ValueError("Review imports in " + str(src))
                    visit(m[1])
            if projection:
                (work / src.name).write_text(text, encoding="utf-8", newline="\n")
            else:
                shutil.copyfile(src, work / src.name)
            order.append(name)
            done.add(name)

        for name in roots:
            visit(name)
    return order, groups


def print_axioms(work, roots, required):
    text = "".join(f"import {r}\n" for r in roots)
    text += "".join("#print axioms Langton.Exclusion." + k + "\n" for k in required)
    (work / "ExAudit.lean").write_text(text, encoding="utf-8", newline="\n")


def generate(work: Path, mode: str, part: str | None = None):
    """Copy the transitive project source closure to a fresh directory."""
    roots = [part] if part else list(MAIN[mode])
    if not part and mode != "totals":
        roots.insert(0, "ExAbstract")
    order, groups = materialize(work, ["ExFullKernel", *roots], GROUPS, NATIVE, part,
                                core_source if mode == "kernel" and not part else None)
    done = set(order)

    required = [part + "_ok"] if part else list(PURE)
    if mode == "totals" and not part:
        required = []
    if not part:
        if "ExConditional" in done:
            required.extend(PURE_COVER)
        if "MainKernel" in done:
            required.extend(PURE_CORE)
        if "ExIdentity" in done:
            required.extend(PURE_LARGE + GENERAL)
        if "ExProgression" in done:
            required.extend(PURE_STEP)
        if "ExBandWitness" in done:
            required.extend(PURE_SEVEN)
        for name, labels in MORE.items():
            if name in done:
                required.extend(labels.split())
    print_axioms(work, roots, required)
    return order, groups, required


def read_axioms(report: str, required: list[str]):
    results, native = {}, set()
    for m in re.finditer(r"'([^'\n]+)' (?:depends on axioms: \[(.*?)\]|"
                         r"does not depend on any axioms)", report, re.S):
        decl, names = m.groups()
        axioms = {a.strip() for a in (names or "").split(",") if a.strip()}
        if decl in results:
            raise ValueError("Duplicate axiom report for " + decl)
        results[decl] = axioms
        for a in axioms - STANDARD:
            if "native_decide" not in a:
                raise ValueError(f"Unexpected dependency {a} in {decl}")
            native.add(a)
    for k in required:
        name = "Langton.Exclusion." + k
        if name not in results:
            raise ValueError("Missing axiom report for " + name)
        if k in PURE + PURE_LARGE + PURE_SEVEN + PURE_STEP + PURE_COVER + PURE_CORE and results[name] - STANDARD:
            raise ValueError("Unexpected computation axiom in " + name)
    return results, native


def audit(report: str, required: list[str], groups):
    results, native = read_axioms(report, required)

    def generated(key):
        return {module + "_ok" for module in [key, *groups[key]]}

    # The upper-bound results must have NO computation dependencies from
    # the positive examples, from the blank trajectory, or from any other
    # step. Require exactly the statements for their own batches.
    rays = generated("ExAllRays")
    both = rays | generated("ExAllNear")
    six = generated("ExNearSix") | {"no_special_six"}
    conn = six | generated("ExNearSeven") | {"classified_seven", "only1176"}
    limits = {
        "six": six, "sharp_connected": six, "verifiedSix": six, "simultaneous_connected": six,
        "connected_iff": conn, "seven_connected": conn, "connected_classification": conn,
        "far_checked": rays, "verified": both,
        "high_unique": both, "off_tails": both, "unit_odd": both, "sample_ok": {"sample_ok"},
    }
    for key, allowed in limits.items():
        decl = "Langton.Exclusion." + key
        if decl not in results:
            continue
        wanted = {"Langton.Exclusion." + s + "._native.native_decide.ax_1_1"
                  for s in allowed}
        actual = results[decl] - STANDARD
        if actual != wanted:
            raise ValueError(f"Changed computation dependencies in {decl}: "
                             f"extra {actual-wanted}, missing {wanted-actual}")
    return native


def library_name():
    ending = ".dll" if os.name == "nt" else ".dylib" if sys.platform == "darwin" else ".so"
    return "ExFullKernel" + ending


class Builder:
    """One clean workspace. Each shard runs in a separate Lean process."""

    kernels = KERNELS
    native_modules = NATIVE
    library = staticmethod(library_name)
    audit = staticmethod(audit)

    def __init__(self, work: Path, options):
        self.work = work
        self.opts = options
        self.kernel = getattr(options, "mode", "") == "kernel" and not options.part
        path = shutil.which(options.lean)
        if not path:
            raise FileNotFoundError("Select Lean 4.30.0 via --lean path/to/lean.")
        self.lean = Path(path).absolute()
        self.env = {**os.environ, "LEAN_PATH": str(work), "LEAN_NUM_THREADS": "1"}
        self.env.pop("LEAN_SRC_PATH", None)
        self.env["PATH"] = str(self.lean.parent) + os.pathsep + self.env.get("PATH", "")
        self.lock = threading.Lock()
        self.started = time.monotonic()
        if options.log:
            options.log.write_text("", encoding="utf-8")
        if options.timings:
            options.timings.write_text("module\tseconds\texit\tsha256_lf\n", encoding="utf-8")

    def message(self, line):
        with self.lock:
            print(line, flush=True)
            if self.opts.log:
                with self.opts.log.open("a", encoding="utf-8", newline="\n") as f:
                    print(line, file=f)

    def run(self, name, binary, *args):
        start = time.monotonic()
        p = subprocess.run([str(binary), *args], cwd=self.work, env=self.env,
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                           text=True, encoding="utf-8", errors="replace")
        seconds = time.monotonic() - start
        path = self.work / (name + ".lean")
        digest = sha(path) if path.is_file() else "-"
        out = p.stdout.strip()
        line = f"{name}  exit={p.returncode}  {seconds:.2f}s"
        self.message(line + ("\n" + out if out else ""))
        if self.opts.timings:
            with self.lock, self.opts.timings.open("a", encoding="utf-8", newline="\n") as f:
                print(f"{name}\t{seconds:.2f}\t{p.returncode}\t{digest}", file=f)
        p.check_returncode()
        if any(s in out for s in ("sorryAx", "declaration uses", "error:")):
            raise ValueError("Unexpected diagnostic in " + name)
        return out

    def version(self):
        if "version 4.30.0," not in self.run("version", self.lean, "--version"):
            raise RuntimeError("The check is pinned to Lean 4.30.0.")
        prefix = subprocess.check_output([str(self.lean), "--print-prefix"], cwd=self.work,
                                         env=self.env, text=True, encoding="utf-8").strip()
        self.bin = Path(prefix) / "bin"

    def compile(self, name: str):
        native = name in self.native_modules or "Part" in name
        memory = self.opts.worker_memory if "Part" in name else self.opts.memory
        args = ["-j1", f"-M{memory}", "-o", name + ".olean"]
        if name in self.kernels and not self.kernel:
            args.extend(["-c", name + ".c"])
        if native:
            args.append("--plugin=./" + self.library())
        return self.run(name, self.lean, *args, name + ".lean")

    def link(self):
        flags = ["-shared", "-O3"]
        if os.name != "nt":
            flags.append("-fPIC")
        leanc = self.bin / ("leanc" + self.lean.suffix)
        self.run("link", leanc, *flags, *[k + ".c" for k in self.kernels], "-o", self.library())

    def build(self, order, groups):
        completed = set()
        for name in order:
            if name in completed:
                continue
            if "Part" in name and not self.opts.part:
                group = name.split("Part")[0]
                units = groups[group]
                self.message(f"Starting {len(units)} independent {group} checks")
                with ThreadPoolExecutor(self.opts.jobs) as pool:
                    list(pool.map(self.compile, units))
                completed.update(units)
                continue
            self.compile(name)
            completed.add(name)
            if name == self.kernels[-1] and not self.kernel:
                self.link()
        if completed != set(order):
            raise ValueError("Built a different set of modules than requested.")

    def check(self, required, groups):
        native = self.audit(self.compile("ExAudit"), required, groups)
        if self.kernel and native:
            raise ValueError("A projected theorem depends on native computation.")
        self.message(f"Audited {len(required)} declarations and found {len(native)} distinct "
                     f"native computation dependencies.")
        if self.opts.replay:
            checker = self.bin / ("leanchecker" + self.lean.suffix)
            replay = self.run("replay", checker, "--fresh", "-v", "ExAudit")
            if "replaying ExAudit with --fresh" not in replay:
                raise RuntimeError("Missing replay confirmation.")
        self.message(f"PASS  elapsed={time.monotonic()-self.started:.2f}s")


def main(modes=MAIN, sources=generate, build=Builder, description=__doc__):
    p = argparse.ArgumentParser(description=description)
    p.add_argument("--mode", choices=modes, default="sample")
    p.add_argument("--part", help="only the selected native shard, overrides --mode")
    p.add_argument("--jobs", type=int, default=1, help="processes for the batches only")
    p.add_argument("--lean", default="lean")
    p.add_argument("--memory", type=int, default=2400, help="Lean -M for sequential proofs")
    p.add_argument("--worker-memory", type=int, default=800, help="Lean -M per batch process")
    p.add_argument("--tmp-root", type=Path)
    p.add_argument("--log", type=Path, help="detailed output including the full axiom report")
    p.add_argument("--timings", type=Path, help="per-module timings and source digests")
    p.add_argument("--replay", action="store_true", help="also run leanchecker --fresh")
    choice = p.add_mutually_exclusive_group()
    choice.add_argument("--list", action="store_true", help="print source hashes, no compilation")
    choice.add_argument("--extract", type=Path, help="materialize sources only in an empty directory")
    choice.add_argument("--keep", type=Path, help="build in an empty directory and keep results")
    options = p.parse_args()
    if options.jobs < 1 or min(options.memory, options.worker_memory) < 1:
        p.error("Choose positive job and memory limits.")
    keep = options.extract or options.keep
    if keep:
        keep.mkdir(parents=True, exist_ok=True)
        if any(keep.iterdir()):
            p.error("Build or extraction directory must start empty.")
        tmp = nullcontext(keep)
    else:
        tmp = tempfile.TemporaryDirectory(prefix="langton-exclusion-", dir=options.tmp_root)
    with tmp as folder:
        work = Path(folder).resolve()
        order, groups, required = sources(work, options.mode, options.part)
        if options.extract or options.list:
            for name in order + ["ExAudit"]:
                print(sha(work / (name + ".lean")), name + ".lean")
            return
        builder = build(work, options)
        builder.version()
        builder.message(f"Clean source build of {len(order)} modules, jobs={options.jobs}.")
        builder.build(order, groups)
        builder.check(required, groups)


if __name__ == "__main__":
    main()
