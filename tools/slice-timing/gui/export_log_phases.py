#!/usr/bin/env python3
"""Every "Exporting G-code" step in the GUI logs that run_gui.py keeps, split into phases.

    python3 tools/slice-timing/gui/export_log_phases.py ROOT [--out export-log-phases.jsonl]

ROOT holds one run_gui.py work directory per variant (profile_export.sh's layout: ROOT/<variant>/logs).
For each slicer log (Orca: <model>-orca-<rep>-orca.log, Prusa: <model>-prusa-<rep>.log) it finds each
finished export, in order, names it by run_gui.py's mode order (first, gcode, perimeters), and writes
one JSON row per export: run_gui.export_phases() plus
  seam_ms     first -> last "SeamPlacer:" line: seam placement, inside the setup phase
  raycast_ms  the two "raycast visibility" lines: the mesh-visibility raycast inside seam placement
Both slicers log these lines at debug level, so they need no trace log. Prints a median table per
variant, model, slicer and mode, then "export-log-phases: OK".
"""
import argparse
import json
import re
import statistics
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from run_gui import END, EXPORT_START, export_phases, log_time, ms  # noqa: E402

MODES = ("first", "gcode", "perimeters")
SEAM, RAYCAST = "SeamPlacer:", "raycast visibility of"
LOG = re.compile(r"^(?P<model>[a-z]+)-(?P<slicer>orca|prusa)-(?P<rep>\d+)(?P<orca>-orca)?\.log$")
COLS = ("export_ms", "setup_ms", "seam_ms", "raycast_ms", "layers_ms", "tail_ms", "finalize_ms", "write_ms")


def exports(lines):
    """The finished exports in lines: each a list from "Exporting G-code..." to "...finished"."""
    out, cur = [], None
    for l in lines:
        if EXPORT_START in l:
            cur = [l]
        elif cur is not None:
            cur.append(l)
            if END in l:
                out.append(cur)
                cur = None
    return out


def phases_with_seams(seg):
    p = export_phases(seg)
    seam = [log_time(l) for l in seg if SEAM in l]
    ray = [log_time(l) for l in seg if RAYCAST in l]
    p["seam_ms"] = ms(seam[0], seam[-1]) if len(seam) > 1 else None
    p["raycast_ms"] = ms(ray[0], ray[-1]) if len(ray) > 1 else None
    return p


def rows_of(root):
    for log in sorted(Path(root).glob("*/logs/*.log")):
        m = LOG.match(log.name)
        if not m or (m["slicer"] == "orca") != bool(m["orca"]):
            continue  # Orca's <run>.log is its stdout, not its log
        lines = log.read_text(encoding="utf-8", errors="replace").splitlines()
        for i, seg in enumerate(exports(lines)):
            yield {"variant": log.parent.parent.name, "model": m["model"], "slicer": m["slicer"],
                   "rep": int(m["rep"]), "mode": MODES[i] if i < len(MODES) else f"export{i}", **phases_with_seams(seg)}


def table(rows):
    groups = {}
    for r in rows:
        groups.setdefault((r["variant"], r["model"], r["slicer"], r["mode"]), []).append(r)
    s = lambda v: "—" if not v else f"{statistics.median(v):.0f}"
    out = ["| Variant | Model | Slicer | Mode | Runs | " + " | ".join(c[:-3] for c in COLS) + " |",
           "|---" * (5 + len(COLS)) + "|"]
    for k, rs in sorted(groups.items()):
        out.append(f"| {' | '.join(k)} | {len(rs)} | " +
                   " | ".join(s([r[c] for r in rs if r.get(c) is not None]) for c in COLS) + " |")
    return "\n".join(out)


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("root")
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    rows = list(rows_of(a.root))
    if a.out:
        with open(a.out, "w", encoding="utf-8") as f:
            f.writelines(json.dumps(r) + "\n" for r in rows)
    print(table(rows))
    print("export-log-phases: OK")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
