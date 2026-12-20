# 0010: Filament-level feature overrides (outer wall first)

**Status:** Accepted
**Date:** 2026-12-19
**Decided by:** maintainer, 2026-12-19 ("option A"). Claude drafted the comparison and the recommendation.
**Issue:** [#65](https://github.com/dvystrcil/quality-first-slicer/issues/65)
**Baseline cited:** fork `dvystrcil/OrcaSlicer` branch `baseline-2.5.0` at `ee097d9282`. Every `file:line` below is at that commit.

## Context

In OrcaSlicer, the filament decides **when** a layer slows down (`slow_down_layer_time`), but the process decides **how fast** each feature prints. The maintainer's Voron cubes in PETG on the Neptune 4 Pro (#65, with photos in the issue comment) show the result:
- Layers shorter than 8 s are slowed to about 110 mm/s.
- Longer layers (bridges, solid infill) print the outer wall at the full process speed (160–210 mm/s), which leaves visible bands.
- "Don't slow down outer walls" removes the bands, but runs every layer at full speed, and the whole surface gets rougher.

The finish this filament wants is "outer wall at about 110–120 mm/s on every layer". That is a material property, but today the only place to set it is the process profile.

### What OrcaSlicer 2.5.0 already has

| Mechanism | Evidence | What it means here |
|---|---|---|
| Filament overrides of **printer** keys (retraction, z-hop, wipe) | `filament_extruder_override_keys`, `src/libslic3r/PrintConfig.cpp:97`. A loop makes a nullable `filament_<key>` for each one (`:8782-8812`). The Preset key list is at `src/libslic3r/Preset.cpp:1542-1554` | These keys are per-extruder vectors from the printer profile. A process speed is not in that family, so option A is **not** "add `outer_wall_speed` to this list" |
| Filament overrides of a **process** key: ironing | `filament_ironing_flow`, `_spacing`, `_inset`, `_speed` (`PrintConfig.cpp:4191`, `:4203`, `:4215`, `:4227`). These are nullable per-filament floats, and nil means "use the process value" (`:125-138`). They are read at G-code time for the filament that is extruding (`src/libslic3r/GCode.cpp:9554`), and shown on the filament "Setting Overrides" page with an enable checkbox (`src/slic3r/GUI/Tab.cpp:4615-4619`). Upstream added them in OrcaSlicer PR 11194 (`c0c1ddfda0`, 2025-11-17) | A filament override of one process feature speed is **already in the code base, and upstream accepted it**. Option A can copy this pattern exactly |
| Outer-wall speed | `outer_wall_speed`, `PrintConfig.cpp:2702`. A nullable per-nozzle float in `PrintRegionConfig` (`PrintConfig.hpp:1477`), so object and modifier settings can change it. Chosen at `GCode.cpp:9538` (`NOZZLE_CONFIG(outer_wall_speed)`) | The per-filament value has to combine with a per-region, per-nozzle value |
| Outer-wall acceleration | `outer_wall_acceleration`, `PrintConfig.cpp:3888`, in `PrintObjectConfig` (`PrintConfig.hpp:1414`). Chosen at `GCode.cpp:9437` | Same shape, at object level |
| Per-filament speed cap | `filament_max_volumetric_speed`, `PrintConfig.cpp:3188`. Applied to every move at `GCode.cpp:9570` | A filament value that only **lowers** a process speed already exists. It caps the volumetric rate, not a feature's speed |
| Cooling slowdown | `slow_down_for_layer_cooling` (`PrintConfig.cpp:2304`), `slow_down_layer_time` (`:6812`), `slow_down_min_speed` (`:5732`), `dont_slow_down_outer_wall` (`:3035`). All are per filament. `CoolingBuffer` reads them for the current extruder (`src/libslic3r/GCode/CoolingBuffer.cpp:370-374`). With `dont_slow_down_outer_wall`, the outer-wall lines are not marked adjustable (`:456`) | The slowdown runs **after** the feature speed is chosen, and it can only lower a speed |
| Separate outer-wall filament | `outer_wall_filament_id`, `PrintConfig.cpp:5927`; `inner_wall_filament_id`, `:5936` | On a multi-material print, the outer wall has exactly one filament per region |

### What PrusaSlicer 3.0.0-beta1 does

[`docs/base-comparison-prusaslicer-3.0.md` §4.1](../base-comparison-prusaslicer-3.0.md#41-g1-trustworthy-defaults) has the details. In 3.0, each key declares which levels may override it (`overrides_in`). Filament may override 19 keys, plus three filament speed caps (`filament_infill_max_speed` and two others). `external_perimeter_speed` still **cannot** be overridden by filament. Its `consistent_surface` cooling logic keeps the outer perimeters at speed until other features can't absorb the slowdown. This is a design to learn from. No code is copied (AGPL), and this record copies none.

## Option A: Filament caps for outer-wall speed and acceleration (the ironing pattern)

Add two nullable per-filament keys, written the same way as `filament_ironing_speed`:

| New key | Type | Meaning |
|---|---|---|
| `filament_outer_wall_max_speed` | `coFloats`, nullable, nil by default, mm/s, min 1 | Outer-wall speed is `min(outer_wall_speed for this nozzle and region, this value)` when set |
| `filament_outer_wall_max_acceleration` | `coFloats`, nullable, nil by default, mm/s², min 1 | Outer-wall acceleration is `min(outer_wall_acceleration, this value)` when set |

- **Engine:** apply the speed cap once, for the filament that is extruding (as `:9554` does for ironing), at the last point where an outer-wall move's speed is final. That point is just before the volumetric cap at `GCode.cpp:9570`, not in the role branch at `:9538`. Outer-wall speed is also set in two other places: short outer loops get `small_perimeter_speed` in `extrude_loop` (`:8588-8593`), and partly overhanging segments get speeds derived from the base speed (`:9700-9760`). A cap only at `:9538` would miss both. Apply the acceleration cap where `:9437` picks the outer-wall acceleration.
- **Config:** add both keys to `is_filament_extruder_override_key` (`PrintConfig.cpp:130`) and `filament_options_with_variant` (`:10153`), next to the ironing keys.
- **UI:** add two rows to the filament "Setting Overrides" page, with the same enable checkbox.
- **Size:** about the same as OrcaSlicer PR 11194: one config definition each, two engine lines, one UI group.
- **Pros:** smallest change; an existing pattern with upstream precedent; nil means nothing changes; easy to rebase.
- **Cons:** it covers only the keys we name. Each new key is a new override, which is the "fixed list" that upstream issue 12401 complains about.

## Option B: A general override chain

Any key may be overridden at the level where it belongs (printer limits → filament → process → object), as proposed in https://github.com/OrcaSlicer/OrcaSlicer/issues/12401. PrusaSlicer 3.0's `overrides_in` model is a working example.

- **Engine and config:** each key would need a declared set of levels allowed to override it. `Preset`, `PresetBundle::full_config` and `Print::apply` would resolve the chain. The filament tab would need a way to add any key.
- **Size:** a re-architecture of the config system. In PrusaSlicer it came with the 3.0 rewrite (23 new `src/slic3r-*` libraries, see the comparison §5).
- **Pros:** solves the whole class, not just the outer wall.
- **Cons:** very large; conflicts with every upstream config change on each rebase; and the UI question (Question 3) gets much harder, because any value can come from any level.

## Option C: Process overlays selected per material

A new preset type holds a partial process config (for example `outer_wall_speed = 115`). A filament names the overlays it pulls in.

- **Pros:** speeds stay in process-type data. One overlay can serve several filaments.
- **Cons:** a fourth preset type, with its own inheritance, sync and 3MF format. It needs most of option B's resolution logic plus a new preset kind. Stock OrcaSlicer could not read overlays at all.

## Option D: Keep OrcaSlicer's split

Document "one process profile per material" as the answer, with `dont_slow_down_outer_wall` and a lower process `outer_wall_speed`.

- **Pros:** no code.
- **Cons:** this is the situation #65 reports. Process profiles multiply as filaments × qualities, and a filament change silently keeps the wrong wall speed.

## Question 1: Precedence and direction

| Option | Answer |
|---|---|
| A | **Lower only.** The filament value is a cap (`min`), like `filament_max_volumetric_speed`. It can't raise a process, object or modifier speed, so an object setting that is already slower stays slower. Printer limits (`machine_max_*`) still apply afterwards, unchanged. "Raise above the process" is left out on purpose: with a quality-first goal, the filament should protect the surface, not push speed |
| B | Needs an order per key and a rule for raising. Prusa 3.0 lets a lower level replace a value, with printer limits as ceilings |
| C | The overlay replaces process values, so it can raise them unless a cap rule is added |
| D | Not applicable |

## Question 2: Multi-material and toolchanger prints

| Option | Answer |
|---|---|
| A | The cap is per filament and is read for the filament extruding the outer wall (`outer_wall_filament_id`, `PrintConfig.cpp:5927`). On one layer, two objects with different outer-wall filaments each get their own cap. The cooling slowdown already works per extruder (`CoolingBuffer.cpp:370-374`), so each filament's slowdown acts on its own capped speed. Per-nozzle `outer_wall_speed` stays per nozzle, and the cap applies after it |
| B, C | Same per-filament lookup, but at every key the chain touches |
| D | Several process profiles cannot be mixed on one plate, so mixed-material wall speeds are not possible |

## Question 3: Showing where an effective value comes from

| Option | Answer |
|---|---|
| A | First version: the filament "Setting Overrides" page shows the cap with its enable checkbox, as ironing does. The G-code preview's speed view shows the result. **Follow-up:** a hint by the process `outer_wall_speed` field ("capped to 115 mm/s by filament X") when a selected filament caps it. It is not in the first version, and the record does not ask for it |
| B | Needs a per-value "set by" display for every key, which is the hard part of B |
| C | Needs the same for overlays |
| D | Not applicable |

## Question 4: Profile format and compatibility

| Option | Answer |
|---|---|
| A | The keys default to nil, so an OrcaSlicer profile or 3MF without them slices exactly as before. Stock OrcaSlicer, reading one of our filaments or 3MFs with the new keys, drops each unknown key and lists it as unrecognized (`ConfigBase::set_deserialize_nothrow`, `src/libslic3r/Config.cpp:600-615`). The cap is then lost, and the wall prints at the process speed. A test confirms this (see the test plan). Name the keys with a `filament_` prefix only. If upstream ever adds a similar key, map it in `handle_legacy` |
| B | Profiles would carry overrides of any key. Stock OrcaSlicer drops all of them |
| C | A new preset file type that stock OrcaSlicer can't read |
| D | Fully compatible |

## Question 5: Interaction with the cooling slowdown

| Option | Answer |
|---|---|
| A | The cap is applied when the feature speed is chosen, which comes before `CoolingBuffer`, so the slowdown can only lower it further. That gives two useful settings for the #65 cube: (1) cap 115 with `dont_slow_down_outer_wall` **on** gives an outer wall at 115 mm/s on every layer, and the slowdown takes time from other features; (2) cap 115 with it **off** gives 115 on long layers and a slower wall on short layers, so the speed steps between layers are much smaller than today's 110 against 210. A per-filament outer-wall **floor** for the slowdown, like PrusaSlicer's `consistent_surface`, is a separate later change. It is not in this option |
| B, C | Same order of operations |
| D | Today's all-or-nothing `dont_slow_down_outer_wall` |

## Keys in scope (OrcaSlicer 2.5.0, at `ee097d9282`)

Each `PrintConfig.cpp` line is the `this->add("<key>"` line.

| Key | `src/libslic3r/PrintConfig.cpp` | Role in this record |
|---|---|---|
| `outer_wall_speed` | `:2702` | Capped by `filament_outer_wall_max_speed` (option A) |
| `outer_wall_acceleration` | `:3888` | Capped by `filament_outer_wall_max_acceleration` (option A) |
| `outer_wall_jerk` | `:3979` | Considered and left out: no evidence that it causes the bands. It can follow the same pattern later |
| `small_perimeter_speed` | `:2712` | Left out as a key. It is set as a ratio of `outer_wall_speed` (`ratio_over`), but `extrude_loop` reads the process value (`GCode.cpp:8588-8593`), not a capped one. Applying the cap as the last step keeps short outer loops under it too. The unit test covers this |
| `inner_wall_speed` | `:5957` | Left out of the first version, because #65 is about the visible surface. It is the first candidate if one is added |
| `inner_wall_acceleration` | `:3898` | Same as `inner_wall_speed` |
| `overhang_1_4_speed` (and the other overhang speeds) | `:1991` | Left out as keys. Partly overhanging outer-wall segments get speeds derived from the base speed (`GCode.cpp:9700-9760`). Proposed: the cap applies after these, as a ceiling, so it never raises an overhang speed. Fully unsupported segments (`erOverhangPerimeter`) use the bridge speed and are outside the cap. The unit test covers both |
| `dont_slow_down_outer_wall` | `:3035` | Existing filament key, unchanged. It combines with the cap (Question 5) |
| `slow_down_for_layer_cooling` | `:2304` | Existing filament key, unchanged |
| `slow_down_layer_time` | `:6812` | Existing filament key, unchanged |
| `slow_down_min_speed` | `:5732` | Existing filament key, unchanged |
| `filament_max_volumetric_speed` | `:3188` | Existing filament cap. It is the model for "a filament value only lowers" |
| `filament_ironing_speed` | `:4227` | Existing filament override of a process speed. It is the pattern option A copies |

The two new keys don't exist yet. They would be added next to `filament_ironing_speed`.

## Test plan (option A)

**Fixture:** the Voron cube and the maintainer's Neptune 4 Pro presets, used in the comparison §6 (`tools/base-comparison-slice/orca_run.sh`):
- Profiles: `dvystrcil/gpu-batch-docker` `213c932`, `tests/compose/fixtures/orca/`.
- Process: outer wall 200 mm/s, accel 15150.
- Filament: PETG, `slow_down_layer_time` 8 s.

This is the band case in #65.

**Automated G-code check:** slice the fixture three times. Run [`tools/gcode-feature-feedrates.py`](../../tools/gcode-feature-feedrates.py) `--feature "Outer wall" --json` on each result and assert per layer, first layer excepted (it uses the initial-layer speed):

| Run | Filament settings | Expected on every layer after the first |
|---|---|---|
| 1, control | Caps nil | G-code identical to the baseline's, except the config comment lines. Outer-wall max feed is the process value (200 mm/s) on long layers |
| 2 | `filament_outer_wall_max_speed = 115`, `dont_slow_down_outer_wall = 1` | Outer-wall min = max = 115 mm/s |
| 3 | `filament_outer_wall_max_speed = 115`, `dont_slow_down_outer_wall = 0` | Outer-wall max ≤ 115 mm/s, and < 115 on layers under 8 s |

Acceleration gets the same check on the `SET_VELOCITY_LIMIT ACCEL=` lines (Klipper flavor) before outer-wall moves, with `filament_outer_wall_max_acceleration = 7500`.

**Unit test:** a Catch2 case in `tests/fff_print/` slices a small cube with each setting from the table and reads the `F` values on `;TYPE:Outer wall` moves. Further cases cover:
- an object modifier slower than the cap, which must stay slower;
- a short outer loop (`small_perimeter_speed`) and a partly overhanging outer wall, both of which must stay at or under the cap;
- two objects with different outer-wall filaments on one layer;
- loading a filament JSON with the keys into a config without them, which shows the keys dropped and the slice unchanged.

**Physical check:** the maintainer prints the cube with run 2's settings on the Neptune 4 Pro and compares it with cubes 1 and 3 from #65.

**Evidence labels (AGENTS.md):**
- The G-code check and the unit test are **automated** evidence: they show what the G-code commands.
- The surface finish is **unverified** until the physical print. After it, it is **project-hardware physical validation** for this printer and filament only.
- None of this shows that the cap is right for other printers or filaments.

## Recommendation

**Option A.** It fixes the case #65 reports with the smallest change, on a pattern upstream already accepted (filament ironing overrides). It changes nothing unless a filament sets a cap (G1: no default changes), and it leaves room for B later, because a cap key maps directly onto a general chain.

B and C are worth revisiting only if more material-dependent process keys turn up. Two candidates are the inner-wall speed and an outer-wall floor for the cooling slowdown. Until then, they cost far more than they return. D is what #65 reports as the problem.

Not in this record: implementation, and any default value for the caps. Each profile that sets one is a separate profile change, under the G1 rules.

## Decision

**Option A.** Add `filament_outer_wall_max_speed` and `filament_outer_wall_max_acceleration` as nullable per-filament caps, built like `filament_ironing_speed`:
- Each cap only lowers the outer-wall value.
- The caps are nil by default.
- The speed cap is applied as the last step for every outer-wall move.

The implementation is a separate change in `dvystrcil/OrcaSlicer`, with the tests from the test plan. Options B and C stay open for later, if more material-dependent process keys turn up.
