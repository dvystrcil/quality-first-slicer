#!/bin/sh
# orca_run.sh TAG FILAMENT_JSON : slice /w/in/voron_cube.stl with the Neptune fixture presets
set -eu
tag=$1; fil=$2; dd=/tmp/dd; u=$dd/user/default
orca-datadir "$dd" Elegoo OrcaFilamentLibrary
cp /w/fx/orca/machine/*.json "$u/machine/"; cp /w/fx/orca/process/*.json "$u/process/"; cp "$fil" "$u/filament/"
m=$(ls "$u"/machine/*.json); p=$(ls "$u"/process/*.json); f="$u/filament/$(basename "$fil")"
mkdir -p /w/out/orca-$tag
orca-slicer --datadir "$dd" --load-settings "$m;$p" --load-filaments "$f" --orient 0 --arrange 1 \
  --slice 0 --outputdir /w/out/orca-$tag /w/in/voron_cube.stl > /w/out/orca-$tag/log.txt 2>&1
echo "rc=$?"
