#!/bin/bash
# profile_export.sh ROOT [REPS] [MODELS]  -- split the GUI "Exporting G-code" step and time Orca's
# export-side features one at a time (docs/slicing-speed-study.md, "GUI reslice — export profiling").
#
# Runs run_gui.py at trace log level, modes first,gcode, in one work directory per variant:
#   ROOT/base           both slicers, the unchanged presets
#   ROOT/<variant>      Orca only, the presets with one export-side feature turned off (VARIANTS below)
# then merges every row into ROOT/export-runs.jsonl and prints summarize_gui.py's tables, whose
# "Export phases" table is the result. Needs what run_gui.py needs; set FIXTURES as for run_gui.py.
# PYTHON picks the interpreter that has python-xlib (default python3). ONLY="base no-wipe" runs just
# those variants (a rerun after a contended one). Before each variant the script waits until the
# 1-minute load average is under MAX_LOAD (default 1.5) and no compiler (cc1plus) runs; each row
# also records load1, so a contended row can still be found afterwards.
set -euo pipefail
ROOT=$(realpath -m "$1"); REPS=${2:-3}; MODELS=${3:-medium,large}
HERE=$(cd "$(dirname "$0")" && pwd)
PY=${PYTHON:-python3}
: "${FIXTURES:?set FIXTURES to gpu-batch-docker/tests/compose/fixtures/orca}"

# variant | --orca-set arguments. Each is an Orca option the Neptune 4 Pro preset turns on and the
# Prusa comparison config leaves off (or Prusa has no such feature).
VARIANTS=(
  "no-thumbnails|machine:thumbnails="
  "no-avoid-crossing|process:reduce_crossing_wall=0"
  "no-fan-mover|machine:fan_speedup_time=0 machine:fan_kickstart=0"
  "no-overhang-speed|process:enable_overhang_speed=[\"0\"]"
  "no-exclude-object|process:exclude_object=0"
  "no-pressure-advance|filament:enable_pressure_advance=[\"0\"]"
  "no-wipe|machine:wipe=[\"0\"] process:wipe_on_loops=0"
  "no-retract-check|process:reduce_infill_retraction=0"
)
ALL=$(printf '%s\n' "${VARIANTS[@]}" | cut -d'|' -f2 | tr '\n' ' ')
VARIANTS+=("all-off|$ALL")

idle() {
  until awk -v m="${MAX_LOAD:-1.5}" '{exit !($1 < m)}' /proc/loadavg && ! pgrep -x cc1plus >/dev/null; do sleep 30; done
}

run() {  # run VARIANT SLICERS [SET...]
  local v=$1 slicers=$2; shift 2
  if [ -n "${ONLY:-}" ] && [[ " $ONLY " != *" $v "* ]]; then return 0; fi
  idle
  rm -f "$ROOT/$v/gui-runs.jsonl"  # a rerun replaces the variant's rows
  local w=$ROOT/$v sets=()
  for s in "$@"; do sets+=(--orca-set "$s"); done
  mkdir -p "$w/models"
  [ -d "$ROOT/models" ] && cp -n "$ROOT"/models/*.stl "$w/models/" 2>/dev/null || true
  "$PY" "$HERE/run_gui.py" "$w" --reps "$REPS" --models "$MODELS" --slicers "$slicers" \
    --modes first,gcode --log-level trace --variant "$v" "${sets[@]}"
  [ -d "$ROOT/models" ] || cp -r "$w/models" "$ROOT/models"
}

run base orca,prusa
for entry in "${VARIANTS[@]}"; do
  v=${entry%%|*}; read -r -a sets <<< "${entry#*|}"
  run "$v" orca "${sets[@]}"
done
cat "$ROOT"/*/gui-runs.jsonl > "$ROOT/export-runs.jsonl"
"$PY" "$HERE/summarize_gui.py" "$ROOT/export-runs.jsonl" --json "$ROOT/export-summary.json"
