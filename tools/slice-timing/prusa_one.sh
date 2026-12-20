#!/bin/sh
# prusa_one.sh MODEL SCALE OUT [startup]  (runs inside gpu-batch-prusaslicer; prints one JSON line)
# A cold CLI slice of the STL with the same settings as the Orca presets, mirrored in
# ../base-comparison-slice/prusa_args.txt. PrusaSlicer's CLI has no slicing cache to reuse.
set -u
model=$1; scale=$2; out=$3; mode=${4:-cold}; export HOME=/tmp
mkdir -p "$out"
pct=$(awk "BEGIN{print $scale*100}")%
t0=$(date +%s%N)
# prusa_args.txt writes --bed-shape with spaces, which the native CLI splits; give it the x-form instead.
if [ "$mode" = startup ]; then   # load the config and the STL, print its info, no slicing
  prusa-slicer --datadir /tmp/dd $(grep -v -- --bed-shape /args/prusa_args.txt) --bed-shape 0x0,235x0,235x235,0x235 \
    --scale "$pct" --info "$model" > "$out/log.txt" 2>&1
else
  prusa-slicer --datadir /tmp/dd $(grep -v -- --bed-shape /args/prusa_args.txt) --bed-shape 0x0,235x0,235x235,0x235 --scale "$pct" --center 117.5,117.5 \
    --export-gcode --output "$out/plate_1.gcode" "$model" > "$out/log.txt" 2>&1
fi
rc=$?
ms=$(( ($(date +%s%N) - t0) / 1000000 ))
g=$(ls "$out"/*.gcode 2>/dev/null | head -1)
echo "{\"slicer\":\"prusa\",\"mode\":\"$mode\",\"rc\":$rc,\"wall_ms\":$ms,\"gcode\":\"${g#/o/}\"}"
