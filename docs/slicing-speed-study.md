# Slicing speed: OrcaSlicer vs PrusaSlicer, cold slices and reslices

**Date:** 2026-12-20 · **Evidence level:** automated (CLI and GUI timing on one machine) · **Published:** [dvystrcil.github.io/quality-first-slicer/slicing-speed.html](https://dvystrcil.github.io/quality-first-slicer/slicing-speed.html)

**Builds on:** the product vision's non-goal, "making slicing faster at the cost of G-code accuracy or reliability", and the proposed G2 slicing-speed criterion in [goals.md](goals.md) (Q19).

## Question

The owner's working belief was that PrusaSlicer is faster on a cold slice, while OrcaSlicer is faster on a reslice because it caches. This study measures both claims on three models of rising complexity: first from the command line, then in both GUIs ([GUI reslice](#gui-reslice)).

## Answer

| Model | Triangles · layers | Orca cold | Prusa cold | Faster |
|---|---|---|---|---|
| Small: Voron Design Cube v7 | 3.4k · 150 | 0.97 s | **0.76 s** | Prusa, by 0.21 s (21 %) |
| Medium: 3DBenchy | 225k · 240 | **2.18 s** | 4.94 s | Orca, 2.3× |
| Large: Stanford Bunny | 53k · 592 | 6.17 s | 6.26 s | Tie (1.4 %) |

Medians of 5 runs; full spread in the [data](#data).

1. **Prusa's cold-slice edge is real only on a small model, and it is start-up cost, not slicing.** Starting the process, loading the presets and loading the cube takes Orca 0.27 s and Prusa 0.05 s. That 0.22 s gap is the whole difference.
2. **On a dense mesh, Orca is much faster.** On the 225k-triangle Benchy, Prusa takes 2.3× as long. Prusa's start-up there is only 0.25 s, so the gap is in Prusa's slicing itself.
3. **On a large print with a light mesh, the two tie.** On the Bunny (592 layers), the medians are within 1.5 %; single runs differ by up to 5 %.
4. **Orca's command-line slice cache doesn't make a reslice faster; it makes it slower.** A reslice with `--load-slicedata` took 12 % (small), 3 % (medium) and 26 % (large) longer than slicing the same 3MF without the cache. Writing the cache with `--export-slicedata` also adds 8–13 % to the slice that writes it. The cache is safe: the G-code was identical with and without it, for every model.
5. **Orca was deterministic, and Prusa was not on the cube.** Five identical Prusa runs gave 3 different G-code files for the cube; every Orca mode gave one. The [base comparison](base-comparison-prusaslicer-3.0.md) §6 saw the same with Prusa 3.0 (path order only).
6. **In the GUI, Prusa reslices faster than Orca after a G-code-only change.** Both GUIs keep the sliced object in memory and re-run only G-code export, but Prusa's export is 1.5–1.9× faster. After a wall-count change both re-run the same steps, and the cold-slice pattern returns. "Orca is faster on a reslice because it caches" does not hold. Details in [GUI reslice](#gui-reslice). Most of the export gap is Orca's per-layer pipeline. Avoid crossing walls is on in the Orca preset and off in the Prusa config, and it is a third to two-thirds of the gap ([export profiling](#gui-reslice--export-profiling)).

## GUI reslice

Both GUIs were driven by a script on a private display, 5 runs per cell. Per model and run, each GUI opened the STL and timed three slices (Ctrl+R until the slicer logs "Exporting G-code finished"):

- `first`: the first slice after loading the model.
- `gcode`: a reslice after one G-code-only change, the outer-wall speed 200 → 150 mm/s.
- `perimeters`: then a reslice after a change that invalidates the walls, the wall count 3 → 4.

| Model | Orca first | Prusa first | Orca `gcode` reslice | Prusa `gcode` reslice | Orca `perimeters` reslice | Prusa `perimeters` reslice |
|---|---|---|---|---|---|---|
| Small: cube | 0.81 s | **0.75 s** | 0.55 s | **0.31 s** | 0.77 s | **0.70 s** |
| Medium: Benchy | **1.84 s** | 5.08 s | 1.12 s | **0.59 s** | **1.53 s** | 3.04 s |
| Large: Bunny | **5.89 s** | 6.00 s | 2.83 s | **1.83 s** | **5.69 s** | 5.84 s |

Medians of 5 runs; the widest spread in a cell is 13 % (cube, under 0.1 s). All 90 slices passed both checks in the method. As on the CLI, Orca gave one G-code per cell, and Prusa gave 5 different G-code files for the cube's 5 runs in each mode.

1. **Both GUIs re-run exactly the steps a change invalidates, and the same steps.** After the speed change, both logged only "Exporting G-code". After the wall-count change, both re-ran from walls/perimeters on and skipped "Slicing volumes". This held in every one of the 90 slices.
2. **Prusa's G-code-only reslice is faster on every model.** Orca takes 1.8× as long on the cube, 1.9× on the Benchy and 1.5× on the Bunny. Prusa's reslice costs 12 % of its first slice on the Benchy and 31 % on the Bunny; Orca's costs 61 % and 48 %. Both export the same steps, so Orca's G-code export itself is slower. This study does not show why.
3. **After a wall-count change, the cold-slice pattern holds.** Orca is 2× as fast on the Benchy (1.53 s against 3.04 s). The Bunny and the cube are within 10 %. Skipping "Slicing volumes" saves little: the reslice is 83–97 % of the first slice, except Prusa on the Benchy (60 %).
4. **The GUI first slice matches the CLI cold slice, less start-up.** The Benchy takes Orca 1.84 s in the GUI against 2.18 s on the CLI. Prusa takes 5.08 s against 4.94 s.
5. **Orca shows its preview 0.07–1.2 s after the G-code is written** (Bunny: 7.00 s from Ctrl+R to preview, against 5.89 s to G-code). Prusa stayed in its 3D view and does not log a preview step, so it has no comparable number.

So the owner's "Orca caches" observation is real in-memory reuse, but Prusa does the same reuse, and on a G-code-only change it is faster.

### GUI method

- **Same slicers, presets and models as the CLI study:** the Flathub apps `com.orcaslicer.OrcaSlicer` 2.5.4 and `com.prusa3d.PrusaSlicer` 2.9.8 (commits in [`gui-env.json`](../audit/slicing-speed/gui-env.json)), the Neptune 4 Pro presets, and the same three STLs (byte-identical). Each GUI started under `taskset -c 0-7`.
- **The owner's profiles are untouched.** Each launch gets a new `--datadir` in the work directory, seeded so that no wizard or prompt appears. The owner's `~/.var/app/<app>/config/` trees were hashed before and after the run and were byte-identical (Orca 2529 files, Prusa 42).
- **Input** is synthetic X keyboard and mouse events (XTEST). A setting is changed through each GUI's own option search, then Ctrl+R slices.
- **Timing** comes from each slicer's own log timestamps (Orca's debug log, Prusa's `--loglevel 4`). `wall` runs from the Ctrl+R keystroke to "Exporting G-code finished"; the time from the keystroke to the slicer's "Starting the slicing process" was 5–184 ms.
- **Two checks on every slice.** The steps the slicer logged must match the change (above). The harness also reads the G-code each slice wrote and checks the speed and wall count in its config block, so a keystroke in the wrong field cannot pass. A slice that fails either check is recorded with a nonzero `rc` and left out of the medians.
- **Display: GPU for Orca, Xvfb for Prusa.** Under Xvfb, OpenGL is drawn in software. Orca redraws its G-code preview all the time: on the Bunny it used about 270 % CPU while idle, competed with its own slicing, and stopped taking clicks. Orca therefore ran on a headless gamescope display (Xwayland, Intel GPU), where it idles under 1 % CPU. Prusa does not redraw while idle (about 1 % CPU on Xvfb), and gamescope's window manager moved the keyboard focus away from Prusa's search field, so Prusa ran on Xvfb. A first run with both on Xvfb is not kept: its Orca times were up to 56 % higher (Benchy: first slice 2.79 s, `gcode` reslice 1.75 s), and no Orca Bunny reslice completed.
- **Load:** the 1-minute load average stayed at 0.4–2.7 during the run, all from the slicers.
- **Rerun:** `FIXTURES=<gpu-batch-docker>/tests/compose/fixtures/orca tools/slice-timing/gui/run_gui.py <workdir> --reps 5`, then `tools/slice-timing/gui/summarize_gui.py <workdir>/gui-runs.jsonl`. Needs gamescope, Xvfb, ffmpeg, python-xlib and both Flatpaks. Screen positions in the harness assume each GUI's default window size.

### What this does not answer

- **Why Orca's G-code export is slower** is answered in [export profiling](#gui-reslice--export-profiling): mostly avoid crossing walls, which the Prusa config leaves off, and Orca's per-layer pipeline.
- **Other kinds of change.** Only two were measured: a speed (G-code only) and the wall count (walls on). An infill or support change invalidates different steps.
- **Preview time in Prusa.** Prusa does not log when its preview is ready, so the time a user waits to *see* the result is measured for Orca only.
- **The fork's own build.** The GUI numbers are for upstream Orca 2.5.4, like the CLI numbers.

Orca's `result.json` reports `sliced_time_with_cache` (3 s against `sliced_time` 6 s on the Bunny). That is the engine's own count of the time left after the cacheable steps. It is not what a CLI reslice achieves, as finding 4 shows.

### GUI reslice — export profiling

This answers why Orca's G-code export is slower ([#79](https://github.com/dvystrcil/quality-first-slicer/issues/79)). Both slicers' `do_export` writes the same log lines inside the "Exporting G-code" step, and at trace level a line per exported layer. The harness splits the step at those lines:

- **setup:** from "Exporting G-code..." to layer 0. It holds the start G-code, tool ordering, thumbnails and **seam placement**. Seam placement logs its own sub-steps, including the mesh-visibility **raycast**.
- **layers:** layer 0 to the last layer. This is the per-layer pipeline: G-code generation (travel planning, wipes, overhang speeds), the cooling buffer (`m_cooling_buffer`), Orca's fan mover and pressure-advance stages, and the G-code processor reading each line as it is written.
- **finalize:** `GCodeProcessor::finalize`, the post-pass that rewrites the file with time estimates (M73). The setup calls `DoExport::init_gcode_processor` to prepare the processor.
- **write:** the rename of the temporary file (0–1 ms in every run).

Then each Orca export feature that the Neptune 4 Pro preset turns on and the Prusa config leaves off was turned off, one at a time, in a copy of the preset. Every variant was re-timed on the same `gcode` reslice (outer-wall speed 200 → 150 mm/s).

**The gap reproduces.** Ctrl+R to G-code took Orca 1.13 s against Prusa 0.62 s on the Benchy, and 2.85 s against 1.84 s on the Bunny. [#78](https://github.com/dvystrcil/quality-first-slicer/pull/78) measured 1.12/0.59 s and 2.83/1.83 s at debug log level, so the trace log adds no measurable time.

`gcode` reslice, median ms of 3 runs:

| Model | Slicer | Export | Setup | of it: seam placement | of that: raycast | Layers | Finalize |
|---|---|---|---|---|---|---|---|
| Benchy | Orca | 1087 | 558 | 508 | 383 | 499 | 28 |
| Benchy | Prusa | 592 | 458 | 454 | 284 | 101 | 32 |
| Bunny | Orca | 2766 | 585 | 539 | 209 | 1789 | 391 |
| Bunny | Prusa | 1821 | 406 | 396 | 151 | 1054 | 364 |

Export spread across the 3 runs: Orca 1061–1146 and 2735–2816 ms, Prusa 564–607 and 1776–1847 ms.

**The per-layer pipeline is about 80 % of the gap.** On the Benchy, Orca's export is 495 ms longer: layers +398 ms, setup +100 ms, finalize −4 ms. On the Bunny it is 945 ms longer: layers +735 ms, setup +179 ms, finalize +27 ms.

Orca with one feature off, `gcode` reslice, median export ms (base 1087 / 2766):

| Variant (`--orca-set`) | Benchy | Bunny |
|---|---|---|
| `reduce_crossing_wall=0` (avoid crossing walls off) | **751** | **2450** |
| `thumbnails=` (none) | 1098 | 2836 |
| `enable_pressure_advance=["0"]` | 1098 | 2820 |
| `fan_speedup_time=0`, `fan_kickstart=0` (fan mover off) | 1115 | 2840 |
| `exclude_object=0` | 1082 | 2855 |
| `enable_overhang_speed=["0"]` | 1173 | 2850 |
| `reduce_infill_retraction=0` | 1145 | 2837 |
| `wipe=["0"]`, `wipe_on_loops=0` | 1138 | 3137 |
| all of the above | **730** | **2362** |

Each override was read back from the G-code's config block in every run. The variants ran at a 1-minute load average of 1.0–3.3, the base at 1.0–2.6, all from the slicers. Only avoid-crossing-walls moves the time by more than the spread. The other seven are at or above the base.

#### Top contributors

| # | Contributor | Cost in Orca's `gcode` reslice | Setting? | Evidence |
|---|---|---|---|---|
| 1 | **Avoid crossing walls**: travel planning around walls, in the per-layer pipeline | −336 ms on the Benchy (68 % of the gap), −316 ms on the Bunny (33 %) | **setting: yes**: `reduce_crossing_wall`. The Prusa config has `avoid_crossing_perimeters = 0` | measured (variant) |
| 2 | **Rest of the per-layer pipeline**: Orca's G-code generation and its pipeline stages, against Prusa's | With all features off, layers take 180 against 101 ms on the Benchy and 1392 against 1054 ms on the Bunny: +79 and +338 ms | **setting: no**: code. Turning off the fan mover and pressure advance (`pressure_advance` stage) did not shorten it, so it is in generation, the `cooling_buffer` stage or the inline G-code processor; these logs cannot split it further | measured (phase) |
| 3 | **Seam placement**, redone on every export by both slicers | Orca +54 ms (Benchy) and +143 ms (Bunny) over Prusa; the raycast is 209–383 ms of Orca's 508–539 ms | **setting: no** that keeps the same seams. In Orca's `SeamPlacer::init` the raycast runs only for the aligned, nearest and aligned-back seam positions, so another `seam_position` skips it, but it moves the seams. Not measured | measured (phase); source |
| 4 | **G-code processor post-pass** (`GCodeProcessor::finalize`; set up by `init_gcode_processor`) | Same in both: 28 against 32 ms (Benchy), 391 against 364 ms (Bunny) | setting: no; **not a contributor** | measured (phase) |
| — | Thumbnails, pressure advance (`enable_pressure_advance`; adaptive pressure advance is already off), fan mover, exclude-object labels, overhang speed, wipe, retract check | No change beyond the spread | setting: yes for each; **not contributors** | measured (variant) |

Avoid crossing walls is a quality feature: it keeps travels inside the part, so fewer travels cross a wall and leave a string or a mark. Turning it off is not proposed; the comparison was simply unequal on that point. A fair test of item 1 is Prusa with `avoid_crossing_perimeters = 1`, which was not run. The two slicers' implementations of that feature differ, so it may cost Prusa less.

Seam placement is the setup phase of both slicers, and both recompute it on a G-code-only change. It depends on the mesh and the walls, not on a speed. A cache that survives a G-code-only reslice would save 0.4–0.55 s in either slicer. That is the largest code-only saving these logs show, and it is fork work (G4) if it is wanted.

**What this does not show.** It does not split item 2 by function. That needs a sampling profile (`perf record -g`) with symbols. On this laptop, `kernel.perf_event_paranoid` is 4, and the Flathub builds are stripped; their `com.orcaslicer.OrcaSlicer.Debug` and `com.prusa3d.PrusaSlicer.Debug` extensions exist but are not installed. Orca's CLI is no way around it: its log (`--debug 5 --logfile F`) has no timestamps, so `tools/slice-timing/run.sh` gained no profile mode. Validation: automated. Nothing was printed.

**Rerun:** `FIXTURES=<gpu-batch-docker>/tests/compose/fixtures/orca tools/slice-timing/gui/profile_export.sh <root> 3 medium,large`, then `tools/slice-timing/gui/export_log_phases.py <root>` for the seam and raycast columns. Data is in [`export-profiling/`](../audit/slicing-speed/export-profiling/):
- `export-runs.jsonl`: the 132 GUI slices, each with its phases and the overrides read back.
- `export-summary.json`.
- `export-log-phases.jsonl`: one row per export, with seam and raycast.
- `logs/`: the base run's `gcode` export segments of both slicers' logs, verbatim.
- `export-runs-contended-base.jsonl`: a first base run that was **discarded**. A compiler build raised the load to 4–7.5 during it.

## Method

- **Machine:** one laptop, Intel Core i7-10750H, Linux 7.0. Every slice ran in its own container, pinned to the same 8 logical CPUs (`--cpuset-cpus 0-7`, `--memory 8g`). Orca and Prusa runs were interleaved, so any drift hits both. Wall-clock time is measured inside the container around the slicer process only.
- **Slicers:** OrcaSlicer **2.5.4** (`gpu-batch-orcaslicer:0.0.54`) and PrusaSlicer **2.9.8** (`gpu-batch-prusaslicer:0.0.54`), both native Linux builds from Flathub. Digests are in [`env.json`](../audit/slicing-speed/env.json). PrusaSlicer 3.0.0-beta1 has no Linux build, and timing it under Wine would not be fair. Orca 2.5.4 is upstream, not the fork's build.
- **Settings:** the owner's Neptune 4 Pro presets (0.4 mm nozzle, 0.2 mm layers, 3 walls, 15 % gyroid, Klipper). For Orca they come from `dvystrcil/gpu-batch-docker` `tests/compose/fixtures/orca` (commit `1e0758b`); for Prusa from the CLI mirror [`prusa_args.txt`](../tools/base-comparison-slice/prusa_args.txt). Supports off.
- **Models:** the Draco models Orca bundles in `resources/handy_models`, exported to STL by Orca itself, at native size. Orca shrinks an up-scaled model to fit the bed while Prusa does not, so scaling would not compare like with like.
- **Modes**, 5 runs each:
  - `cold`: a new process slices the STL. This is what a command-line user gets.
  - `startup` (no slicing): Orca loads presets and the STL and writes a 3MF; Prusa loads the config and the STL and prints `--info`. Orca's figure includes writing the 3MF, so it overstates Orca's start-up on the 225k-triangle Benchy.
  - `project`: Orca slices a 3MF built from the STL (built untimed). This is the baseline for the cache.
  - `export`, then `cached`: Orca slices the 3MF once with `--export-slicedata` (1 run), then reslices it with `--load-slicedata`.
- **Rerun:** `FIXTURES=<gpu-batch-docker>/tests/compose/fixtures/orca tools/slice-timing/run.sh <workdir> 5`, then `tools/slice-timing/summarize.py <workdir>/runs.jsonl`.

### Orca CLI quirks found on the way

- `--load-slicedata` aborts (rc 134, `create_directories: Invalid argument`) when the input is an STL; it works only on a 3MF project.
- The flags are order-sensitive. The cache flags must come before `--load-settings`, and `--outputdir` must come after `--slice`; otherwise the same abort.
- On some paths Orca writes `00000.log` into the working directory and aborts if it can't. A container whose working directory is `/` hits this.
- The CLI loads an STL faster than the equivalent 3MF: cold STL 2.18 s against project 3MF 2.92 s on the Benchy.

## Data

- [`runs.jsonl`](../audit/slicing-speed/runs.jsonl): every run, with its wall time, exit code, 1-minute load average when it ended, and a SHA-256 of its G-code (without the `; generated by` line).
- [`summary.json`](../audit/slicing-speed/summary.json): medians, spread and distinct-G-code counts per model, slicer and mode.
- [`gui-runs.jsonl`](../audit/slicing-speed/gui-runs.jsonl), [`gui-summary.json`](../audit/slicing-speed/gui-summary.json), [`gui-env.json`](../audit/slicing-speed/gui-env.json): the 90 GUI slices, one row each with its times, logged steps, G-code config values and SHA-256, and the GUI summary.
- [`runs-contended.jsonl`](../audit/slicing-speed/runs-contended.jsonl): a first full run that was **discarded**. Another load on the machine kept the load average at 7–16 (13–14 even during single-threaded small slices), and large-model times swung 6.7–13.0 s. The clean run's load average stayed at 0.4–5.9, all from the slicers themselves. The discarded run is kept so the choice can be checked.

| Model | Slicer | Mode | Median (s) | Min–max (s) | Distinct G-code |
|---|---|---|---|---|---|
| small | orca | startup | 0.27 | 0.26–0.27 | — |
| small | orca | cold | 0.97 | 0.96–0.98 | 1 |
| small | orca | project | 1.06 | 1.02–1.13 | 1 |
| small | orca | export (1 run) | 1.14 | — | 1 |
| small | orca | cached | 1.18 | 1.17–1.20 | 1 |
| small | prusa | startup | 0.05 | 0.05–0.05 | — |
| small | prusa | cold | 0.76 | 0.75–0.92 | 3 |
| medium | orca | startup | 1.32 | 1.27–1.33 | — |
| medium | orca | cold | 2.18 | 2.17–2.21 | 1 |
| medium | orca | project | 2.92 | 2.86–3.24 | 1 |
| medium | orca | export (1 run) | 3.22 | — | 1 |
| medium | orca | cached | 3.02 | 2.96–3.36 | 1 |
| medium | prusa | startup | 0.25 | 0.24–0.27 | — |
| medium | prusa | cold | 4.94 | 4.84–5.18 | 1 |
| large | orca | startup | 0.51 | 0.51–0.52 | — |
| large | orca | cold | 6.17 | 6.13–6.61 | 1 |
| large | orca | project | 6.31 | 6.25–6.36 | 1 |
| large | orca | export (1 run) | 7.15 | — | 1 |
| large | orca | cached | 7.96 | 7.93–8.02 | 1 |
| large | prusa | startup | 0.07 | 0.07–0.08 | — |
| large | prusa | cold | 6.26 | 6.14–6.42 | 1 |

## Limits

- One machine, one profile. Five runs per cell. Most cells spread under 5 %; the widest are 13–14 % (Orca 3MF modes on the Benchy, one slow run each) and the first Prusa cube run (0.92 s against 0.75–0.78 s).
- Wall time includes process start, preset loading and G-code writing, as a user experiences it. It is not the slicing engine's time alone.
- G-code is not compared between the slicers: different G-code from each is expected. Accuracy is G2's job ([base comparison](base-comparison-prusaslicer-3.0.md) §6 has a feed-rate comparison).
- Nothing was printed. These numbers say nothing about print quality.

## What it means for the project

- Slicing speed is not a reason to prefer either base. Neither is consistently faster, and the biggest gap (Benchy) favours Orca, the current base.
- The proposed G2 criterion (Q19) can start as a **guard**: the corpus run records cold-slice time, and a change that slows a cold slice by more than the run-to-run spread has to say why.
- Orca's CLI slice cache is not worth keeping for speed. The GUI reslice does not use it, so it is G4 material (lean).
- The GUI reslice is where a user waits most often, and there Orca loses to Prusa on a G-code-only change. Orca's G-code export time is a candidate for a G2 guard. The export profile names two code targets for the fork: Orca's per-layer pipeline, and seam placement that is redone after a G-code-only change.
