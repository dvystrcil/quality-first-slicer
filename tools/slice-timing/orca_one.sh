#!/bin/sh
# orca_one.sh MODE MODEL SCALE OUT [CACHE]  (runs inside gpu-batch-orcaslicer; prints one JSON line)
#   startup : load presets and the STL, write a 3MF, no slicing: the fixed cost in every cold run
#   cold    : slice the STL with the Neptune 4 Pro fixture presets, a fresh process (what a CLI user gets)
#   project : build a 3MF from the STL first (not timed), then time slicing that 3MF
#   export  : slice the 3MF and write Orca's slicing cache to CACHE (--export-slicedata)
#   cached  : slice the 3MF reusing CACHE (--load-slicedata); Orca refuses it for a bare STL (rc 134)
# Orca's CLI is order-sensitive: the cache flags must come before --load-settings and --outputdir last,
# or it aborts with "create_directories: Invalid argument".
set -u
# Orca writes a log into the working directory on some paths ("/00000.log"); / is read-only here.
cd /tmp
mode=$1; model=$2; scale=$3; out=$4; cache=${5:-}
dd=/tmp/dd; u=$dd/user/default; export HOME=/tmp
orca-datadir "$dd" Elegoo OrcaFilamentLibrary
cp /fx/machine/*.json "$u/machine/"; cp /fx/process/*.json "$u/process/"; cp /fx/filament/*.json "$u/filament/"
m=$(ls "$u"/machine/*.json); p=$(ls "$u"/process/*.json); f=$(ls "$u"/filament/*.json)
mkdir -p "$out"
if [ "$mode" != cold ] && [ "$mode" != startup ]; then
  mkdir -p /tmp/proj
  orca-slicer --datadir "$dd" --load-settings "$m;$p" --load-filaments "$f" --orient 0 --arrange 1 \
    --scale "$scale" --export-3mf proj.3mf --outputdir /tmp/proj "$model" > "$out/proj-log.txt" 2>&1
  src=/tmp/proj/proj.3mf
fi
t0=$(date +%s%N)
case $mode in
  startup) orca-slicer --datadir "$dd" --load-settings "$m;$p" --load-filaments "$f" --orient 0 --arrange 1 \
             --scale "$scale" --export-3mf s.3mf --outputdir "$out" "$model" > "$out/log.txt" 2>&1 ;;
  cold)    orca-slicer --datadir "$dd" --load-settings "$m;$p" --load-filaments "$f" --orient 0 --arrange 1 \
             --scale "$scale" --slice 0 --outputdir "$out" "$model" > "$out/log.txt" 2>&1 ;;
  project) orca-slicer --datadir "$dd" --slice 0 --outputdir "$out" "$src" > "$out/log.txt" 2>&1 ;;
  export)  mkdir -p "$cache"; orca-slicer --datadir "$dd" --export-slicedata "$cache" --slice 0 --outputdir "$out" "$src" > "$out/log.txt" 2>&1 ;;
  cached)  orca-slicer --datadir "$dd" --load-slicedata "$cache" --slice 0 --outputdir "$out" "$src" > "$out/log.txt" 2>&1 ;;
esac
rc=$?
ms=$(( ($(date +%s%N) - t0) / 1000000 ))
g=$(ls "$out"/*.gcode 2>/dev/null | head -1)
echo "{\"slicer\":\"orca\",\"mode\":\"$mode\",\"rc\":$rc,\"wall_ms\":$ms,\"gcode\":\"${g#/o/}\"}"
