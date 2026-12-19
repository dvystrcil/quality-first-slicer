#!/bin/sh
# prusa_run.sh TAG LOGIC : slice /w/in/voron_cube.stl with the args in /w/prusa_args.txt
set -u
tag=$1; logic=$2
mkdir -p /tmp/h /w/out/prusa-$tag
wineboot -i >/dev/null 2>&1
xvfb-run -a wine /ps/PrusaSlicer-3.0.0-beta1/PrusaSlicer.exe --datadir 'Z:\tmp\h\dd' $(cat /w/prusa_args.txt) \
  --cooling-slowdown-logic "$logic" --export-gcode --output "Z:\\w\\out\\prusa-$tag\\cube.gcode" \
  --save "Z:\\w\\out\\prusa-$tag\\config.json" 'Z:\w\in\voron_cube.stl' > /w/out/prusa-$tag/log.txt 2>&1
echo "rc=$?"
