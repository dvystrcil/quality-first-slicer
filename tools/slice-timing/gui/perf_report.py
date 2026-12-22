#!/usr/bin/env python3
"""Cut each perf record that run_gui.py --perf made into the export phases the slicer's log names.

    python3 tools/slice-timing/gui/perf_report.py ROOT --symfs DIR --out OUT [--make-symfs]

ROOT holds run_gui.py work directories (ROOT/<variant>/gui-runs.jsonl and logs/). For every row with a
perf_data file, the slicer log of that GUI gives the row's "Exporting G-code" step (the Nth finished
export, N counted over that GUI's earlier rows that sliced) and, inside it, these windows (the log's
wall clock, moved to perf's CLOCK_MONOTONIC sample times by the row's perf_clock_offset):
  export    "Exporting G-code..." -> "Exporting G-code finished"
  setup     "Exporting G-code..." -> first "Exported layer" (trace log only)
  seam      first -> last "SeamPlacer:" line, inside setup
  raycast   the two "raycast visibility" lines, inside seam
  layers    first -> last "Exported layer" (trace log only): the per-layer G-code pipeline
  finalize  "Start processing gcode" -> "Finished processing gcode"
For each window it runs perf report twice, flat (-g none) and sorted by symbol: self time
(OUT/<variant>-<run>.<phase>.self.txt) and with children (….children.txt), and counts the samples
(perf script). OUT/perf-summary.json has, per run and window, window_ms, samples, cpu_ms (samples /
frequency) and the top entries of both reports, and under "median" each function's median share per
model and window (aggregate()); --reaggregate recomputes that part alone. Percentages are of the samples in the window, over
every thread of the slicer: CPU time, not wall time. Prints the top self entries per window, then
"perf-report: OK".

The Flathub binaries are stripped, so symbols come from --symfs: a directory laid out like the sandbox
holding only /app/bin/orca-slicer. --make-symfs builds it: the app binary merged with its .Debug
extension by eu-unstrip (Orca's binary has a .gnu_debuglink but no build ID, so perf cannot find the
debug file on its own). About 800 MB: keep it off a tmpfs. Library frames (libc, wx) stay addresses;
see make_symfs for why the libraries are left out. PERF picks the perf binary.
"""
import argparse
import json
import os
import re
import statistics
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from export_log_phases import RAYCAST, SEAM, exports  # noqa: E402
from run_gui import (END, EXPORT_START, LAYER, ORCA_APP, PRUSA_APP, PROC_END, PROC_START,  # noqa: E402
                     log_time, ms)

FREQ = 999  # run_gui.perf_cmd's default
PHASES = ("export", "setup", "seam", "raycast", "layers", "finalize")
ROW = re.compile(r"^\s+(?P<pct>\d+\.\d+)%(?:\s+(?P<self>\d+\.\d+)%)?\s+(?:\[[.k]\]\s+)?(?P<sym>\S.*)$")
DASHES = re.compile(r"(?:\s{2,}-)+$")  # perf report --time's empty trailing columns
APPS = {"orca": (ORCA_APP, "orca-slicer"), "prusa": (PRUSA_APP, "prusa-slicer")}


def windows(seg):
    """{phase: (start, end)} in epoch seconds for one export segment; a phase whose markers are
    missing is left out."""
    t = lambda needle: [log_time(l) for l in seg if needle in l]
    out = {}

    def put(name, a, b):
        if a is not None and b is not None:
            out[name] = (a, b)
    start, end, layer = t(EXPORT_START), t(END), t(LAYER)
    seam, ray = t(SEAM), t(RAYCAST)
    put("export", start[0] if start else None, end[-1] if end else None)
    if layer:
        put("setup", start[0] if start else None, layer[0])
        put("layers", layer[0], layer[-1])
    if len(seam) > 1:
        put("seam", seam[0], seam[-1])
    if len(ray) > 1:
        put("raycast", ray[0], ray[-1])
    p0, p1 = t(PROC_START), t(PROC_END)
    put("finalize", p0[0] if p0 else None, p1[0] if p1 else None)
    return out


def time_arg(win):
    return f"{win[0]:.6f},{win[1]:.6f}"


def parse_report(text):
    """perf report --stdio -g none rows: [{"pct", "sym"}] for a self report, plus "self" for one with
    --children (its two columns are children and self)."""
    rows = []
    for l in text.splitlines():
        if l.startswith("#"):
            continue
        l = l.rstrip()  # perf pads each line to the longest symbol: up to 18 000 spaces here
        l = DASHES.sub("", l).rstrip() if l.endswith("-") else l
        m = ROW.match(l)
        if not m:
            continue
        r = {"pct": float(m["pct"])}
        if m["self"] is not None:
            r["self"] = float(m["self"])
        r["sym"] = m["sym"]
        rows.append(r)
    return rows


def clip(text, width=400):
    """Every line cut to width: the saved reports keep the numbers without 18 000-character names."""
    return "".join(l[:width] + "\n" for l in text.splitlines())


def short(sym):
    """A symbol without its return type, template arguments, ABI tag and parameters, for tables."""
    out, depth = [], 0
    for c in sym.replace("operator()", "operator\0").replace("(anonymous namespace)", "{anon}"):
        if c in "<(":
            depth += 1
        elif c in ">)":
            depth -= 1
        elif depth == 0:
            out.append(c)
    s = re.sub(r"\[abi:\w+\]", "", "".join(out)).strip()
    s = re.sub(r"(\s+(const|volatile|&|&&))+$", "", s)  # qualifiers after the parameters
    s = s.split(" ")[-1] if " " in s else s
    return s.replace("operator\0", "operator()")


def aggregate(runs, kind):
    """{(model, phase): {short name: {"median_pct", "runs"}}} over the runs' KIND ("self" or
    "children") entries. Entries with the same short name add up in a self report and take the
    largest in a children report (a recursive or nested function appears once per level there).
    A function missing from a run (under the report's percent limit) counts as 0 in that run;
    "runs" is how many runs list it."""
    per = {}
    for r in runs:
        for phase, p in r["phases"].items():
            seen = {}
            for e in p.get(kind, []):
                k = short(e["sym"])
                seen[k] = seen.get(k, 0.0) + e["pct"] if kind == "self" else max(seen.get(k, 0.0), e["pct"])
            per.setdefault((r["model"], phase), []).append(seen)
    out = {}
    for key, seens in per.items():
        names = {n for s in seens for n in s}
        out[key] = {n: {"median_pct": round(statistics.median([s.get(n, 0.0) for s in seens]), 2),
                        "runs": sum(n in s for s in seens)} for n in names}
    return out


def medians(runs):
    return {kind: {f"{m} {ph}": dict(sorted(v.items(), key=lambda kv: -kv[1]["median_pct"]))
                   for (m, ph), v in aggregate(runs, kind).items()} for kind in ("self", "children")}


def perf():
    return os.environ.get("PERF", "perf")


def report(data, symfs, win, children):
    cmd = [perf(), "report", "-i", str(data), "--symfs", str(symfs), "--stdio", "-g", "none", "--sort", "symbol",
           "--percent-limit", "0.3", "--time", time_arg(win), "--children" if children else "--no-children"]
    return subprocess.run(cmd, capture_output=True, text=True, check=True).stdout


def samples(data, win):
    cmd = [perf(), "script", "-i", str(data), "-F", "tid", "--time", time_arg(win)]
    out = subprocess.run(cmd, capture_output=True, text=True, check=True).stdout
    return sum(1 for l in out.splitlines() if l.strip())


def runs(root):
    """(variant dir, row, export index) for every row with perf data."""
    for w in sorted(Path(root).glob("*/gui-runs.jsonl")):
        sliced = {}
        for l in w.read_text().splitlines():
            r = json.loads(l)
            key = (r["model"], r["slicer"], r["rep"])
            if r.get("perf_data"):
                yield w.parent, r, sliced.get(key, 0)
            if r.get("rc") in (0, 2, 3):
                sliced[key] = sliced.get(key, 0) + 1


def slicer_log(wdir, r):
    run = f"{r['model']}-{r['slicer']}-{r['rep']}"
    return wdir / "logs" / (f"{run}-orca.log" if r["slicer"] == "orca" else f"{run}.log")


def make_symfs(symfs, slicer):
    """symfs/app/bin/<binary>: the app's binary merged with its .Debug extension's debug file. Nothing
    else: with links to the app's lib/ and the runtime's /usr in symfs, perf's DWARF unwinding lost the
    callers (GCode::process_layer dropped out of the children reports), so library frames stay
    addresses and only the slicer's own functions get names."""
    app, binary = APPS[slicer]
    info = lambda ref: subprocess.run(["flatpak", "info", "-l", ref], capture_output=True, text=True,
                                      check=True).stdout.strip() + "/files"
    files, debug = Path(info(app)), Path(info(app + ".Debug"))
    (symfs / "app" / "bin").mkdir(parents=True, exist_ok=True)
    merged = symfs / "app" / "bin" / binary
    if not merged.exists():
        subprocess.run(["eu-unstrip", "-o", str(merged), str(files / "bin" / binary),
                        str(debug / "bin" / f"{binary}.debug")], check=True)


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("root")
    ap.add_argument("--symfs", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--make-symfs", action="store_true", help="build --symfs first (Orca)")
    ap.add_argument("--reaggregate", action="store_true",
                    help="re-read OUT's text reports and recompute OUT/perf-summary.json (no perf runs)")
    a = ap.parse_args(argv)
    symfs, out = Path(a.symfs), Path(a.out)
    if a.reaggregate:
        doc = json.loads((out / "perf-summary.json").read_text())
        for r in doc["runs"]:  # the saved text reports, where present, are the full lists
            name = f"{r['variant']}-{r['model']}-{r['slicer']}-{r['rep']}-{r['mode']}"
            for phase, p in r["phases"].items():
                for kind in ("self", "children"):
                    f = out / f"{name}.{phase}.{kind}.txt"
                    if f.is_file():
                        p[kind] = parse_report(f.read_text())
        doc["median"] = medians(doc["runs"])
        (out / "perf-summary.json").write_text(json.dumps(doc, indent=1) + "\n")
        print("perf-report: OK")
        return 0
    if a.make_symfs:
        make_symfs(symfs, "orca")
    out.mkdir(parents=True, exist_ok=True)
    summary = []
    for wdir, r, n in runs(a.root):
        name = f"{wdir.name}-{r['model']}-{r['slicer']}-{r['rep']}-{r['mode']}"
        segs = exports(slicer_log(wdir, r).read_text(encoding="utf-8", errors="replace").splitlines())
        if n >= len(segs):
            raise SystemExit(f"{name}: export {n + 1} not in {slicer_log(wdir, r)} ({len(segs)} found)")
        data = wdir / "logs" / r["perf_data"]
        phases = {}
        off = r.get("perf_clock_offset", 0.0)
        for phase, (t0, t1) in windows(segs[n]).items():
            win = (t0 - off, t1 - off)
            entry = {"window_ms": ms(*win), "samples": samples(data, win)}
            entry["cpu_ms"] = round(entry["samples"] * 1000 / FREQ)
            for kind in ("self", "children"):
                text = report(data, symfs, win, kind == "children")
                (out / f"{name}.{phase}.{kind}.txt").write_text(clip(text))
                entry[kind] = parse_report(text)  # every entry over --percent-limit 0.3
            phases[phase] = entry
        summary.append({"variant": wdir.name, "model": r["model"], "slicer": r["slicer"], "rep": r["rep"],
                        "mode": r["mode"], "perf_data": r["perf_data"], "phases": phases})
        for phase in PHASES:
            if phase in phases:
                p = phases[phase]
                print(f"\n{name} {phase}: {p['window_ms']} ms wall, {p['samples']} samples (~{p['cpu_ms']} ms CPU)")
                for e in p["self"][:8]:
                    print(f"  {e['pct']:6.2f}%  {short(e['sym'])}")
    (out / "perf-summary.json").write_text(json.dumps({"freq": FREQ, "runs": summary, "median": medians(summary)}, indent=1) + "\n")
    print("perf-report: OK")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
