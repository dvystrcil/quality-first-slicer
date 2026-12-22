#!/usr/bin/env python3
"""Summarize GUI reslice runs (gui-runs.jsonl from run_gui.py, one JSON object per slice).

    python3 tools/slice-timing/gui/summarize_gui.py gui-runs.jsonl [--json gui-summary.json]

Prints a Markdown table per model, slicer and mode (first, gcode, perimeters) with the median and
range of each time, then each reslice as a share of the first slice, then Orca's median over
Prusa's per mode, then "slice-timing-gui: OK". A row with a non-zero rc is counted in "failed" and
left out of the times. Rows that carry export phases (run_gui.py) also get an "Export phases"
table per variant; the other tables use only the "base" rows (unchanged presets).
"""
import argparse
import json
import statistics
import sys

METRICS = ("wall_ms", "engine_ms", "preview_ms")
MODES = ("first", "gcode", "perimeters")


def stats(values):
    v = sorted(x for x in values if x is not None)
    return {"median": statistics.median(v), "min": v[0], "max": v[-1]} if v else None


def summarize(rows):
    groups = {}
    for r in rows:
        groups.setdefault((r["model"], r["slicer"], r["mode"]), []).append(r)
    out = {}
    for key, rs in groups.items():
        ok = [r for r in rs if r["rc"] == 0]
        g = {"n": len(rs), "failed": len(rs) - len(ok),
             "distinct_gcode": len({r.get("gcode_sha") for r in ok if r.get("gcode_sha")})}
        for m in METRICS:
            g[m] = stats(r.get(m) for r in ok)
        out[key] = g
    return out


PHASES = ("export_ms", "setup_ms", "layers_ms", "tail_ms", "generate_ms", "finalize_ms", "write_ms")


def phases(rows):
    """{(model, slicer, variant, mode): {"n": ok rows, phase: median ms or None}} for rows that carry
    run_gui.py's export phases. A row without "variant" ran the unchanged presets: "base"."""
    groups = {}
    for r in rows:
        if r["rc"] == 0 and r.get("phases"):
            groups.setdefault((r["model"], r["slicer"], r.get("variant", "base"), r["mode"]), []).append(r["phases"])
    out = {}
    for key, ps in groups.items():
        g = {"n": len(ps)}
        for name in PHASES:
            v = [p[name] for p in ps if p.get(name) is not None]
            g[name] = statistics.median(v) if v else None
        out[key] = g
    return out


def phase_table(ph):
    s = lambda x: "—" if x is None else f"{x:.0f}"
    lines = ["| Model | Slicer | Variant | Mode | Runs | Export | Setup | Layers | Tail | Generate | Finalize | Write |",
             "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for (m, sl, var, mode), g in sorted(ph.items()):
        lines.append(f"| {m} | {sl} | {var} | {mode} | {g['n']} | " + " | ".join(s(g[p]) for p in PHASES) + " |")
    return "\n".join(lines)


def _median(summary, key, metric="wall_ms"):
    g = summary.get(key)
    return g[metric]["median"] if g and g[metric] else None


def reslice_share(summary, metric="wall_ms"):
    """{(model, slicer): {mode: reslice median / first-slice median}} for the two reslice modes."""
    out = {}
    for model, slicer in sorted({k[:2] for k in summary}):
        first = _median(summary, (model, slicer, "first"), metric)
        if not first:
            continue
        shares = {m: round(_median(summary, (model, slicer, m), metric) / first, 3)
                  for m in MODES[1:] if _median(summary, (model, slicer, m), metric) is not None}
        if shares:
            out[(model, slicer)] = shares
    return out


def orca_over_prusa(summary, metric="wall_ms"):
    """{(model, mode): Orca median / Prusa median}; above 1 means Orca took longer."""
    out = {}
    for model, mode in sorted({(k[0], k[2]) for k in summary}):
        o, p = _median(summary, (model, "orca", mode), metric), _median(summary, (model, "prusa", mode), metric)
        if o is not None and p:
            out[(model, mode)] = round(o / p, 3)
    return out


def table(summary):
    s = lambda x: "—" if x is None else f"{x / 1000:.2f}"
    rng = lambda g: "—" if g is None else f"{s(g['min'])}–{s(g['max'])}"
    med = lambda g: s(g["median"]) if g else "—"
    lines = ["| Model | Slicer | Mode | Runs | Failed | Ctrl+R → G-code (s) | Range (s) | Engine (s) | Ctrl+R → preview (s) | Distinct G-code |",
             "|---|---|---|---|---|---|---|---|---|---|"]
    order = {m: i for i, m in enumerate(MODES)}
    for (m, sl, mode), g in sorted(summary.items(), key=lambda kv: (kv[0][0], kv[0][1], order.get(kv[0][2], 9))):
        lines.append(f"| {m} | {sl} | {mode} | {g['n']} | {g['failed']} | {med(g['wall_ms'])} | {rng(g['wall_ms'])} | "
                     f"{med(g['engine_ms'])} | {med(g['preview_ms'])} | {g['distinct_gcode']} |")
    return "\n".join(lines)


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("runs")
    ap.add_argument("--json")
    a = ap.parse_args(argv)
    with open(a.runs, encoding="utf-8") as f:
        rows = [json.loads(l) for l in f if l.strip()]
    summary = summarize([r for r in rows if r.get("variant", "base") == "base"])  # variants: phases only
    shares, ratio = reslice_share(summary), orca_over_prusa(summary)
    print(table(summary))
    ph = phases(rows)
    if ph:
        print("\nExport phases, median ms:\n" + phase_table(ph))
    for (model, slicer), v in shares.items():
        print(f"{model} {slicer}: reslice / first = " + ", ".join(f"{m} {x}" for m, x in v.items()))
    for (model, mode), x in ratio.items():
        print(f"{model} {mode}: orca / prusa = {x}")
    if a.json:
        with open(a.json, "w", encoding="utf-8") as f:
            json.dump({"groups": [dict(zip(("model", "slicer", "mode"), k), **v) for k, v in sorted(summary.items())],
                       "reslice_share_of_first": [{"model": m, "slicer": s, **v} for (m, s), v in shares.items()],
                       "orca_over_prusa": [{"model": m, "mode": md, "ratio": x} for (m, md), x in ratio.items()],
                       "export_phases": [dict(zip(("model", "slicer", "variant", "mode"), k), **v) for k, v in sorted(ph.items())]},
                      f, indent=2)
            f.write("\n")
    print("slice-timing-gui: OK")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
