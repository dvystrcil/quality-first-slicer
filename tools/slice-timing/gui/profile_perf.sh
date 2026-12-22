#!/bin/bash
# profile_perf.sh ROOT [REPS] [MODELS]  -- function-level profile of OrcaSlicer's GUI G-code-only
# reslice (docs/slicing-speed-study.md, "GUI reslice — export profiling", "Function-level profile").
#
# Runs run_gui.py on Orca at trace log level, modes first,gcode, with perf record around the gcode
# slice (--perf gcode), in ROOT/base; then perf_report.py cuts every record into the export phases and
# writes ROOT/perf (text reports per phase, perf-summary.json). Orca only: Flathub's
# com.prusa3d.PrusaSlicer.Debug is built from an older PrusaSlicer than the app (its build ID does not
# match), so Prusa's functions would stay addresses.
#
# Needs what run_gui.py needs (FIXTURES, PYTHON with python-xlib), kernel.perf_event_paranoid <= 1,
# com.orcaslicer.OrcaSlicer.Debug installed, and eu-unstrip. SYMFS (default ~/.cache/qfs-perf/symfs,
# about 800 MB; not a tmpfs) is built on first use. Each perf.data is 50-150 MB: keep ROOT off a tmpfs
# too. Waits for an idle machine (load1 < MAX_LOAD, default 1.5, no cc1plus) before recording.
set -euo pipefail
ROOT=$(realpath -m "$1"); REPS=${2:-3}; MODELS=${3:-medium,large}
HERE=$(cd "$(dirname "$0")" && pwd)
PY=${PYTHON:-python3}
SYMFS=${SYMFS:-$HOME/.cache/qfs-perf/symfs}
: "${FIXTURES:?set FIXTURES to gpu-batch-docker/tests/compose/fixtures/orca}"
[ "$(cat /proc/sys/kernel/perf_event_paranoid)" -le 1 ] || { echo "kernel.perf_event_paranoid > 1" >&2; exit 1; }

until awk -v m="${MAX_LOAD:-1.5}" '{exit !($1 < m)}' /proc/loadavg && ! pgrep -x cc1plus >/dev/null; do sleep 30; done
rm -f "$ROOT/base/gui-runs.jsonl"
"$PY" "$HERE/run_gui.py" "$ROOT/base" --reps "$REPS" --models "$MODELS" --slicers orca \
  --modes first,gcode --log-level trace --perf gcode
python3 "$HERE/perf_report.py" "$ROOT" --symfs "$SYMFS" --make-symfs --out "$ROOT/perf"
