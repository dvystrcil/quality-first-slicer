#!/usr/bin/env python3
"""Does prusa_args.txt mirror the owner's Orca preset? An option-by-option audit (issue 81).

    python3 tools/base-comparison-slice/mirror_audit.py ORCA.json PRUSA.json [--args prusa_args.txt]
        [--md OUT.md] [--json OUT.json]

ORCA.json and PRUSA.json are the configs a slice used: the G-code config blocks that
tools/slice-timing/gui/run_gui.py saves per row (logs/<run>-<mode>.config.json). Orca's is first made
effective (effective_orca): its filament overrides replace the printer's retraction values, as the
G-code shows (0.4 mm at F1200, not the printer's 0.8 mm at 40 mm/s). With --args, the
options in prusa_args.txt are laid over PRUSA.json, so a fixed prusa_args.txt can be checked before the
slices are rerun.

Every PrusaSlicer option gets one status:
  match          the Orca option (same name or RENAME) has the same value (after VALUES)
  mismatch       it differs, and no decision explains why
  accepted       it differs, and DECISIONS says why that is right for this comparison
  not used       the option has no effect on this print (NOT_USED says why: supports off, one extruder)
  no equivalent  Orca has no such option (NO_EQUIV says what Orca does instead)
  unmapped       nobody has looked at it yet
gate() lists the mismatched and unmapped options; the test suite requires it to be empty. Orca-only
options are listed apart (ORCA_ONLY): the features Prusa cannot be asked to do.
Exit 1 when the gate fails; prints "mirror-audit: OK" otherwise.
"""
import argparse
import json
import re
import sys
from pathlib import Path

# PrusaSlicer name -> OrcaSlicer name, for options Orca renamed.
RENAME = {
    # speeds
    "external_perimeter_speed": "outer_wall_speed", "perimeter_speed": "inner_wall_speed",
    "infill_speed": "sparse_infill_speed", "solid_infill_speed": "internal_solid_infill_speed",
    "top_solid_infill_speed": "top_surface_speed", "gap_fill_speed": "gap_infill_speed",
    "first_layer_speed": "initial_layer_speed", "first_layer_infill_speed": "initial_layer_infill_speed",
    "max_print_speed": None,  # Prusa's auto-speed cap; Orca has no auto speed
    # accelerations
    "external_perimeter_acceleration": "outer_wall_acceleration", "perimeter_acceleration": "inner_wall_acceleration",
    "infill_acceleration": "sparse_infill_acceleration", "solid_infill_acceleration": "internal_solid_infill_acceleration",
    "top_solid_infill_acceleration": "top_surface_acceleration", "first_layer_acceleration": "initial_layer_acceleration",
    # extrusion widths
    "extrusion_width": "line_width", "external_perimeter_extrusion_width": "outer_wall_line_width",
    "perimeter_extrusion_width": "inner_wall_line_width", "infill_extrusion_width": "sparse_infill_line_width",
    "solid_infill_extrusion_width": "internal_solid_infill_line_width",
    "top_infill_extrusion_width": "top_surface_line_width", "first_layer_extrusion_width": "initial_layer_line_width",
    "first_layer_height": "initial_layer_print_height",
    # shells and infill
    "perimeters": "wall_loops", "top_solid_layers": "top_shell_layers", "bottom_solid_layers": "bottom_shell_layers",
    "top_solid_min_thickness": "top_shell_thickness", "bottom_solid_min_thickness": "bottom_shell_thickness",
    "fill_density": "sparse_infill_density", "fill_pattern": "sparse_infill_pattern",
    "top_fill_pattern": "top_surface_pattern", "bottom_fill_pattern": "bottom_surface_pattern",
    "fill_angle": "infill_direction", "infill_overlap": "infill_wall_overlap", "infill_first": "is_infill_first",
    "solid_infill_below_area": "minimum_sparse_infill_area", "infill_every_layers": "infill_combination",
    "bridge_flow_ratio": "bridge_flow", "extrusion_multiplier": "filament_flow_ratio",
    "perimeter_generator": "wall_generator", "thin_walls": "detect_thin_wall", "overhangs": "detect_overhang_wall",
    "external_perimeters_first": "wall_sequence", "xy_size_compensation": "xy_contour_compensation",
    "gcode_resolution": "resolution", "spiral_vase": "spiral_mode", "skirts": "skirt_loops",
    "brim_separation": "brim_object_gap", "only_one_perimeter_first_layer": "only_one_wall_first_layer",
    "top_one_perimeter_type": "only_one_wall_top", "seam_gap_distance": "seam_gap",
    "dont_support_bridges": "bridge_no_support",
    # temperatures
    "temperature": "nozzle_temperature", "first_layer_temperature": "nozzle_temperature_initial_layer",
    "bed_temperature": "hot_plate_temp", "first_layer_bed_temperature": "hot_plate_temp_initial_layer",
    # cooling
    "cooling": "slow_down_for_layer_cooling", "slowdown_below_layer_time": "slow_down_layer_time",
    "min_print_speed": "slow_down_min_speed", "fan_below_layer_time": "fan_cooling_layer_time",
    "max_fan_speed": "fan_max_speed", "min_fan_speed": "fan_min_speed",
    "disable_fan_first_layers": "close_fan_the_first_x_layers", "bridge_fan_speed": "overhang_fan_speed",
    # retraction and travel
    "retract_length": "retraction_length", "retract_speed": "retraction_speed", "deretract_speed": "deretraction_speed",
    "retract_lift": "z_hop", "retract_before_travel": "retraction_minimum_travel",
    "retract_layer_change": "retract_when_changing_layer",
    "only_retract_when_crossing_perimeters": "reduce_infill_retraction",
    "avoid_crossing_perimeters": "reduce_crossing_wall", "avoid_crossing_perimeters_max_detour": "max_travel_detour_distance",
    # output
    "machine_limits_usage": "emit_machine_limits_to_gcode", "gcode_label_objects": "exclude_object",
    "arc_fitting": "enable_arc_fitting", "enable_dynamic_overhang_speeds": "enable_overhang_speed",
    # Prusa's speed for an overlap of 0/25/50/75 % with the layer below; Orca's for an overhang of
    # 75-100/50-75/25-50/10-25 % of the line width. The bands line up only roughly.
    "overhang_speed_0": "overhang_4_4_speed", "overhang_speed_1": "overhang_3_4_speed",
    "overhang_speed_2": "overhang_2_4_speed", "overhang_speed_3": "overhang_1_4_speed",
    "complete_objects": "print_sequence",
    # custom G-code
    "start_gcode": "machine_start_gcode", "end_gcode": "machine_end_gcode",
    "before_layer_gcode": "before_layer_change_gcode", "layer_gcode": "layer_change_gcode",
    "toolchange_gcode": "change_filament_gcode", "start_filament_gcode": "filament_start_gcode",
    "end_filament_gcode": "filament_end_gcode", "pause_print_gcode": "machine_pause_gcode",
}

# (prusa_key, prusa value) -> the Orca value that means the same.
VALUES = {
    "machine_limits_usage": {"time_estimate_only": "0", "emit_to_gcode": "1"},
    "gcode_label_objects": {"disabled": "0", "octoprint": "1", "firmware": "1"},
    "complete_objects": {"0": "by layer", "1": "by object"},
    "external_perimeters_first": {"0": "inner wall/outer wall", "1": "outer wall/inner wall"},
    "ensure_vertical_shell_thickness": {"enabled": "ensure_all", "disabled": "none", "partial": "ensure_critical_only"},
    "fuzzy_skin": {"none": "disabled_fuzzy"},
    "top_one_perimeter_type": {"none": "0", "top": "1"},
    "fill_pattern": {"monotoniclines": "monotonicline"}, "top_fill_pattern": {"monotoniclines": "monotonicline"},
    "bottom_fill_pattern": {"monotoniclines": "monotonicline"},
    "overhang_speed_3": {"100%": "0"},  # no slowdown: Orca writes 0, Prusa 100 % of the wall speed
    "brim_type": {"no_brim": "no_brim", "outer_only": "outer_only"},
}

# Prusa options that have no effect on this print, and why.
NOT_USED_PREFIX = {
    "support_material": "supports are off in both (support_material = 0, enable_support = 0)",
    "support_tree_": "supports are off in both",
    "wipe_tower": "one extruder: no wipe tower in either",
    "wiping_volumes": "one extruder: no wipe tower in either",
    "filament_retract_": "per-filament overrides left at nil: the print values apply",
    "filament_travel_": "per-filament overrides left at nil: the print values apply",
    "filament_deretract_speed": "per-filament override left at nil",
    "filament_cooling_": "single-extruder MMU ramming: one extruder, not used",
    "filament_loading_": "MMU loading: one extruder, not used",
    "filament_unloading_": "MMU unloading: one extruder, not used",
    "filament_multitool_": "multi-tool ramming: one extruder, not used",
    "filament_stamping_": "MMU stamping: one extruder, not used",
    "scarf_seam_": "scarf seams off in both (Prusa scarf_seam_placement = nowhere, Orca seam_slope_type = none)",
    "ironing": "ironing off in both (Prusa ironing = 0, Orca ironing_type = no ironing)",
    "raft_": "no raft in either (raft_layers = 0)",
    "interlocking_": "multi-material interlocking: one material, not used",
    "mmu_": "multi-material: one material, not used",
    "overhang_fan_speed_": "dynamic fan speeds are off in Prusa (enable_dynamic_fan_speeds = 0)",
    "custom_parameters_": "free-form metadata, no effect on the G-code",
    "machine_max_": "limits used for the time estimate only (machine_limits_usage = time_estimate_only)",
    "machine_min_": "limits used for the time estimate only",
    "host_": "network upload settings",
    "bed_custom_": "GUI bed model",
    "draft_shield": "skirt shield off in both (disabled)",
    "fuzzy_skin_": "fuzzy skin off in both",
    "thumbnails": "preview images in the file header; Orca's cost is timed separately (variant no-thumbnails)",
}
NOT_USED = {
    "infill_extruder": "one extruder", "solid_infill_extruder": "one extruder", "perimeter_extruder": "one extruder",
    "single_extruder_multi_material": "one extruder", "single_extruder_multi_material_priming": "one extruder",
    "extruder_colour": "display only", "filament_colour": "display only", "filament_notes": "text",
    "filament_settings_id": "profile name", "print_settings_id": "profile name", "printer_settings_id": "profile name",
    "physical_printer_settings_id": "profile name", "printer_model": "profile name", "printer_variant": "profile name",
    "printer_vendor": "profile name", "default_filament_profile": "profile name", "default_print_profile": "profile name",
    "notes": "text", "printer_notes": "text", "template_custom_gcode": "text", "post_process": "none in either",
    "output_filename_format": "file name only", "filament_vendor": "text", "filament_cost": "cost estimate only",
    "filament_density": "weight estimate only", "filament_spool_weight": "weight estimate only",
    "filament_type": "label only for this print (no per-type logic used)", "filament_soluble": "one material",
    "filament_abrasive": "label only", "nozzle_high_flow": "label only", "filament_toolchange_delay": "one extruder",
    "filament_minimal_purge_on_wipe_tower": "one extruder", "filament_ramming_parameters": "one extruder",
    "filament_flush_speed": "one extruder", "filament_flush_volume": "one extruder",
    "filament_purge_multiplier": "one extruder", "filament_load_time": "one extruder",
    "filament_unload_time": "one extruder", "filament_wipe": "per-filament override left at nil",
    "retract_length_toolchange": "one extruder", "retract_restart_extra_toolchange": "one extruder",
    "cooling_tube_length": "MMU", "cooling_tube_retraction": "MMU", "extra_loading_move": "MMU",
    "parking_pos_retraction": "MMU", "high_current_on_filament_swap": "MMU", "toolchange_ordering": "one extruder",
    "ooze_prevention": "one extruder", "standby_temperature_delta": "one extruder", "idle_temperature": "one extruder",
    "multimaterial_purging": "one extruder", "wipe_into_infill": "one extruder", "wipe_into_objects": "one extruder",
    "color_change_gcode": "no color change in the print", "colorprint_heights": "no color change in the print",
    "between_objects_gcode": "one object", "duplicate_distance": "one object",
    "extruder_clearance_height": "one object, printed by layer", "extruder_clearance_radius": "one object, printed by layer",
    "max_print_height": "the model is far below it", "z_offset": "0 in both", "extruder_offset": "one extruder",
    "chamber_temperature": "0 in both", "chamber_minimal_temperature": "0 in both",
    "printer_technology": "FFF in both", "bed_shape": "set to the same 235 x 235 mm bed",
    "gcode_comments": "0 in both", "gcode_substitutions": "none", "binary_gcode": "0: plain text as Orca",
    "autoemit_temperature_commands": "start G-code sets the temperatures in both",
    "bed_temperature_extruder": "one extruder", "variable_layer_height": "no variable layer height in either",
    "remaining_times": "M73 progress lines; Orca writes them too",
    "silent_mode": "time estimate only", "use_volumetric_e": "0", "used_filament_compensation": "estimate only",
    "first_layer_speed_over_raft": "no raft", "first_layer_acceleration_over_raft": "no raft",
    "slicing_mode": "regular in both", "slice_closing_radius": "decided in DECISIONS",
    "min_layer_height": "variable layer height only", "max_layer_height": "variable layer height only",
    "filament_shrinkage_compensation_z": "Z scale; 0 % in Prusa means none, 100 % in Orca means none",
    "filament_shrinkage_compensation_xy": "XY scale; 0 % in Prusa means none",
    "travel_speed_z": "0 in both", "skirt_height": "no skirt printed (skirts/skirt_loops decided)",
    "extrusion_axis": "E in both; Orca has no such option", "pause_print_gcode": "no pause in the print",
    "toolchange_gcode": "one extruder: no tool change",
    "brim_type": "no brim in either (Prusa brim_width = 0, Orca brim_type = no_brim)",
    "brim_width": "no brim in either", "brim_separation": "no brim in either",
    "dont_support_bridges": "supports are off in both",
    "min_skirt_length": "no skirt printed", "skirt_distance": "no skirt printed",
}

# Prusa options Orca does not have, and what Orca does instead.
NO_EQUIV = {
    "extra_perimeters": "Prusa adds walls where a slope would leave gaps; Orca has no such step, so it is off",
    "automatic_extrusion_widths": "Prusa-only switch; off, so the explicit widths apply as in Orca",
    "automatic_infill_combination": "Prusa-only; off", "automatic_infill_combination_max_layer_height": "Prusa-only; off",
    "avoid_crossing_curled_overhangs": "Prusa-only; off", "cooling_slowdown_logic": "Prusa 3.0 option; see base comparison",
    "cooling_perimeter_transition_distance": "Prusa 3.0 option; 0", "enable_dynamic_fan_speeds": "Prusa-only; off",
    "fan_always_on": "Prusa-only switch; Orca keeps the fan at fan_min_speed",
    "gap_fill_enabled": "Prusa switch; Orca fills gaps by gap_fill_target",
    "filament_infill_max_speed": "Prusa 3.0; 0 = off", "filament_infill_max_crossing_speed": "Prusa 3.0; 0 = off",
    "filament_seam_gap_distance": "per-filament seam gap; Prusa default",
    "first_layer_infill_speed": "Prusa 2.9 per-feature first-layer speed; 0 = first_layer_speed",
    "resolution": "Prusa's input-mesh simplification, 0 = off; Orca's resolution is the G-code one (gcode_resolution)",
    "infill_every_layers": "combine infill; 1 = off",
    "max_volumetric_extrusion_rate_slope_negative": "pressure equalizer; 0 = off",
    "max_volumetric_extrusion_rate_slope_positive": "pressure equalizer; 0 = off",
    "max_volumetric_speed": "print-level cap; 0 = off (the filament cap applies in both)",
    "over_bridge_speed": "Prusa 2.9; 0 = off",
    "prefer_clockwise_movements": "Prusa-only; off", "solid_infill_every_layers": "0 = off",
    "travel_lift_before_obstacle": "Prusa z-hop variant; no lift in either",
    "travel_max_lift": "Prusa z-hop ramp; no lift in either", "travel_ramping_lift": "off",
    "travel_short_distance_acceleration": "Prusa 3.0; 0 = off", "travel_slope": "no lift in either",
    "retract_lift_below": "no lift in either", "retract_lift_above": "no lift in either",
    "staggered_inner_seams": "off in both", "max_print_speed": "auto speed; explicit speeds apply",
}

# Mismatches that are right for this comparison, and why.
CUSTOM = ("custom G-code text: Orca's are the owner's Klipper macros (PRINT_START, PARK_TOOLHEAD), Prusa's "
          "its defaults. Text only: they add no slicing or export work")
DECISIONS = {
    "infill_acceleration": "same value: Orca's 100 % is of default_acceleration 15150",
    "solid_infill_acceleration": "same value: Orca's 100 % is of default_acceleration 15150",
    "bridge_acceleration": "same value: Orca's 50 % is of outer_wall_acceleration 15150 = 7575",
    "external_perimeters_first": "Orca prints walls inner-outer-inner (wall_sequence); Prusa has no such order",
    "machine_limits_usage": "Orca writes its machine limits into the start of the G-code (M201/M203); Prusa uses "
                            "them for the time estimate only. A few header lines, no slicing work",
    "start_gcode": CUSTOM, "end_gcode": CUSTOM, "before_layer_gcode": CUSTOM, "layer_gcode": CUSTOM,
    "start_filament_gcode": CUSTOM, "end_filament_gcode": CUSTOM,
}

ORCA_ONLY = {
    "fan_speedup_time / fan_kickstart": "fan mover: emits fan changes ahead of time (Orca-only)",
    "enable_pressure_advance / pressure_advance": "PA written into the G-code (Prusa leaves it to the firmware)",
    "slow_down_layers": "speed ramp over the first layers",
    "wipe_on_loops": "wipe inward after a wall loop",
    "precise_outer_wall": "outer wall position correction",
}


# Orca's m_filament_retract_keys (PrintConfig.cpp): a filament preset's "filament_<key>" replaces the
# printer's <key> unless it is nil.
FILAMENT_RETRACT_KEYS = ("deretraction_speed", "retract_after_wipe", "retract_before_wipe", "retract_lift_above",
                         "retract_lift_below", "retract_lift_enforce", "retract_restart_extra",
                         "retract_when_changing_layer", "retraction_length", "retraction_minimum_travel",
                         "retraction_speed", "wipe", "wipe_distance", "z_hop", "z_hop_types")


def effective_orca(cfg):
    """The values Orca's G-code really uses: the filament's retraction overrides applied, and the flow
    ratio as GCode.cpp computes it (print_flow_ratio x filament_flow_ratio). A copy; cfg is not changed."""
    out = dict(cfg)
    for k in FILAMENT_RETRACT_KEYS:
        v = cfg.get(f"filament_{k}")
        if v is not None and v.split(",")[0].strip().strip('"') not in ("nil", ""):
            out[k] = v
    if "print_flow_ratio" in cfg and "filament_flow_ratio" in cfg:
        f = float(cfg["print_flow_ratio"]) * float(cfg["filament_flow_ratio"].split(",")[0])
        out["filament_flow_ratio"] = f"{f:.6g}"
    return out


def args_config(text):
    """prusa_args.txt as {key: value}: "--foo-bar X" -> foo_bar = X, a bare flag -> "1", "--no-x" -> x = "0"."""
    out = {}
    for line in text.splitlines():
        line = line.strip()
        if not line.startswith("--"):
            continue
        opt, _, value = line[2:].partition(" ")
        key = opt.replace("-", "_")
        if not value:
            if key.startswith("no_"):
                out[key[3:]] = "0"
            else:
                out[key] = "1"
        else:
            out[key] = value.strip()
    return out


def args_misses(args, cfg):
    """The prusa_args.txt options (args_config) a slice's config block (cfg) does not show: proof that
    PrusaSlicer did not take an option. bed_shape is left out: the harness writes it in another form."""
    return [f"{k}: {v} asked, {cfg.get(k)} in the G-code" for k, v in sorted(args.items())
            if k != "bed_shape" and (k not in cfg or not same(v, cfg[k]))]


def _num(v):
    try:
        return float(v)
    except ValueError:
        return None


def same(a, b):
    """True when two config values mean the same: quotes dropped, per-extruder lists cut to the first
    entry, numbers compared as numbers (to a relative 1e-4)."""
    a, b = (str(v).strip().strip('"') for v in (a, b))
    a, b = a.split(",")[0].strip(), b.split(",")[0].strip()
    if a == b:
        return True
    x, y = _num(a), _num(b)
    # relative 1e-4: a value written with 4 significant digits (0.9571) matches Orca's 0.957099
    return x is not None and y is not None and abs(x - y) <= 1e-4 * max(abs(x), abs(y), 1e-12)


def _not_used(key):
    if key in NOT_USED:
        return NOT_USED[key]
    return next((why for p, why in NOT_USED_PREFIX.items() if key.startswith(p)), None)


def audit(orca, prusa, decisions=None):
    """One row per Prusa option: prusa_key, orca_key, prusa, orca, status, and the reason or decision."""
    decisions = DECISIONS if decisions is None else decisions
    rows = []
    for key in sorted(prusa):
        okey = RENAME.get(key, key if key in orca else None)
        row = {"prusa_key": key, "orca_key": okey, "prusa": prusa[key], "orca": orca.get(okey) if okey else None}
        if key in NO_EQUIV:
            row.update(status="no equivalent", why=NO_EQUIV[key])
        elif _not_used(key) and key not in decisions:
            row.update(status="not used", why=_not_used(key))
        elif okey is None or okey not in orca:
            row.update(status="unmapped")
        else:
            want = VALUES.get(key, {}).get(prusa[key].strip('"'), prusa[key])
            if same(want, orca[okey]):
                row["status"] = "match"
            elif key in decisions:
                row.update(status="accepted", decision=decisions[key])
            else:
                row["status"] = "mismatch"
        rows.append(row)
    return rows


def gate(rows):
    return [f"{r['prusa_key']}: {r['status']}" for r in rows if r["status"] in ("mismatch", "unmapped")]


def markdown(rows):
    out = ["| Prusa option | Orca option | Prusa | Orca | Status | Why |", "|---|---|---|---|---|---|"]
    cut = lambda v: "" if v is None else (str(v)[:40] + ("…" if len(str(v)) > 40 else "")).replace("|", "\\|")
    for r in rows:
        out.append(f"| `{r['prusa_key']}` | {'`' + r['orca_key'] + '`' if r['orca_key'] else '—'} | {cut(r['prusa'])} | "
                   f"{cut(r['orca'])} | {r['status']} | {cut(r.get('why') or r.get('decision') or '')} |")
    return "\n".join(out)


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("orca")
    ap.add_argument("prusa")
    ap.add_argument("--args", help="prusa_args.txt to lay over PRUSA")
    ap.add_argument("--md")
    ap.add_argument("--json")
    a = ap.parse_args(argv)
    orca, prusa = effective_orca(json.loads(Path(a.orca).read_text())), json.loads(Path(a.prusa).read_text())
    if a.args:
        prusa.update(args_config(Path(a.args).read_text()))
    rows = audit(orca, prusa)
    if a.md:
        Path(a.md).write_text(markdown(rows) + "\n")
    if a.json:
        Path(a.json).write_text(json.dumps(rows, indent=1) + "\n")
    counts = {}
    for r in rows:
        counts[r["status"]] = counts.get(r["status"], 0) + 1
    print(json.dumps(counts, sort_keys=True))
    bad = gate(rows)
    for b in bad:
        print(b)
    if bad:
        print(f"mirror-audit: {len(bad)} option(s) need a fix or a decision")
        return 1
    print("mirror-audit: OK")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
