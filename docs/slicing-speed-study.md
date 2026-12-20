# Slicing speed: OrcaSlicer vs PrusaSlicer, cold slices and reslices

**Date:** 2026-12-20 · **Evidence level:** automated (CLI timing on one machine) · **Published:** [dvystrcil.github.io/quality-first-slicer/slicing-speed.html](https://dvystrcil.github.io/quality-first-slicer/slicing-speed.html)

**Builds on:** the product vision's non-goal, "making slicing faster at the cost of G-code accuracy or reliability", and the proposed G2 slicing-speed criterion in [goals.md](goals.md) (Q19).

## Question

The owner's working belief was that PrusaSlicer is faster on a cold slice, while OrcaSlicer is faster on a reslice because it caches. This study measures both claims from the command line, on three models of rising complexity.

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

### What this does not answer

The reslice users feel is in the GUI. Both GUIs keep the sliced object in memory, so a setting change re-runs only the steps it invalidates. This study does not measure that: neither CLI keeps state between runs. The owner's "Orca caches" observation is most likely this in-memory reuse, and the next measurement should time it in both GUIs, for example by changing the outer-wall speed and timing the reslice.

Orca's `result.json` reports `sliced_time_with_cache` (3 s against `sliced_time` 6 s on the Bunny). That is the engine's own count of the time left after the cacheable steps. It is not what a CLI reslice achieves, as finding 4 shows.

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

- One machine, one profile, CLI only. Five runs per cell. Most cells spread under 5 %; the widest are 13–14 % (Orca 3MF modes on the Benchy, one slow run each) and the first Prusa cube run (0.92 s against 0.75–0.78 s).
- Wall time includes process start, preset loading and G-code writing, as a user experiences it. It is not the slicing engine's time alone.
- G-code is not compared between the slicers: different G-code from each is expected. Accuracy is G2's job ([base comparison](base-comparison-prusaslicer-3.0.md) §6 has a feed-rate comparison).
- Nothing was printed. These numbers say nothing about print quality.

## What it means for the project

- Slicing speed is not a reason to prefer either base. Neither is consistently faster, and the biggest gap (Benchy) favours Orca, the current base.
- The proposed G2 criterion (Q19) can start as a **guard**: the corpus run records cold-slice time, and a change that slows a cold slice by more than the run-to-run spread has to say why.
- Orca's CLI slice cache is not worth keeping for speed. It is G4 material (lean) once the GUI reslice has been measured.
