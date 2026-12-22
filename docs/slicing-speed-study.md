# Slicing speed: OrcaSlicer vs PrusaSlicer, cold slices and reslices

**Date:** 2026-12-22 (first run 2026-12-20) · **Evidence level:** automated (CLI and GUI timing on one machine) · **Published:** [dvystrcil.github.io/quality-first-slicer/slicing-speed.html](https://dvystrcil.github.io/quality-first-slicer/slicing-speed.html)

**Builds on:** the product vision's non-goal, "making slicing faster at the cost of G-code accuracy or reliability", and the proposed G2 slicing-speed criterion in [goals.md](goals.md) (Q19).

## Question

The owner's working belief was that PrusaSlicer is faster on a cold slice, while OrcaSlicer is faster on a reslice because it caches. This study measures both claims on three models of rising complexity: first from the command line, then in both GUIs ([GUI reslice](#gui-reslice)).

## Answer

> **Rerun on 2026-12-22 ([#81](https://github.com/dvystrcil/quality-first-slicer/issues/81)).** The first version of this study ran Prusa with settings that differed from the owner's Orca preset in 32 options ([mirror audit](#prusa-mirror-audit)). All timings below that include Prusa are from a rerun with equal settings, and three conclusions changed ([what changed](#what-the-rerun-changed)). The old data is kept in [`superseded-81/`](../audit/slicing-speed/superseded-81/).

| Model | Triangles · layers | Orca cold | Prusa cold | Faster |
|---|---|---|---|---|
| Small: Voron Design Cube v7 | 3.4k · 150 | 0.97 s | 0.92 s | Near tie: Prusa by 0.05 s (5 %), and the ranges overlap |
| Medium: 3DBenchy | 225k · 240 | **2.17 s** | 6.28 s | Orca, 2.9× |
| Large: Stanford Bunny | 53k · 592 | **6.13 s** | 7.08 s | Orca, by 0.95 s (Prusa takes 15 % longer) |

Medians of 5 runs; full spread in the [data](#data).

1. **Prusa has no cold-slice edge beyond its start-up.** Starting the process, loading the presets and loading the cube takes Orca 0.26 s and Prusa 0.05 s. That 0.21 s head start is larger than Prusa's 0.05 s lead on the cube, so Orca does the rest of the work faster even there.
2. **On a dense mesh, Orca is much faster.** On the 225k-triangle Benchy, Prusa takes 2.9× as long. Prusa's start-up there is only 0.24 s, so the gap is in Prusa's slicing itself.
3. **On a large print with a light mesh, Orca is faster too.** On the Bunny (592 layers), Prusa takes 15 % longer. The ranges are far apart: 6.03–6.19 s against 7.07–7.11 s.
4. **Orca's command-line slice cache doesn't make a reslice faster; it makes it slower.** A reslice with `--load-slicedata` took 13 % (small), 8 % (medium) and 27 % (large) longer than slicing the same 3MF without the cache. Writing the cache with `--export-slicedata` also adds 5–16 % to the slice that writes it (1 run each). The cache is safe: the G-code was identical with and without it, for every model.
5. **Orca was deterministic, and Prusa was not on the cube.** Five identical Prusa runs gave 4 different G-code files for the cube; every Orca mode gave one. The [base comparison](base-comparison-prusaslicer-3.0.md) §6 saw the same with Prusa 3.0 (path order only).
6. **In the GUI, Orca reslices faster than Prusa after a G-code-only change, except on the small cube.** Both GUIs keep the sliced object in memory and re-run only G-code export. Prusa takes 1.7× as long on the Benchy and 7 % longer on the Bunny; on the cube Orca takes 1.2× as long (0.10 s). So the belief "Orca is faster on a reslice" holds for the two larger models, but not because only Orca caches: Prusa reuses the same steps. Details in [GUI reslice](#gui-reslice).
7. **Avoid crossing walls costs Prusa more than Orca.** With only that option turned off, Prusa's cold slice is 1.14 s shorter on the Benchy and 1.02 s on the Bunny. In Orca it costs 0.34 s and 0.32 s of the GUI export ([export profiling](#gui-reslice--export-profiling)). The setting stays on: the owner rates it very important.

### What the rerun changed

| Answer | First run (unequal settings) | Rerun (equal settings) |
|---|---|---|
| Cube, cold | Prusa faster by 21 % | Near tie, Prusa by 5 % |
| Benchy, cold | Orca 2.3× faster | Orca 2.9× faster |
| Bunny, cold | Tie | Orca faster; Prusa takes 15 % longer |
| GUI reslice, G-code-only change | Prusa 1.5–1.9× faster on every model | Orca faster on the Benchy (1.7×) and Bunny (7 %), Prusa faster on the cube (1.2×) |

Orca is the control: its settings did not change, its G-code is byte-identical to the first run in every CLI and GUI mode, and its cold and GUI medians moved by less than 5 %.

## GUI reslice

Both GUIs were driven by a script on a private display, 5 runs per cell. Per model and run, each GUI opened the STL and timed three slices (Ctrl+R until the slicer logs "Exporting G-code finished"):

- `first`: the first slice after loading the model.
- `gcode`: a reslice after one G-code-only change, the outer-wall speed 200 → 150 mm/s.
- `perimeters`: then a reslice after a change that invalidates the walls, the wall count 3 → 4.

| Model | Orca first | Prusa first | Orca `gcode` reslice | Prusa `gcode` reslice | Orca `perimeters` reslice | Prusa `perimeters` reslice |
|---|---|---|---|---|---|---|
| Small: cube | **0.80 s** | 0.87 s | 0.56 s | **0.46 s** | **0.74 s** | 0.85 s |
| Medium: Benchy | **1.84 s** | 6.34 s | **1.12 s** | 1.89 s | **1.50 s** | 4.12 s |
| Large: Bunny | **5.87 s** | 7.01 s | **2.80 s** | 2.99 s | **5.71 s** | 7.09 s |

Medians of 5 runs; the widest spread in a cell is 14 % (cube, about 0.1 s). All 90 slices passed the checks in the method. As on the CLI, Orca gave one G-code per cell, and Prusa gave 2 different G-code files for the cube's 5 runs in each mode.

1. **Both GUIs re-run exactly the steps a change invalidates, and the same steps.** After the speed change, both logged only "Exporting G-code". After the wall-count change, both re-ran from walls/perimeters on and skipped "Slicing volumes". This held in every one of the 90 slices.
2. **Orca's G-code-only reslice is faster on the two larger models.** Prusa takes 1.7× as long on the Benchy and 7 % longer on the Bunny. On the cube, Orca takes 1.2× as long, 0.10 s. Prusa's reslice costs 30 % of its first slice on the Benchy and 43 % on the Bunny; Orca's costs 61 % and 48 %. Orca's share is higher because its first slice is so much shorter.
3. **After a wall-count change, Orca is faster on every model.** Prusa takes 2.8× as long on the Benchy (4.12 s against 1.50 s), 24 % longer on the Bunny and 15 % longer on the cube. Skipping "Slicing volumes" saves little: the reslice is 81–101 % of the first slice, except Prusa on the Benchy (65 %).
4. **The GUI first slice agrees with the CLI cold slice.** The Benchy takes Orca 1.84 s in the GUI against 2.17 s on the CLI, which includes start-up. Prusa takes 6.34 s against 6.28 s.
5. **Orca shows its preview 0.07–1.2 s after the G-code is written** (Bunny: 7.02 s from Ctrl+R to preview, against 5.87 s to G-code). Prusa stayed in its 3D view and does not log a preview step, so it has no comparable number.

So the owner's "Orca caches" observation is real in-memory reuse, and Prusa does the same reuse. Orca is still the faster reslice on the Benchy and the Bunny, because its export takes less time at equal settings.

### GUI method

- **Same slicers, presets and models as the CLI study:** the Flathub apps `com.orcaslicer.OrcaSlicer` 2.5.4 and `com.prusa3d.PrusaSlicer` 2.9.8 (commits in [`gui-env.json`](../audit/slicing-speed/gui-env.json)), the Neptune 4 Pro presets, and the same three STLs (byte-identical). Each GUI started under `taskset -c 0-7`.
- **The owner's profiles are untouched.** Each launch gets a new `--datadir` in the work directory, seeded so that no wizard or prompt appears. The owner's `~/.var/app/<app>/config/` trees were hashed before and after the first run (2026-12-20) and were byte-identical (Orca 2529 files, Prusa 42).
- **Input** is synthetic X keyboard and mouse events (XTEST). A setting is changed through each GUI's own option search, then Ctrl+R slices.
- **Timing** comes from each slicer's own log timestamps (Orca's debug log, Prusa's `--loglevel 4`). `wall` runs from the Ctrl+R keystroke to "Exporting G-code finished"; the time from the keystroke to the slicer's "Starting the slicing process" was 4–187 ms.
- **Checks on every slice.** The steps the slicer logged must match the change (above). The harness also reads the G-code each slice wrote and checks the speed and wall count in its config block, so a keystroke in the wrong field cannot pass. A slice that fails either check is recorded with a nonzero `rc` and left out of the medians. A Prusa slice must also show every option of `prusa_args.txt` in its config block, or it gets rc 5.
- **Display: GPU for Orca, Xvfb for Prusa.** Under Xvfb, OpenGL is drawn in software. Orca redraws its G-code preview all the time: on the Bunny it used about 270 % CPU while idle, competed with its own slicing, and stopped taking clicks. Orca therefore ran on a headless gamescope display (Xwayland, Intel GPU), where it idles under 1 % CPU. Prusa does not redraw while idle (about 1 % CPU on Xvfb), and gamescope's window manager moved the keyboard focus away from Prusa's search field, so Prusa ran on Xvfb. A first run with both on Xvfb is not kept: its Orca times were up to 56 % higher (Benchy: first slice 2.79 s, `gcode` reslice 1.75 s), and no Orca Bunny reslice completed.
- **Load:** the 1-minute load average stayed at 0.4–2.9 during the run. A sampler that listed every process above 15 % CPU, about every 15 s, found only the slicers and the harness, plus three single samples of desktop apps at 15–18 % of one core.
- **Rerun:** `FIXTURES=<gpu-batch-docker>/tests/compose/fixtures/orca tools/slice-timing/gui/run_gui.py <workdir> --reps 5`, then `tools/slice-timing/gui/summarize_gui.py <workdir>/gui-runs.jsonl`. Needs gamescope, Xvfb, ffmpeg, python-xlib and both Flatpaks. Screen positions in the harness assume each GUI's default window size.

### What this does not answer

- **Why Prusa's dense-mesh slicing is slower.** The Benchy gap (2.9× cold) is mostly outside the export step, and Prusa has no matching debug symbols to profile.
- **Other kinds of change.** Only two were measured: a speed (G-code only) and the wall count (walls on). An infill or support change invalidates different steps.
- **Preview time in Prusa.** Prusa does not log when its preview is ready, so the time a user waits to *see* the result is measured for Orca only.
- **The fork's own build.** The GUI numbers are for upstream Orca 2.5.4, like the CLI numbers.

Orca's `result.json` reports `sliced_time_with_cache` (3 s against `sliced_time` 6 s on the Bunny). That is the engine's own count of the time left after the cacheable steps. It is not what a CLI reslice achieves, as finding 4 shows.

### GUI reslice — export profiling

This splits the "Exporting G-code" step in both slicers and shows where Orca's time goes ([#79](https://github.com/dvystrcil/quality-first-slicer/issues/79)). It began as "why is Orca's export slower?", which was a result of the unequal settings: with equal settings, Orca's export is the faster one on both models here. Both slicers' `do_export` writes the same log lines inside the "Exporting G-code" step, and at trace level a line per exported layer. The harness splits the step at those lines:

- **setup:** from "Exporting G-code..." to layer 0. It holds the start G-code, tool ordering, thumbnails and **seam placement**. Seam placement logs its own sub-steps, including the mesh-visibility **raycast**.
- **layers:** layer 0 to the last layer. This is the per-layer pipeline: G-code generation (travel planning, wipes, overhang speeds), the cooling buffer (`m_cooling_buffer`), Orca's fan mover and pressure-advance stages, and the G-code processor reading each line as it is written.
- **finalize:** `GCodeProcessor::finalize`, the post-pass that rewrites the file with time estimates (M73). The setup calls `DoExport::init_gcode_processor` to prepare the processor.
- **write:** the rename of the temporary file (0–1 ms in every run).

Then each Orca export feature that the Neptune 4 Pro preset turns on and the old Prusa config left off was turned off, one at a time, in a copy of the preset. Every variant was re-timed on the same `gcode` reslice (outer-wall speed 200 → 150 mm/s).

**The reslice times reproduce.** Ctrl+R to G-code took Orca 1.16 s against Prusa 1.88 s on the Benchy, and 2.87 s against 3.09 s on the Bunny. The GUI reslice above measured 1.12/1.89 s and 2.80/2.99 s at debug log level, so the trace log adds little (under 4 %).

`gcode` reslice, median ms of 3 runs, rerun with equal settings:

| Model | Slicer | Export | Setup | of it: seam placement | of that: raycast | Layers | Finalize |
|---|---|---|---|---|---|---|---|
| Benchy | Orca | 1101 | 567 | 502 | 364 | 506 | 30 |
| Benchy | Prusa | 1862 | 556 | 424 | 266 | 1278 | 34 |
| Bunny | Orca | 2778 | 584 | 550 | 212 | 1793 | 399 |
| Bunny | Prusa | 3064 | 415 | 400 | 151 | 2214 | 437 |

**The per-layer pipeline is where Prusa loses.** Prusa's layers phase takes 772 ms longer on the Benchy and 421 ms longer on the Bunny. Orca's setup is longer, by 11 ms and 169 ms, mostly seam placement. Finalize is close in both.

With the old settings, Prusa's layers phase took only 101 ms on the Benchy and 1054 ms on the Bunny. Avoid crossing walls is a large part of that change: on the CLI, turning off that one option in the corrected settings shortens Prusa's cold slice as follows (medians of 5 runs, on and off interleaved, [`prusa-avoid-crossing.jsonl`](../audit/slicing-speed/prusa-avoid-crossing.jsonl)):

| Model | On (the mirror) | Off | Cost of the option |
|---|---|---|---|
| Cube | 0.93 s | 0.78 s | 0.15 s |
| Benchy | 6.13 s | 5.00 s | 1.14 s |
| Bunny | 7.41 s | 6.39 s | 1.02 s |

The Bunny runs spread by up to 10 % (6.94–7.71 s with the option on), so its cost is approximate.

Orca with one feature off, `gcode` reslice, median export ms (base 1087 / 2766). These rows are Orca only, from the 2026-12-20 run. They stay valid, because Orca's settings did not change and the rerun's Orca base is within 2 % (1101 / 2778):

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
| 1 | **Avoid crossing walls**: travel planning around walls, in the per-layer pipeline | 336 ms on the Benchy (31 % of the export), 316 ms on the Bunny (11 %) | setting exists (`reduce_crossing_wall`), but **it stays on**: the owner rates it a very important setting (2026-12-21). So the lever is **code**: make the feature cheaper | measured (variant); profile |
| 2 | **Rest of the per-layer pipeline**: Orca's G-code generation and its pipeline stages | With all features off, layers still take 180 ms on the Benchy and 1392 ms on the Bunny | **setting: no**: code. Turning off the fan mover and pressure advance (`pressure_advance` stage) did not shorten it, so it is in generation, the `cooling_buffer` stage or the inline G-code processor; the log phases cannot split it further, the function-level profile below names the parts | measured (phase) |
| 3 | **Seam placement**, redone on every export by both slicers | 502 ms (Benchy) and 550 ms (Bunny), 78 and 150 ms more than Prusa; the raycast is 212–364 ms of it | **setting: no** that keeps the same seams. In Orca's `SeamPlacer::init` the raycast runs only for the aligned, nearest and aligned-back seam positions, so another `seam_position` skips it, but it moves the seams. Not measured | measured (phase); source |
| 4 | **G-code processor post-pass** (`GCodeProcessor::finalize`; set up by `init_gcode_processor`) | Close in both: 30 against 34 ms (Benchy), 399 against 437 ms (Bunny) | setting: no; **not a difference between the slicers** | measured (phase) |
| — | Thumbnails, pressure advance (`enable_pressure_advance`; adaptive pressure advance is already off), fan mover, exclude-object labels, overhang speed, wipe, retract check | No change beyond the spread | setting: yes for each; **not contributors** | measured (variant) |

Avoid crossing walls is a quality feature: it keeps travels inside the part, so fewer travels cross a wall and leave a string or a mark. The owner rates it a very important setting, and turning it off would be a niche case (2026-12-21). So this study does not propose turning it off. Item 1 is a cost of the feature, to cut in code. It is not a disadvantage against Prusa, where the same option costs more (table above).

Seam placement is the setup phase of both slicers, and both recompute it on a G-code-only change. It depends on the mesh and the walls, not on a speed. A cache that survives a G-code-only reslice would save 0.4–0.55 s in either slicer. That is the largest code-only saving these logs show, and it is fork work (G4) if it is wanted.

**What this does not show.** The log phases do not split item 2 by function; the function-level profile below does, for Orca. Orca's CLI is no way around it: its log (`--debug 5 --logfile F`) has no timestamps, so `tools/slice-timing/run.sh` gained no profile mode. Validation: automated. Nothing was printed.

**Rerun:** `FIXTURES=<gpu-batch-docker>/tests/compose/fixtures/orca tools/slice-timing/gui/profile_export.sh <root> 3 medium,large`, then `tools/slice-timing/gui/export_log_phases.py <root>` for the seam and raycast columns. `ONLY=base` runs only the comparison of both slicers. The equal-settings base (24 slices: both slicers, 3 runs, the Benchy and the Bunny) is in [`export-profiling/rerun-81/`](../audit/slicing-speed/export-profiling/rerun-81/), with the same file names as below. The first run is in [`export-profiling/`](../audit/slicing-speed/export-profiling/):
- `export-runs.jsonl`: the 132 GUI slices, each with its phases and the overrides read back. Its Prusa rows are superseded.
- `export-summary.json`.
- `export-log-phases.jsonl`: one row per export, with seam and raycast.
- `logs/`: the base run's `gcode` export segments of both slicers' logs, verbatim. The Prusa ones are superseded.
- `export-runs-contended-base.jsonl`: a first base run that was **discarded**. A compiler build raised the load to 4–7.5 during it.

#### Function-level profile (Orca)

`perf record` ran on Orca's own process around the same `gcode` reslice, 3 runs each on the Benchy and the Bunny, with DWARF call graphs at 999 Hz. Symbols come from Flathub's `com.orcaslicer.OrcaSlicer.Debug`, merged into the stripped binary. Each record is cut at the log's phase lines, so every function's share is for one phase.

Prusa is not profiled. Flathub's `com.prusa3d.PrusaSlicer.Debug` was built on 2024-09-28 from an older PrusaSlicer than the installed 2.9.8. Its build ID does not match the app's, so Prusa's functions would stay addresses.

How to read the numbers:
- **CPU ms, not wall ms.** A share is of the samples in the phase, over all of Orca's threads. In the layers phase about 3.0–3.5 cores are busy: the background-slicing thread, which is busy the whole phase, the 7 TBB workers running the pipeline stages, and 7–11 % for the GUI thread.
- **Perf slows the export down.** Profiled exports took 1174–1403 ms on the Benchy and 3053–3574 ms on the Bunny, against 1087 and 2766 ms without it. The load average was 2.1–4.4 during the runs, partly from Orca itself.
- **Self time is from all 6 runs.** It needs no stack unwinding.
- **Caller totals ("with callees") are from 3 windows only**: the layers phase of Benchy runs 1–2 and Bunny run 1. In those, 59–70 % of the samples unwind to a thread root. In the other runs DWARF unwinding broke for most samples in that phase (1–33 %), so their caller totals are left out.
- **Library frames stay addresses.** That covers libc, wxWidgets and the GPU driver. Only Orca's own functions have names.

Layers phase (the per-layer pipeline), callers with their callees, CPU ms:

| Function | Benchy run 1 | Benchy run 2 | Bunny run 1 |
|---|---|---|---|
| Phase: wall ms / CPU ms | 626 / 1885 | 502 / 1558 | 1913 / 6595 |
| `GCode::process_layer` (G-code generation) | 684 | 576 | 1618 |
| of it: `GCode::extrude_perimeters` | 521 | 423 | 649 |
| of it: `GCode::extrude_infill` | 106 | 100 | 837 |
| of it: `GCode::travel_to` | 422 | 364 | 853 |
| of that: **`AvoidCrossingPerimeters::travel_to`** | **390** | **338** | **762** |
| of that: `get_boundary` (the layer's walls offset inward, `inner_offset`) | 336 | 288 | 656 |
| `precompute_overhang_layers` (overhang speed) | 97 | 73 | 430 |
| `GCodeOutputStream::write` → `GCodeProcessor::process_buffer` (the inline G-code processor) | 135 | 113 | 1314 |
| `CoolingBuffer::process_layer` | 85 | 69 | 648 |
| `FanMover::process_gcode` | 37 | 27 | 305 |

Top self time, median of 3 runs, CPU ms (share of the phase):

| Phase | Benchy | Bunny |
|---|---|---|
| setup | `intersect_ray_recursive_first_hit` (seam raycast) 1280 (73 %); `find_nearby_points` 123 (7 %) | `find_nearby_points` 553 (32 %); `KDTreeIndirect::visit_recursive` 283 (16 %); `intersect_ray_recursive_first_hit` 215 (13 %) |
| layers | `inner_offset` 142 (8 %); TBB idle-wait 209 (12 %); `CoolingBuffer::parse_layer_gcode` 58 (3 %) | `CoolingBuffer::parse_layer_gcode` 529 (8 %); `fast_float::from_chars_advanced` (number parsing) 349 (5 %); `inner_offset` 276 (4 %); `GCodeProcessor::process_G1` 222 (3 %) |
| finalize | `check_multi_extruder_gcode_valid` 7, `run_post_process` 6 (of 45) | `run_post_process` 84, `check_multi_extruder_gcode_valid` 55 (of 466) |

What the profile adds to the contributors above:

- **Item 1 is confirmed by function.** `AvoidCrossingPerimeters::travel_to` costs 338–390 CPU ms on the Benchy. Turning the setting off saved 336 wall ms, so on the Benchy it sits on the critical path. About 85 % of it is `get_boundary`: building the layer's travel boundary by offsetting the walls inward (`inner_offset`, Clipper). On the Bunny it costs 762 CPU ms, but turning it off saved only 316 wall ms. On that model the pipeline's other stages are busy too, mainly the inline G-code processor (1314 ms) and the cooling buffer (648 ms), so a shorter generation stage leaves another stage as the limit. A fork change that keeps the setting on is to make the boundary cheaper. `get_boundary` depends only on the layer's walls and top surfaces, not on a speed, so a G-code-only reslice could reuse it, as with seam placement. Not built and not measured.
- **Item 2 now has names.** Apart from avoid crossing walls, Orca's per-layer cost is G-code generation itself (perimeters, infill, overhang precompute) plus text parsing: the cooling buffer and the inline G-code processor re-parse every line Orca writes (`parse_layer_gcode`, `GCodeReader`, `fast_float`). Both are pipeline stages that Prusa also has, so this profile alone can't compare the two. Matching Prusa numbers need debug symbols for the installed PrusaSlicer build.
- **Item 3, seam placement**, is the raycast on the Benchy (73 % of the setup CPU). On the Bunny it is the nearest-point search `find_nearby_points` (KD tree, 47 % with callees), 16 % of it under `SeamPlacer::align_seam_points`. Neither depends on a speed, which supports caching seams across a G-code-only reslice.
- **Item 4, finalize**, is mostly Orca's `check_multi_extruder_gcode_valid` and the time-estimate post-pass. It is the same in both slicers, as before.

Profile: automated (`perf` 7.0.14, kernel 7.0.0-48, `kernel.perf_event_paranoid` set to 1 by the owner). Rerun: `FIXTURES=<gpu-batch-docker>/tests/compose/fixtures/orca tools/slice-timing/gui/profile_perf.sh <root> 3 medium,large`. Needs `com.orcaslicer.OrcaSlicer.Debug` and `eu-unstrip`; keep `<root>` and `SYMFS` off a tmpfs. Data is in [`export-profiling/perf/`](../audit/slicing-speed/export-profiling/perf/):
- `perf-runs.jsonl`: the 12 GUI slices with their phases, `perf_data` and `perf_clock_offset`. `perf_rc` is −2 in every row: perf writes its data, then exits on the SIGINT it was sent.
- `reports/`: `perf report` per run and phase, self and with callees, lines cut at 400 characters. Also `perf-summary.json`, the parsed reports plus the medians; `perf_report.py --reaggregate` rebuilds it from the reports.
- `logs/`: each run's `gcode` export segment of Orca's log, which sets the phase windows.
- The 50–150 MB `perf.data` files are not committed.

## Prusa mirror audit

[#81](https://github.com/dvystrcil/quality-first-slicer/issues/81). The owner rates avoid crossing walls a default, not an exception, and Prusa ran without it. So the whole of [`prusa_args.txt`](../tools/base-comparison-slice/prusa_args.txt) was checked against the owner's Orca preset, option by option. The tool is [`mirror_audit.py`](../tools/base-comparison-slice/mirror_audit.py). Its inputs are the config blocks of real G-code from both GUIs (`run_gui.py` now saves each one), not the presets, because the G-code shows the values each slicer really used.

Two Orca rules decide the effective values, and the G-code confirms both:
- **The filament overrides the printer.** The filament preset sets retraction 0.4 mm at 20 mm/s, a 0.05 mm lift, and wipe off. The printer says 0.8 mm at 40 mm/s with wipe on. Orca's G-code retracts `G1 E-.4 F1200` and never wipes (`m_filament_retract_keys`, `PrintConfig.cpp`).
- **Flow is print × filament.** `print_flow_ratio` 0.97 × `filament_flow_ratio` 0.9867 = 0.9571 (`GCode.cpp`: geometric × print × filament flow ratio).

Each of Prusa's 373 options gets one status. "Not used" means it has no effect on this print, for example supports off, one extruder, no raft. "No equivalent" means it is a Prusa-only feature, set to off unless noted.

| Status | Before | After |
|---|---|---|
| match | 74 | 105 |
| accepted (a reason recorded) | 0 | 11 |
| mismatch | 45 (32 after the map's own fixes) | **0** |
| no equivalent | 34 | 31 |
| not used | 219 | 226 |

The options `prusa_args.txt` gained or changed:

| Area | Was in Prusa | Now, as Orca |
|---|---|---|
| Travel | avoid crossing perimeters off | **on** (`reduce_crossing_wall = 1`) |
| Walls | **Arachne**, thin walls on, extra perimeters on | classic (`wall_generator`), thin walls off, extra perimeters off (Orca has no such step) |
| Bridges | thick bridges on, fan 100 %, acceleration = default | thick bridges off, fan 75 %, 7575 mm/s² (Orca 50 % of the outer-wall acceleration) |
| Skirt | 1 loop | none (`skirt_loops = 0`) |
| Retraction | 0.8 mm at 40 mm/s, no lift, before travel 2 mm, every travel | 0.4 mm at 20 mm/s, 0.05 mm lift, deretract 40 mm/s, before travel 0.8 mm, only when crossing perimeters (`reduce_infill_retraction = 1`) |
| Flow | extrusion multiplier 1 | 0.9571 |
| Overhangs | dynamic overhang speeds off | on; 10 / 30 / 50 mm/s, then no slowdown, for overlaps of 0 / 25 / 50 / 75 % (Orca's 4/4 … 1/4 bands; the bands line up only roughly) |
| Objects | labels off | `firmware` (Klipper `EXCLUDE_OBJECT`, as Orca's `exclude_object = 1`) |
| Shells | top/bottom min thickness 0, top pattern `monotonic`, one top perimeter off | 1 mm / 0.8 mm, `monotoniclines` (Orca `monotonicline`), on for top surfaces |
| Infill | anchor 600 % / max 50, overlap 25 %, solid below 70 mm² | 400 % / 40, 15 %, 15 mm² |
| Other | elephant foot 0, seam gap 15 %, small perimeters 15 mm/s, G-code resolution 0.0125 | 0.1, 10 %, 50 %, 0.006 (Orca's `resolution` is the G-code path one) |

Accepted differences, each with its reason in `DECISIONS`:
- **Custom G-code text.** Orca's are the owner's Klipper macros (`PRINT_START`, `PARK_TOOLHEAD`), Prusa's are its defaults. Text only, so no slicing or export work.
- **Wall order.** Orca prints walls inner-outer-inner (`wall_sequence`), and Prusa has no such order.
- **Machine limits.** Orca writes them into the G-code header, and Prusa uses them for its time estimate only.
- **Accelerations Orca gives as a percent.** They have the same value once computed.

Orca-only features stay on in Orca and have no Prusa switch: the fan mover, pressure advance in the G-code, and the first-layer speed ramp (`slow_down_layers = 4`). The #79 variants timed the first two, and neither changed the export time. Orca's `wipe_on_loops = 1` has no effect, because the filament turns wipe off.

Known behavioural differences that remain with equal settings:
- **Prusa retracts less often.** On the cube it retracts 152 times against Orca's 597, each 0.4 mm at F1200. "Only retract when crossing perimeters" and "reduce infill retraction" are different rules.
- **Prusa writes fewer object-label lines.** It has 2 lines for the single object, against Orca's 300 per-layer lines.
- **Gap fill differs.** Prusa fills gaps everywhere, and Orca only on top and bottom surfaces (`gap_fill_target = topbottom`).
- **Filament use is close.** Filament used on the cube is 4243.7 mm (Orca) against 4281.6 mm (Prusa), 0.9 % apart.

How the mirror stays true:
- `tests/test_prusa_mirror.py` runs the audit on the committed configs with `prusa_args.txt` laid over Prusa's. A change that breaks the mirror fails CI.
- `run_gui.py` gives a Prusa row rc 5 when its G-code config block does not show an option of `prusa_args.txt`. The options the mode itself changes are left out.
- Data is in [`mirror/`](../audit/slicing-speed/mirror/): both configs, the pre-#81 Prusa config, both cube G-codes, and the audit as Markdown and JSON.

Rerun: `python3 tools/base-comparison-slice/mirror_audit.py audit/slicing-speed/mirror/orca-config.json audit/slicing-speed/mirror/prusa-config.json --md audit/slicing-speed/mirror/mirror-audit.md`. Validation: automated.

## Method

- **Machine:** one laptop, Intel Core i7-10750H, Linux 7.0. Every slice ran in its own container, pinned to the same 8 logical CPUs (`--cpuset-cpus 0-7`, `--memory 8g`). Orca and Prusa runs were interleaved, so any drift hits both. Wall-clock time is measured inside the container around the slicer process only.
- **Slicers:** OrcaSlicer **2.5.4** (`gpu-batch-orcaslicer:0.0.54`) and PrusaSlicer **2.9.8** (`gpu-batch-prusaslicer:0.0.54`), both native Linux builds from Flathub. Digests are in [`env.json`](../audit/slicing-speed/env.json). PrusaSlicer 3.0.0-beta1 has no Linux build, and timing it under Wine would not be fair. Orca 2.5.4 is upstream, not the fork's build.
- **Settings:** the owner's Neptune 4 Pro presets (0.4 mm nozzle, 0.2 mm layers, 3 walls, 15 % gyroid, Klipper). For Orca they come from `dvystrcil/gpu-batch-docker` `tests/compose/fixtures/orca` (commit `1e0758b`); for Prusa from the CLI mirror [`prusa_args.txt`](../tools/base-comparison-slice/prusa_args.txt). Supports off. The mirror passes the [audit](#prusa-mirror-audit).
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
- The CLI loads an STL faster than the equivalent 3MF: cold STL 2.17 s against project 3MF 2.69 s on the Benchy.

## Data

- [`runs.jsonl`](../audit/slicing-speed/runs.jsonl): every run, with its wall time, exit code, 1-minute load average when it ended, and a SHA-256 of its G-code (without the `; generated by` line).
- [`summary.json`](../audit/slicing-speed/summary.json): medians, spread and distinct-G-code counts per model, slicer and mode.
- [`gui-runs.jsonl`](../audit/slicing-speed/gui-runs.jsonl), [`gui-summary.json`](../audit/slicing-speed/gui-summary.json), [`gui-env.json`](../audit/slicing-speed/gui-env.json): the 90 GUI slices, one row each with its times, logged steps, G-code config values and SHA-256, and the GUI summary.
- [`prusa-avoid-crossing.jsonl`](../audit/slicing-speed/prusa-avoid-crossing.jsonl): 30 Prusa cold slices, with avoid crossing walls on and off. Each row has the value read back from its G-code.
- [`superseded-81/`](../audit/slicing-speed/superseded-81/): the first run, with the unequal Prusa settings, and an earlier run that was discarded for its load.

The CLI rerun's load average stayed at 0.6–5.1, all from the slicers. Two earlier attempts at the rerun on 2026-12-22 are not kept here: other work on the laptop had pushed the load to 7 (CLI) and 20 (GUI).

| Model | Slicer | Mode | Median (s) | Min–max (s) | Distinct G-code |
|---|---|---|---|---|---|
| small | orca | startup | 0.26 | 0.26–0.27 | — |
| small | orca | cold | 0.97 | 0.93–0.99 | 1 |
| small | orca | project | 1.05 | 1.03–1.06 | 1 |
| small | orca | export (1 run) | 1.13 | — | 1 |
| small | orca | cached | 1.18 | 1.15–1.20 | 1 |
| small | prusa | startup | 0.05 | 0.05–0.05 | — |
| small | prusa | cold | 0.92 | 0.90–1.01 | 4 |
| medium | orca | startup | 1.28 | 1.26–1.32 | — |
| medium | orca | cold | 2.17 | 2.11–2.19 | 1 |
| medium | orca | project | 2.69 | 2.66–2.71 | 1 |
| medium | orca | export (1 run) | 2.82 | — | 1 |
| medium | orca | cached | 2.90 | 2.86–2.92 | 1 |
| medium | prusa | startup | 0.24 | 0.24–0.25 | — |
| medium | prusa | cold | 6.28 | 6.12–6.32 | 1 |
| large | orca | startup | 0.50 | 0.49–0.53 | — |
| large | orca | cold | 6.13 | 6.03–6.19 | 1 |
| large | orca | project | 6.24 | 6.20–6.32 | 1 |
| large | orca | export (1 run) | 7.24 | — | 1 |
| large | orca | cached | 7.92 | 7.87–7.99 | 1 |
| large | prusa | startup | 0.07 | 0.07–0.08 | — |
| large | prusa | cold | 7.08 | 7.07–7.11 | 1 |

## Limits

- One machine, one profile. Five runs per cell. Most cells spread under 10 %; the widest is 12 % (Prusa's cold cube, one slow first run: 1.01 s against 0.90–0.93 s).
- Wall time includes process start, preset loading and G-code writing, as a user experiences it. It is not the slicing engine's time alone.
- G-code is not compared between the slicers: different G-code from each is expected. Accuracy is G2's job ([base comparison](base-comparison-prusaslicer-3.0.md) §6 has a feed-rate comparison).
- Nothing was printed. These numbers say nothing about print quality.

## What it means for the project

- Slicing speed supports the current base. With equal settings, Orca is faster on the two larger models, cold and in the GUI, and near a tie on the small cube.
- The proposed G2 criterion (Q19) can start as a **guard**: the corpus run records cold-slice time, and a change that slows a cold slice by more than the run-to-run spread has to say why.
- Orca's CLI slice cache is not worth keeping for speed. The GUI reslice does not use it, so it is G4 material (lean).
- The GUI reslice is where a user waits most often. Orca's is already faster than Prusa's on the two larger models, so there is no gap to close. Its G-code export time is still a candidate for a G2 guard, and the profile names three places to make it cheaper: avoid crossing walls' boundary building (`get_boundary`), which stays on as a setting, the rest of the per-layer pipeline, and seam placement that is redone after a G-code-only change.
