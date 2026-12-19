#!/usr/bin/env python3
"""Per-layer feed rates of one G-code feature (for example the outer wall).

Reads a G-code file written by OrcaSlicer or PrusaSlicer and reports, for each
layer, the commanded feed rate of the extruding moves of the named feature(s):
minimum, maximum and length-weighted mean in mm/s, plus their total length.
It also reports a naive layer time (distance / commanded feed, every move,
no acceleration) and copies the slicer's own "estimated printing time" lines.

Layers start at ";LAYER_CHANGE" and take their height from the next ";Z:" line.
Features are the ";TYPE:<name>" comments both slicers write
("Outer wall" in OrcaSlicer, "External perimeter" in PrusaSlicer).

This is a validation aid: it reads commanded feed rates, not what a printer
does after acceleration, firmware limits or pressure advance.

Usage:
    gcode-feature-feedrates.py GCODE --feature "Outer wall" [--feature ...] [--json]
"""

import argparse
import json
import math
import re
import sys
from pathlib import Path

WORD = re.compile(r"([A-Z])([-+]?[0-9]*\.?[0-9]+)")
DURATION = re.compile(r"(\d+)\s*([dhms])")


def parse_duration(text):
    """'1h 2m 3s' -> 3723 seconds."""
    scale = {"d": 86400, "h": 3600, "m": 60, "s": 1}
    return sum(int(n) * scale[u] for n, u in DURATION.findall(text))


def _arc_length(x0, y0, x1, y1, i, j, clockwise):
    cx, cy = x0 + i, y0 + j
    r = math.hypot(i, j)
    a0 = math.atan2(y0 - cy, x0 - cx)
    a1 = math.atan2(y1 - cy, x1 - cx)
    sweep = (a0 - a1) if clockwise else (a1 - a0)
    sweep %= 2 * math.pi
    if sweep == 0:
        sweep = 2 * math.pi  # a full circle
    return r * sweep


def _new_layer(index, z):
    return {"layer": index, "z": z, "moves": 0, "length_mm": 0.0, "min_mm_s": None,
            "max_mm_s": None, "mean_mm_s": None, "naive_time_s": 0.0, "_weighted": 0.0}


def analyse(path, features):
    features = set(features)
    pos = {"X": 0.0, "Y": 0.0, "Z": 0.0, "E": 0.0}
    feed = None  # mm/min, modal
    relative_e = False
    feature = None
    layers = []
    layer = None
    estimates = []
    with open(path, encoding="utf-8", errors="replace") as handle:
        for raw in handle:
            line = raw.strip()
            if line.startswith(";"):
                if "estimated printing time" in line:
                    estimates.append(line)
                elif line.startswith(";LAYER_CHANGE"):
                    layer = _new_layer(len(layers) + 1, None)
                    layers.append(layer)
                elif line.startswith(";Z:") and layer is not None and layer["z"] is None:
                    layer["z"] = float(line[3:])
                elif line.startswith(";TYPE:"):
                    feature = line[6:].strip()
                continue
            code = line.split(";", 1)[0].strip().upper()
            if not code:
                continue
            cmd = code.split()[0]
            words = dict(WORD.findall(code[len(cmd):]))
            if cmd == "M83":
                relative_e = True
            elif cmd == "M82":
                relative_e = False
            elif cmd == "G92":
                for axis in "XYZE":
                    if axis in words:
                        pos[axis] = float(words[axis])
            elif cmd in ("G0", "G1", "G2", "G3"):
                if "F" in words:
                    feed = float(words["F"])
                new = dict(pos)
                for axis in "XYZ":
                    if axis in words:
                        new[axis] = float(words[axis])
                de = 0.0
                if "E" in words:
                    e = float(words["E"])
                    de = e if relative_e else e - pos["E"]
                    new["E"] = pos["E"] + e if relative_e else e
                if cmd in ("G2", "G3"):
                    xy = _arc_length(pos["X"], pos["Y"], new["X"], new["Y"],
                                     float(words.get("I", 0)), float(words.get("J", 0)), cmd == "G2")
                else:
                    xy = math.hypot(new["X"] - pos["X"], new["Y"] - pos["Y"])
                dist = math.hypot(xy, new["Z"] - pos["Z"])
                pos = new
                if layer is None or dist == 0 or not feed:
                    continue
                mm_s = feed / 60.0
                layer["naive_time_s"] += dist / mm_s
                if feature in features and de > 0 and xy > 0:
                    layer["moves"] += 1
                    layer["length_mm"] += xy
                    layer["_weighted"] += xy * mm_s
                    layer["min_mm_s"] = mm_s if layer["min_mm_s"] is None else min(layer["min_mm_s"], mm_s)
                    layer["max_mm_s"] = mm_s if layer["max_mm_s"] is None else max(layer["max_mm_s"], mm_s)
    for item in layers:
        weighted = item.pop("_weighted")
        if item["length_mm"] > 0:
            item["mean_mm_s"] = weighted / item["length_mm"]
    return {"file": str(path), "features": sorted(features), "layers": layers,
            "estimated_time_lines": estimates}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("gcode", type=Path)
    parser.add_argument("--feature", action="append", required=True)
    parser.add_argument("--json", action="store_true", help="print the full result as JSON")
    args = parser.parse_args(argv)
    result = analyse(args.gcode, args.feature)
    if args.json:
        json.dump(result, sys.stdout, indent=1)
        print()
        return 0

    def fmt(v):
        return "-" if v is None else f"{v:.1f}"

    print("| Layer | Z (mm) | Moves | Length (mm) | Min (mm/s) | Mean (mm/s) | Max (mm/s) | Naive layer time (s) |")
    print("|---:|---:|---:|---:|---:|---:|---:|---:|")
    for item in result["layers"]:
        print(f"| {item['layer']} | {item['z']} | {item['moves']} | {item['length_mm']:.1f} | "
              f"{fmt(item['min_mm_s'])} | {fmt(item['mean_mm_s'])} | {fmt(item['max_mm_s'])} | {item['naive_time_s']:.2f} |")
    for line in result["estimated_time_lines"]:
        print(line)
    return 0


if __name__ == "__main__":
    sys.exit(main())
