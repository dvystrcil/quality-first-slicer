#!/bin/bash
# run.sh WORKDIR [REPS]  -- cold-slice and reslice timing, OrcaSlicer vs PrusaSlicer (docs/slicing-speed-study.md)
#
# Runs every slice in its own container on the same CPUs (CPUSET, default 0-7), Orca and Prusa reps
# interleaved so drift on the machine hits both. Writes WORKDIR/runs.jsonl and WORKDIR/env.json, then
# summarize.py's table. Inputs: the two gpu-batch images, the Neptune 4 Pro fixture presets
# (FIXTURES, from dvystrcil/gpu-batch-docker tests/compose/fixtures/orca) and the models Orca bundles.
#
# No profile mode here: Orca's CLI log (--debug N --logfile F) has no timestamps, so it cannot split the
# export step. The export profile runs in the GUIs instead: gui/profile_export.sh, then
# gui/export_log_phases.py; the function-level profile (perf) is gui/profile_perf.sh
# (docs/slicing-speed-study.md, "GUI reslice — export profiling").
set -euo pipefail
W=$(realpath -m "$1"); REPS=${2:-5}
HERE=$(cd "$(dirname "$0")" && pwd)
ORCA=${ORCA_IMAGE:-harbor.sirddail.net/ai/gpu-batch-orcaslicer:0.0.54}
PRUSA=${PRUSA_IMAGE:-harbor.sirddail.net/ai/gpu-batch-prusaslicer:0.0.54}
FIXTURES=${FIXTURES:?set FIXTURES to gpu-batch-docker/tests/compose/fixtures/orca}
CPUSET=${CPUSET:-0-7}
mkdir -p "$W/models" "$W/out"; chmod 777 "$W/models" "$W/out"
D=(docker run --rm --cpuset-cpus "$CPUSET" --memory 8g -v "$W/models":/m:ro -v "$W/out":/o)

# tier, Orca-bundled model, scale. Native size: Orca shrinks an up-scaled model to fit, Prusa does not.
# small 3.4k triangles/150 layers, medium 225k/240, large 53k/592; ordered by measured slice time.
MODELS=("small Voron_Design_Cube_v7 1" "medium 3DBenchy 1" "large Stanford_Bunny 1")

for t in "${MODELS[@]}"; do set -- $t
  [ -f "$W/models/$2.stl" ] && continue
  docker run --rm -v "$W/models":/m --entrypoint sh "$ORCA" -c \
    "mkdir -p /tmp/x && HOME=/tmp orca-slicer --export-stls /tmp/x /app/share/OrcaSlicer/handy_models/$2.drc >/dev/null 2>&1; cp /tmp/x/*.stl /m/$2.stl"
done

python3 - "$W" "$ORCA" "$PRUSA" "$CPUSET" "$REPS" <<'PY' > "$W/env.json"
import json, subprocess, sys, platform
w, orca, prusa, cpuset, reps = sys.argv[1:]
digest = lambda i: subprocess.run(["docker", "image", "inspect", "-f", "{{index .RepoDigests 0}}", i], capture_output=True, text=True).stdout.strip()
cpu = next((l.split(":", 1)[1].strip() for l in open("/proc/cpuinfo") if l.startswith("model name")), "?")
print(json.dumps({"orca_image": digest(orca), "prusa_image": digest(prusa), "cpu": cpu, "cpuset": cpuset,
                  "reps": int(reps), "kernel": platform.release()}, indent=2))
PY

orca()  { "${D[@]}" -v "$FIXTURES":/fx:ro -v "$HERE":/t:ro --entrypoint sh "$ORCA" /t/orca_one.sh "$@"; }
prusa() { "${D[@]}" -v "$HERE/../base-comparison-slice":/args:ro -v "$HERE":/t:ro --entrypoint sh "$PRUSA" /t/prusa_one.sh "$@"; }
emit()  { python3 -c 'import json,sys; r=json.loads(sys.argv[1]); r.update(model=sys.argv[2], rep=int(sys.argv[3]), load1=float(open("/proc/loadavg").read().split()[0])); print(json.dumps(r))' "$1" "$2" "$3" >> "$W/runs.jsonl"; }

: > "$W/runs.jsonl"
for t in "${MODELS[@]}"; do set -- $t; name=$1 m=/m/$2.stl s=$3
  for r in $(seq "$REPS"); do
    emit "$(orca cold "$m" "$s" "/o/$name/orca-cold-$r")" "$name" "$r"
    emit "$(prusa "$m" "$s" "/o/$name/prusa-cold-$r")" "$name" "$r"
    emit "$(orca startup "$m" "$s" "/o/$name/orca-startup-$r")" "$name" "$r"
    emit "$(prusa "$m" "$s" "/o/$name/prusa-startup-$r" startup)" "$name" "$r"
  done
  emit "$(orca export "$m" "$s" "/o/$name/orca-export" "/o/$name/cache")" "$name" 1
  for r in $(seq "$REPS"); do
    emit "$(orca project "$m" "$s" "/o/$name/orca-project-$r")" "$name" "$r"
    emit "$(orca cached "$m" "$s" "/o/$name/orca-cached-$r" "/o/$name/cache")" "$name" "$r"
  done
  echo "done: $name" >&2
done
python3 "$HERE/summarize.py" "$W/runs.jsonl" --json "$W/summary.json"
