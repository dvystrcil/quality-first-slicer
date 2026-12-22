| Prusa option | Orca option | Prusa | Orca | Status | Why |
|---|---|---|---|---|---|
| `arc_fitting` | `enable_arc_fitting` | disabled | disabled | match |  |
| `autoemit_temperature_commands` | — | 1 |  | not used | start G-code sets the temperatures in bo… |
| `automatic_extrusion_widths` | — | 0 |  | no equivalent | Prusa-only switch; off, so the explicit … |
| `automatic_infill_combination` | — | 0 |  | no equivalent | Prusa-only; off |
| `automatic_infill_combination_max_layer_height` | — | 100% |  | no equivalent | Prusa-only; off |
| `avoid_crossing_curled_overhangs` | — | 0 |  | no equivalent | Prusa-only; off |
| `avoid_crossing_perimeters` | `reduce_crossing_wall` | 1 | 1 | match |  |
| `avoid_crossing_perimeters_max_detour` | `max_travel_detour_distance` | 0 | 0 | match |  |
| `bed_custom_model` | `bed_custom_model` |  |  | not used | GUI bed model |
| `bed_custom_texture` | `bed_custom_texture` |  |  | not used | GUI bed model |
| `bed_shape` | `bed_shape` | 0x0,235x0,235x235,0x235 | 0x0,235x0,235x235,0x235 | not used | set to the same 235 x 235 mm bed |
| `bed_temperature` | `hot_plate_temp` | 75 | 75 | match |  |
| `bed_temperature_extruder` | — | 0 |  | not used | one extruder |
| `before_layer_gcode` | `before_layer_change_gcode` |  | ;BEFORE_LAYER_CHANGE\nG92 E0\n;[layer_z]… | accepted | custom G-code text: Orca's are the owner… |
| `between_objects_gcode` | — |  |  | not used | one object |
| `binary_gcode` | — | 0 |  | not used | 0: plain text as Orca |
| `bottom_fill_pattern` | `bottom_surface_pattern` | monotonic | monotonic | match |  |
| `bottom_solid_layers` | `bottom_shell_layers` | 4 | 4 | match |  |
| `bottom_solid_min_thickness` | `bottom_shell_thickness` | 0.8 | 0.8 | match |  |
| `bridge_acceleration` | `bridge_acceleration` | 7575 | 50% | accepted | same value: Orca's 50 % is of outer_wall… |
| `bridge_angle` | `bridge_angle` | 0 | 0 | match |  |
| `bridge_fan_speed` | `overhang_fan_speed` | 75 | 75 | match |  |
| `bridge_flow_ratio` | `bridge_flow` | 1 | 1 | match |  |
| `bridge_speed` | `bridge_speed` | 50 | 50 | match |  |
| `brim_separation` | `brim_object_gap` | 0 | 0.1 | not used | no brim in either |
| `brim_type` | `brim_type` | outer_only | no_brim | not used | no brim in either (Prusa brim_width = 0,… |
| `brim_width` | `brim_width` | 0 | 9 | not used | no brim in either |
| `chamber_minimal_temperature` | `chamber_minimal_temperature` | 0 | 0 | not used | 0 in both |
| `chamber_temperature` | `chamber_temperature` | 0 | 0 | not used | 0 in both |
| `color_change_gcode` | — | M600 |  | not used | no color change in the print |
| `colorprint_heights` | — |  |  | not used | no color change in the print |
| `complete_objects` | `print_sequence` | 0 | by layer | match |  |
| `cooling` | `slow_down_for_layer_cooling` | 1 | 1 | match |  |
| `cooling_perimeter_transition_distance` | — | 0 |  | no equivalent | Prusa 3.0 option; 0 |
| `cooling_slowdown_logic` | — | uniform_cooling |  | no equivalent | Prusa 3.0 option; see base comparison |
| `cooling_tube_length` | `cooling_tube_length` | 5 | 0 | not used | MMU |
| `cooling_tube_retraction` | `cooling_tube_retraction` | 91.5 | 0 | not used | MMU |
| `custom_parameters_filament` | — | "" |  | not used | free-form metadata, no effect on the G-c… |
| `custom_parameters_print` | — |  |  | not used | free-form metadata, no effect on the G-c… |
| `custom_parameters_printer` | — |  |  | not used | free-form metadata, no effect on the G-c… |
| `default_acceleration` | `default_acceleration` | 15150 | 15150 | match |  |
| `default_filament_profile` | `default_filament_profile` |  | "Elegoo PLA @EN4 Series" | not used | profile name |
| `default_print_profile` | `default_print_profile` |  | 0.20mm Standard @Elegoo N4Pro 0.4 nozzle | not used | profile name |
| `deretract_speed` | `deretraction_speed` | 40 | 40 | match |  |
| `disable_fan_first_layers` | `close_fan_the_first_x_layers` | 3 | 3 | match |  |
| `dont_support_bridges` | `bridge_no_support` | 1 | 0 | not used | supports are off in both |
| `draft_shield` | `draft_shield` | disabled | disabled | not used | skirt shield off in both (disabled) |
| `duplicate_distance` | — | 6 |  | not used | one object |
| `elefant_foot_compensation` | `elefant_foot_compensation` | 0.1 | 0.1 | match |  |
| `enable_dynamic_fan_speeds` | — | 0 |  | no equivalent | Prusa-only; off |
| `enable_dynamic_overhang_speeds` | `enable_overhang_speed` | 1 | 1 | match |  |
| `end_filament_gcode` | `filament_end_gcode` | "; Filament-specific end gcode \n;END gc… | "; filament end gcode\n" | accepted | custom G-code text: Orca's are the owner… |
| `end_gcode` | `machine_end_gcode` | M104 S0 ; turn off temperature\nG28 X0  … | PRINT_END\n_SP_PRINT_END\n | accepted | custom G-code text: Orca's are the owner… |
| `ensure_vertical_shell_thickness` | `ensure_vertical_shell_thickness` | enabled | ensure_all | match |  |
| `external_perimeter_acceleration` | `outer_wall_acceleration` | 15150 | 15150 | match |  |
| `external_perimeter_extrusion_width` | `outer_wall_line_width` | 0.42 | 0.42 | match |  |
| `external_perimeter_speed` | `outer_wall_speed` | 200 | 200 | match |  |
| `external_perimeters_first` | `wall_sequence` | 0 | inner-outer-inner wall | accepted | Orca prints walls inner-outer-inner (wal… |
| `extra_loading_move` | `extra_loading_move` | -2 | 0 | not used | MMU |
| `extra_perimeters` | — | 0 |  | no equivalent | Prusa adds walls where a slope would lea… |
| `extra_perimeters_on_overhangs` | `extra_perimeters_on_overhangs` | 0 | 0 | match |  |
| `extruder_clearance_height` | — | 20 |  | not used | one object, printed by layer |
| `extruder_clearance_radius` | `extruder_clearance_radius` | 20 | 47 | not used | one object, printed by layer |
| `extruder_colour` | `extruder_colour` | "" | #F2754E | not used | display only |
| `extruder_offset` | `extruder_offset` | 0x0 | -2.5x-3.5 | not used | one extruder |
| `extrusion_axis` | — | E |  | not used | E in both; Orca has no such option |
| `extrusion_multiplier` | `filament_flow_ratio` | 0.9571 | 0.957099 | match |  |
| `extrusion_width` | `line_width` | 0.42 | 0.42 | match |  |
| `fan_always_on` | — | 0 |  | no equivalent | Prusa-only switch; Orca keeps the fan at… |
| `fan_below_layer_time` | `fan_cooling_layer_time` | 20 | 20 | match |  |
| `filament_abrasive` | — | 0 |  | not used | label only |
| `filament_colour` | `filament_colour` | #29B2B2 | #F2754E | not used | display only |
| `filament_cooling_final_speed` | `filament_cooling_final_speed` | 3.4 | 0 | not used | single-extruder MMU ramming: one extrude… |
| `filament_cooling_initial_speed` | `filament_cooling_initial_speed` | 2.2 | 0 | not used | single-extruder MMU ramming: one extrude… |
| `filament_cooling_moves` | `filament_cooling_moves` | 4 | 0 | not used | single-extruder MMU ramming: one extrude… |
| `filament_cost` | `filament_cost` | 0 | 14 | not used | cost estimate only |
| `filament_density` | `filament_density` | 0 | 1.29 | not used | weight estimate only |
| `filament_deretract_speed` | — | nil |  | not used | per-filament override left at nil |
| `filament_diameter` | `filament_diameter` | 1.75 | 1.75 | match |  |
| `filament_flush_speed` | — | 0 |  | not used | one extruder |
| `filament_flush_volume` | — | 0 |  | not used | one extruder |
| `filament_infill_max_crossing_speed` | — | 0 |  | no equivalent | Prusa 3.0; 0 = off |
| `filament_infill_max_speed` | — | 0 |  | no equivalent | Prusa 3.0; 0 = off |
| `filament_load_time` | — | 0 |  | not used | one extruder |
| `filament_loading_speed` | `filament_loading_speed` | 28 | 0 | not used | MMU loading: one extruder, not used |
| `filament_loading_speed_start` | `filament_loading_speed_start` | 3 | 0 | not used | MMU loading: one extruder, not used |
| `filament_max_volumetric_speed` | `filament_max_volumetric_speed` | 32 | 32 | match |  |
| `filament_minimal_purge_on_wipe_tower` | `filament_minimal_purge_on_wipe_tower` | 15 | 0 | not used | one extruder |
| `filament_multitool_ramming` | `filament_multitool_ramming` | 0 | 0 | not used | multi-tool ramming: one extruder, not us… |
| `filament_multitool_ramming_flow` | `filament_multitool_ramming_flow` | 10 | 0 | not used | multi-tool ramming: one extruder, not us… |
| `filament_multitool_ramming_volume` | `filament_multitool_ramming_volume` | 10 | 0 | not used | multi-tool ramming: one extruder, not us… |
| `filament_notes` | `filament_notes` | "" | "" | not used | text |
| `filament_purge_multiplier` | — | 100% |  | not used | one extruder |
| `filament_ramming_parameters` | `filament_ramming_parameters` | "120 100 6.6 6.8 7.2 7.6 7.9 8.2 8.7 9.4… | "120 100 6.6 6.8 7.2 7.6 7.9 8.2 8.7 9.4… | not used | one extruder |
| `filament_retract_before_travel` | — | nil |  | not used | per-filament overrides left at nil: the … |
| `filament_retract_before_wipe` | — | nil |  | not used | per-filament overrides left at nil: the … |
| `filament_retract_layer_change` | — | nil |  | not used | per-filament overrides left at nil: the … |
| `filament_retract_length` | — | nil |  | not used | per-filament overrides left at nil: the … |
| `filament_retract_length_toolchange` | — | nil |  | not used | per-filament overrides left at nil: the … |
| `filament_retract_lift` | — | nil |  | not used | per-filament overrides left at nil: the … |
| `filament_retract_lift_above` | — | nil |  | not used | per-filament overrides left at nil: the … |
| `filament_retract_lift_below` | — | nil |  | not used | per-filament overrides left at nil: the … |
| `filament_retract_restart_extra` | — | nil |  | not used | per-filament overrides left at nil: the … |
| `filament_retract_restart_extra_toolchange` | — | nil |  | not used | per-filament overrides left at nil: the … |
| `filament_retract_speed` | — | nil |  | not used | per-filament overrides left at nil: the … |
| `filament_seam_gap_distance` | — | 15% |  | no equivalent | per-filament seam gap; Prusa default |
| `filament_settings_id` | `filament_settings_id` | prusa-cfg.ini | "E RPETG Red - MMU - cht-mze + bimetal" | not used | profile name |
| `filament_shrinkage_compensation_xy` | — | 0% |  | not used | XY scale; 0 % in Prusa means none |
| `filament_shrinkage_compensation_z` | `filament_shrinkage_compensation_z` | 0% | 100% | not used | Z scale; 0 % in Prusa means none, 100 % … |
| `filament_soluble` | `filament_soluble` | 0 | 0 | not used | one material |
| `filament_spool_weight` | — | 0 |  | not used | weight estimate only |
| `filament_stamping_distance` | `filament_stamping_distance` | 0 | 0 | not used | MMU stamping: one extruder, not used |
| `filament_stamping_loading_speed` | `filament_stamping_loading_speed` | 20 | 0 | not used | MMU stamping: one extruder, not used |
| `filament_toolchange_delay` | `filament_toolchange_delay` | 0 | 0 | not used | one extruder |
| `filament_travel_lift_before_obstacle` | — | nil |  | not used | per-filament overrides left at nil: the … |
| `filament_travel_max_lift` | — | nil |  | not used | per-filament overrides left at nil: the … |
| `filament_travel_ramping_lift` | — | nil |  | not used | per-filament overrides left at nil: the … |
| `filament_travel_slope` | — | nil |  | not used | per-filament overrides left at nil: the … |
| `filament_type` | `filament_type` | PLA | PETG | not used | label only for this print (no per-type l… |
| `filament_unload_time` | — | 0 |  | not used | one extruder |
| `filament_unloading_speed` | `filament_unloading_speed` | 90 | 0 | not used | MMU unloading: one extruder, not used |
| `filament_unloading_speed_start` | `filament_unloading_speed_start` | 100 | 0 | not used | MMU unloading: one extruder, not used |
| `filament_vendor` | `filament_vendor` | (Unknown) | Elegoo | not used | text |
| `filament_wipe` | `filament_wipe` | nil | 0 | not used | per-filament override left at nil |
| `fill_angle` | `infill_direction` | 45 | 45 | match |  |
| `fill_density` | `sparse_infill_density` | 15% | 15% | match |  |
| `fill_pattern` | `sparse_infill_pattern` | gyroid | gyroid | match |  |
| `first_layer_acceleration` | `initial_layer_acceleration` | 15150 | 15150 | match |  |
| `first_layer_acceleration_over_raft` | — | 0 |  | not used | no raft |
| `first_layer_bed_temperature` | `hot_plate_temp_initial_layer` | 75 | 75 | match |  |
| `first_layer_extrusion_width` | `initial_layer_line_width` | 0.5 | 0.5 | match |  |
| `first_layer_height` | `initial_layer_print_height` | 0.2 | 0.2 | match |  |
| `first_layer_infill_speed` | `initial_layer_infill_speed` | 0 | 200 | no equivalent | Prusa 2.9 per-feature first-layer speed;… |
| `first_layer_speed` | `initial_layer_speed` | 150 | 150 | match |  |
| `first_layer_speed_over_raft` | — | 30 |  | not used | no raft |
| `first_layer_temperature` | `nozzle_temperature_initial_layer` | 255 | 255 | match |  |
| `full_fan_speed_layer` | `full_fan_speed_layer` | 0 | 0 | match |  |
| `fuzzy_skin` | `fuzzy_skin` | none | disabled_fuzzy | match |  |
| `fuzzy_skin_point_dist` | — | 0.8 |  | not used | fuzzy skin off in both |
| `fuzzy_skin_thickness` | `fuzzy_skin_thickness` | 0.3 | 0.2 | not used | fuzzy skin off in both |
| `gap_fill_enabled` | — | 1 |  | no equivalent | Prusa switch; Orca fills gaps by gap_fil… |
| `gap_fill_speed` | `gap_infill_speed` | 500 | 500 | match |  |
| `gcode_comments` | `gcode_comments` | 0 | 0 | not used | 0 in both |
| `gcode_flavor` | `gcode_flavor` | klipper | klipper | match |  |
| `gcode_label_objects` | `exclude_object` | firmware | 1 | match |  |
| `gcode_resolution` | `resolution` | 0.006 | 0.006 | match |  |
| `gcode_substitutions` | — |  |  | not used | none |
| `high_current_on_filament_swap` | `high_current_on_filament_swap` | 0 | 0 | not used | MMU |
| `host_type` | `host_type` | prusalink | elegoolink | not used | network upload settings |
| `idle_temperature` | `idle_temperature` | nil | 0 | not used | one extruder |
| `infill_acceleration` | `sparse_infill_acceleration` | 15150 | 100% | accepted | same value: Orca's 100 % is of default_a… |
| `infill_anchor` | `infill_anchor` | 400% | 400% | match |  |
| `infill_anchor_max` | `infill_anchor_max` | 40 | 40 | match |  |
| `infill_every_layers` | `infill_combination` | 1 | 0 | no equivalent | combine infill; 1 = off |
| `infill_extruder` | — | 1 |  | not used | one extruder |
| `infill_extrusion_width` | `sparse_infill_line_width` | 0.45 | 0.45 | match |  |
| `infill_first` | `is_infill_first` | 0 | 0 | match |  |
| `infill_overlap` | `infill_wall_overlap` | 15% | 15% | match |  |
| `infill_speed` | `sparse_infill_speed` | 700 | 700 | match |  |
| `interface_shells` | `interface_shells` | 0 | 0 | match |  |
| `interlocking_beam` | `interlocking_beam` | 0 | 0 | not used | multi-material interlocking: one materia… |
| `interlocking_beam_layer_count` | `interlocking_beam_layer_count` | 2 | 2 | not used | multi-material interlocking: one materia… |
| `interlocking_beam_width` | `interlocking_beam_width` | 0.8 | 0.8 | not used | multi-material interlocking: one materia… |
| `interlocking_boundary_avoidance` | `interlocking_boundary_avoidance` | 2 | 2 | not used | multi-material interlocking: one materia… |
| `interlocking_depth` | `interlocking_depth` | 2 | 2 | not used | multi-material interlocking: one materia… |
| `interlocking_orientation` | `interlocking_orientation` | 22.5 | 22.5 | not used | multi-material interlocking: one materia… |
| `ironing` | — | 0 |  | not used | ironing off in both (Prusa ironing = 0, … |
| `ironing_flowrate` | — | 15% |  | not used | ironing off in both (Prusa ironing = 0, … |
| `ironing_spacing` | `ironing_spacing` | 0.1 | 0.15 | not used | ironing off in both (Prusa ironing = 0, … |
| `ironing_speed` | `ironing_speed` | 15 | 30 | not used | ironing off in both (Prusa ironing = 0, … |
| `ironing_type` | `ironing_type` | top | no ironing | not used | ironing off in both (Prusa ironing = 0, … |
| `layer_gcode` | `layer_change_gcode` |  | ;LAYER:{layer_num+1}\n | accepted | custom G-code text: Orca's are the owner… |
| `layer_height` | `layer_height` | 0.2 | 0.2 | match |  |
| `machine_limits_usage` | `emit_machine_limits_to_gcode` | time_estimate_only | 1 | accepted | Orca writes its machine limits into the … |
| `machine_max_acceleration_e` | `machine_max_acceleration_e` | 10000,5000 | 600,5000 | not used | limits used for the time estimate only (… |
| `machine_max_acceleration_extruding` | `machine_max_acceleration_extruding` | 20000 | 20000,10000 | not used | limits used for the time estimate only (… |
| `machine_max_acceleration_retracting` | `machine_max_acceleration_retracting` | 1500,1250 | 20000,10000 | not used | limits used for the time estimate only (… |
| `machine_max_acceleration_travel` | `machine_max_acceleration_travel` | 20000 | 10000,10000 | not used | limits used for the time estimate only (… |
| `machine_max_acceleration_x` | `machine_max_acceleration_x` | 15150 | 15150,10000 | not used | limits used for the time estimate only (… |
| `machine_max_acceleration_y` | `machine_max_acceleration_y` | 15150 | 15150,10000 | not used | limits used for the time estimate only (… |
| `machine_max_acceleration_z` | `machine_max_acceleration_z` | 500,200 | 100,500 | not used | limits used for the time estimate only (… |
| `machine_max_feedrate_e` | — | 120,120 |  | not used | limits used for the time estimate only (… |
| `machine_max_feedrate_x` | — | 500,200 |  | not used | limits used for the time estimate only (… |
| `machine_max_feedrate_y` | — | 500,200 |  | not used | limits used for the time estimate only (… |
| `machine_max_feedrate_z` | — | 12,12 |  | not used | limits used for the time estimate only (… |
| `machine_max_jerk_e` | `machine_max_jerk_e` | 2.5,2.5 | 7.5,5 | not used | limits used for the time estimate only (… |
| `machine_max_jerk_x` | `machine_max_jerk_x` | 10,10 | 25,9 | not used | limits used for the time estimate only (… |
| `machine_max_jerk_y` | `machine_max_jerk_y` | 10,10 | 25,9 | not used | limits used for the time estimate only (… |
| `machine_max_jerk_z` | `machine_max_jerk_z` | 0.2,0.4 | 25,0.4 | not used | limits used for the time estimate only (… |
| `machine_max_junction_deviation` | `machine_max_junction_deviation` | 0,0 | 0.01,0.01 | not used | limits used for the time estimate only (… |
| `machine_min_extruding_rate` | `machine_min_extruding_rate` | 0,0 | 0,0 | not used | limits used for the time estimate only |
| `machine_min_travel_rate` | `machine_min_travel_rate` | 0,0 | 0,0 | not used | limits used for the time estimate only |
| `max_fan_speed` | `fan_max_speed` | 30 | 30 | match |  |
| `max_layer_height` | `max_layer_height` | 0 | 0.28 | not used | variable layer height only |
| `max_print_height` | — | 200 |  | not used | the model is far below it |
| `max_print_speed` | — | 80 |  | no equivalent | auto speed; explicit speeds apply |
| `max_volumetric_extrusion_rate_slope_negative` | — | 0 |  | no equivalent | pressure equalizer; 0 = off |
| `max_volumetric_extrusion_rate_slope_positive` | — | 0 |  | no equivalent | pressure equalizer; 0 = off |
| `max_volumetric_speed` | — | 0 |  | no equivalent | print-level cap; 0 = off (the filament c… |
| `min_bead_width` | `min_bead_width` | 85% | 85% | match |  |
| `min_fan_speed` | `fan_min_speed` | 0 | 0 | match |  |
| `min_feature_size` | `min_feature_size` | 25% | 25% | match |  |
| `min_layer_height` | `min_layer_height` | 0.07 | 0.08 | not used | variable layer height only |
| `min_print_speed` | `slow_down_min_speed` | 10 | 10 | match |  |
| `min_skirt_length` | `min_skirt_length` | 0 | 0 | not used | no skirt printed |
| `mmu_segmented_region_interlocking_depth` | `mmu_segmented_region_interlocking_depth` | 0 | 0 | not used | multi-material: one material, not used |
| `mmu_segmented_region_max_width` | `mmu_segmented_region_max_width` | 0 | 0 | not used | multi-material: one material, not used |
| `multimaterial_purging` | — | 140 |  | not used | one extruder |
| `notes` | `notes` |  |  | not used | text |
| `nozzle_diameter` | `nozzle_diameter` | 0.4 | 0.4 | match |  |
| `nozzle_high_flow` | — | 0 |  | not used | label only |
| `only_one_perimeter_first_layer` | `only_one_wall_first_layer` | 0 | 0 | match |  |
| `only_retract_when_crossing_perimeters` | `reduce_infill_retraction` | 1 | 1 | match |  |
| `ooze_prevention` | `ooze_prevention` | 0 | 0 | not used | one extruder |
| `output_filename_format` | — | [input_filename_base].gcode |  | not used | file name only |
| `over_bridge_speed` | — | 0 |  | no equivalent | Prusa 2.9; 0 = off |
| `overhang_fan_speed_0` | — | 0 |  | not used | dynamic fan speeds are off in Prusa (ena… |
| `overhang_fan_speed_1` | — | 0 |  | not used | dynamic fan speeds are off in Prusa (ena… |
| `overhang_fan_speed_2` | — | 0 |  | not used | dynamic fan speeds are off in Prusa (ena… |
| `overhang_fan_speed_3` | — | 0 |  | not used | dynamic fan speeds are off in Prusa (ena… |
| `overhang_speed_0` | `overhang_4_4_speed` | 10 | 10 | match |  |
| `overhang_speed_1` | `overhang_3_4_speed` | 30 | 30 | match |  |
| `overhang_speed_2` | `overhang_2_4_speed` | 50 | 50 | match |  |
| `overhang_speed_3` | `overhang_1_4_speed` | 100% | 0 | match |  |
| `overhangs` | `detect_overhang_wall` | 1 | 1 | match |  |
| `parking_pos_retraction` | `parking_pos_retraction` | 92 | 0 | not used | MMU |
| `pause_print_gcode` | `machine_pause_gcode` | M601 | M600 | not used | no pause in the print |
| `perimeter_acceleration` | `inner_wall_acceleration` | 15150 | 15150 | match |  |
| `perimeter_extruder` | — | 1 |  | not used | one extruder |
| `perimeter_extrusion_width` | `inner_wall_line_width` | 0.45 | 0.45 | match |  |
| `perimeter_generator` | `wall_generator` | classic | classic | match |  |
| `perimeter_speed` | `inner_wall_speed` | 500 | 500 | match |  |
| `perimeters` | `wall_loops` | 3 | 3 | match |  |
| `physical_printer_settings_id` | — |  |  | not used | profile name |
| `post_process` | `post_process` |  |  | not used | none in either |
| `prefer_clockwise_movements` | — | 0 |  | no equivalent | Prusa-only; off |
| `print_settings_id` | `print_settings_id` | prusa-cfg.ini | 0.20mm Standard @Elegoo Neptune4Pro (0.4… | not used | profile name |
| `printer_model` | `printer_model` |  | Elegoo Neptune 4 Pro | not used | profile name |
| `printer_notes` | `printer_notes` |  |  | not used | text |
| `printer_settings_id` | `printer_settings_id` | prusa-cfg.ini | Elegoo Neptune 4 Pro (0.4 nozzle) -  MMU | not used | profile name |
| `printer_technology` | `printer_technology` | FFF | FFF | not used | FFF in both |
| `printer_variant` | `printer_variant` |  | 0.4 | not used | profile name |
| `printer_vendor` | — |  |  | not used | profile name |
| `raft_contact_distance` | `raft_contact_distance` | 0.1 | 0.1 | not used | no raft in either (raft_layers = 0) |
| `raft_expansion` | `raft_expansion` | 1.5 | 1.5 | not used | no raft in either (raft_layers = 0) |
| `raft_first_layer_density` | `raft_first_layer_density` | 90% | 90% | not used | no raft in either (raft_layers = 0) |
| `raft_first_layer_expansion` | `raft_first_layer_expansion` | 3 | 2 | not used | no raft in either (raft_layers = 0) |
| `raft_layers` | `raft_layers` | 0 | 0 | not used | no raft in either (raft_layers = 0) |
| `remaining_times` | — | 0 |  | not used | M73 progress lines; Orca writes them too |
| `resolution` | `resolution` | 0 | 0.006 | no equivalent | Prusa's input-mesh simplification, 0 = o… |
| `retract_before_travel` | `retraction_minimum_travel` | 0.8 | 0.8 | match |  |
| `retract_before_wipe` | `retract_before_wipe` | 70% | 70% | match |  |
| `retract_layer_change` | `retract_when_changing_layer` | 0 | 0 | match |  |
| `retract_length` | `retraction_length` | 0.4 | 0.4 | match |  |
| `retract_length_toolchange` | `retract_length_toolchange` | 10 | 0 | not used | one extruder |
| `retract_lift` | `z_hop` | 0.05 | 0.05 | match |  |
| `retract_lift_above` | `retract_lift_above` | 0 | 0 | no equivalent | no lift in either |
| `retract_lift_below` | `retract_lift_below` | 0 | 264 | no equivalent | no lift in either |
| `retract_restart_extra` | `retract_restart_extra` | 0 | 0 | match |  |
| `retract_restart_extra_toolchange` | `retract_restart_extra_toolchange` | 0 | 0 | not used | one extruder |
| `retract_speed` | `retraction_speed` | 20 | 20 | match |  |
| `scarf_seam_entire_loop` | — | 0 |  | not used | scarf seams off in both (Prusa scarf_sea… |
| `scarf_seam_length` | — | 20 |  | not used | scarf seams off in both (Prusa scarf_sea… |
| `scarf_seam_max_segment_length` | — | 1 |  | not used | scarf seams off in both (Prusa scarf_sea… |
| `scarf_seam_on_inner_perimeters` | — | 0 |  | not used | scarf seams off in both (Prusa scarf_sea… |
| `scarf_seam_only_on_smooth` | — | 1 |  | not used | scarf seams off in both (Prusa scarf_sea… |
| `scarf_seam_placement` | — | nowhere |  | not used | scarf seams off in both (Prusa scarf_sea… |
| `scarf_seam_start_height` | — | 0% |  | not used | scarf seams off in both (Prusa scarf_sea… |
| `seam_gap_distance` | `seam_gap` | 10% | 10% | match |  |
| `seam_position` | `seam_position` | aligned | aligned | match |  |
| `silent_mode` | — | 1 |  | not used | time estimate only |
| `single_extruder_multi_material` | `single_extruder_multi_material` | 0 | 1 | not used | one extruder |
| `single_extruder_multi_material_priming` | `single_extruder_multi_material_priming` | 1 | 0 | not used | one extruder |
| `skirt_distance` | `skirt_distance` | 6 | 2 | not used | no skirt printed |
| `skirt_height` | `skirt_height` | 1 | 1 | not used | no skirt printed (skirts/skirt_loops dec… |
| `skirts` | `skirt_loops` | 0 | 0 | match |  |
| `slice_closing_radius` | `slice_closing_radius` | 0.049 | 0.01 | not used | decided in DECISIONS |
| `slicing_mode` | `slicing_mode` | regular | regular | not used | regular in both |
| `slowdown_below_layer_time` | `slow_down_layer_time` | 8 | 8 | match |  |
| `small_perimeter_speed` | `small_perimeter_speed` | 50% | 50% | match |  |
| `solid_infill_acceleration` | `internal_solid_infill_acceleration` | 15150 | 100% | accepted | same value: Orca's 100 % is of default_a… |
| `solid_infill_below_area` | `minimum_sparse_infill_area` | 15 | 15 | match |  |
| `solid_infill_every_layers` | — | 0 |  | no equivalent | 0 = off |
| `solid_infill_extruder` | — | 1 |  | not used | one extruder |
| `solid_infill_extrusion_width` | `internal_solid_infill_line_width` | 0.42 | 0.42 | match |  |
| `solid_infill_speed` | `internal_solid_infill_speed` | 500 | 500 | match |  |
| `spiral_vase` | `spiral_mode` | 0 | 0 | match |  |
| `staggered_inner_seams` | `staggered_inner_seams` | 0 | 0 | no equivalent | off in both |
| `standby_temperature_delta` | `standby_temperature_delta` | -5 | -5 | not used | one extruder |
| `start_filament_gcode` | `filament_start_gcode` | "; Filament gcode\n" | "; Filament gcode\nRESPOND PREFIX=orca M… | accepted | custom G-code text: Orca's are the owner… |
| `start_gcode` | `machine_start_gcode` | G28 ; home all axes\nG1 Z5 F5000 ; lift … | PARK_TOOLHEAD\n\nRESPOND PREFIX=orca MSG… | accepted | custom G-code text: Orca's are the owner… |
| `support_material` | — | 0 |  | not used | supports are off in both (support_materi… |
| `support_material_angle` | — | 0 |  | not used | supports are off in both (support_materi… |
| `support_material_auto` | — | 1 |  | not used | supports are off in both (support_materi… |
| `support_material_bottom_contact_distance` | — | 0 |  | not used | supports are off in both (support_materi… |
| `support_material_bottom_interface_layers` | — | -1 |  | not used | supports are off in both (support_materi… |
| `support_material_buildplate_only` | — | 0 |  | not used | supports are off in both (support_materi… |
| `support_material_closing_radius` | — | 2 |  | not used | supports are off in both (support_materi… |
| `support_material_contact_distance` | — | 0.2 |  | not used | supports are off in both (support_materi… |
| `support_material_enforce_layers` | — | 0 |  | not used | supports are off in both (support_materi… |
| `support_material_extruder` | — | 1 |  | not used | supports are off in both (support_materi… |
| `support_material_extrusion_width` | — | 0 |  | not used | supports are off in both (support_materi… |
| `support_material_interface_contact_loops` | — | 0 |  | not used | supports are off in both (support_materi… |
| `support_material_interface_extruder` | — | 1 |  | not used | supports are off in both (support_materi… |
| `support_material_interface_layers` | — | 3 |  | not used | supports are off in both (support_materi… |
| `support_material_interface_pattern` | — | rectilinear |  | not used | supports are off in both (support_materi… |
| `support_material_interface_spacing` | — | 0 |  | not used | supports are off in both (support_materi… |
| `support_material_interface_speed` | — | 100% |  | not used | supports are off in both (support_materi… |
| `support_material_pattern` | — | rectilinear |  | not used | supports are off in both (support_materi… |
| `support_material_spacing` | — | 2.5 |  | not used | supports are off in both (support_materi… |
| `support_material_speed` | — | 60 |  | not used | supports are off in both (support_materi… |
| `support_material_style` | — | grid |  | not used | supports are off in both (support_materi… |
| `support_material_synchronize_layers` | — | 0 |  | not used | supports are off in both (support_materi… |
| `support_material_threshold` | — | 0 |  | not used | supports are off in both (support_materi… |
| `support_material_with_sheath` | — | 1 |  | not used | supports are off in both (support_materi… |
| `support_material_xy_spacing` | — | 50% |  | not used | supports are off in both (support_materi… |
| `support_tree_angle` | — | 40 |  | not used | supports are off in both |
| `support_tree_angle_slow` | — | 25 |  | not used | supports are off in both |
| `support_tree_branch_diameter` | — | 2 |  | not used | supports are off in both |
| `support_tree_branch_diameter_angle` | — | 5 |  | not used | supports are off in both |
| `support_tree_branch_diameter_double_wall` | — | 3 |  | not used | supports are off in both |
| `support_tree_branch_distance` | — | 1 |  | not used | supports are off in both |
| `support_tree_tip_diameter` | — | 0.8 |  | not used | supports are off in both |
| `support_tree_top_rate` | — | 15% |  | not used | supports are off in both |
| `temperature` | `nozzle_temperature` | 255 | 255 | match |  |
| `template_custom_gcode` | `template_custom_gcode` |  |  | not used | text |
| `thick_bridges` | `thick_bridges` | 0 | 0 | match |  |
| `thin_walls` | `detect_thin_wall` | 0 | 0 | match |  |
| `thumbnails` | `thumbnails` |  | 320x320/PNG, 32x32/COLPIC, 160x160/COLPI… | not used | preview images in the file header; Orca'… |
| `thumbnails_format` | `thumbnails_format` | PNG | COLPIC | not used | preview images in the file header; Orca'… |
| `toolchange_gcode` | `change_filament_gcode` |  | _SP_SET_PURGE PURGE=[first_flush_volume]… | not used | one extruder: no tool change |
| `toolchange_ordering` | `toolchange_ordering` | optimized | default | not used | one extruder |
| `top_fill_pattern` | `top_surface_pattern` | monotoniclines | monotonicline | match |  |
| `top_infill_extrusion_width` | `top_surface_line_width` | 0.42 | 0.42 | match |  |
| `top_one_perimeter_type` | `only_one_wall_top` | top | 1 | match |  |
| `top_solid_infill_acceleration` | `top_surface_acceleration` | 15150 | 15150 | match |  |
| `top_solid_infill_speed` | `top_surface_speed` | 150 | 150 | match |  |
| `top_solid_layers` | `top_shell_layers` | 5 | 5 | match |  |
| `top_solid_min_thickness` | `top_shell_thickness` | 1 | 1 | match |  |
| `travel_acceleration` | `travel_acceleration` | 15150 | 15150 | match |  |
| `travel_lift_before_obstacle` | — | 0 |  | no equivalent | Prusa z-hop variant; no lift in either |
| `travel_max_lift` | — | 0 |  | no equivalent | Prusa z-hop ramp; no lift in either |
| `travel_ramping_lift` | — | 0 |  | no equivalent | off |
| `travel_short_distance_acceleration` | — | 0 |  | no equivalent | Prusa 3.0; 0 = off |
| `travel_slope` | `travel_slope` | 0 | 3 | no equivalent | no lift in either |
| `travel_speed` | `travel_speed` | 700 | 700 | match |  |
| `travel_speed_z` | `travel_speed_z` | 0 | 0 | not used | 0 in both |
| `use_firmware_retraction` | `use_firmware_retraction` | 0 | 0 | match |  |
| `use_relative_e_distances` | `use_relative_e_distances` | 1 | 1 | match |  |
| `use_volumetric_e` | — | 0 |  | not used | 0 |
| `used_filament_compensation` | — | 1 |  | not used | estimate only |
| `variable_layer_height` | — | 1 |  | not used | no variable layer height in either |
| `wall_distribution_count` | `wall_distribution_count` | 1 | 1 | match |  |
| `wall_transition_angle` | `wall_transition_angle` | 10 | 10 | match |  |
| `wall_transition_filter_deviation` | `wall_transition_filter_deviation` | 25% | 25% | match |  |
| `wall_transition_length` | `wall_transition_length` | 100% | 100% | match |  |
| `wipe` | `wipe` | 0 | 0 | match |  |
| `wipe_into_infill` | — | 0 |  | not used | one extruder |
| `wipe_into_objects` | — | 0 |  | not used | one extruder |
| `wipe_tower` | — | 0 |  | not used | one extruder: no wipe tower in either |
| `wipe_tower_acceleration` | — | 0 |  | not used | one extruder: no wipe tower in either |
| `wipe_tower_bridging` | `wipe_tower_bridging` | 10 | 10 | not used | one extruder: no wipe tower in either |
| `wipe_tower_brim_width` | — | 2 |  | not used | one extruder: no wipe tower in either |
| `wipe_tower_cone_angle` | `wipe_tower_cone_angle` | 0 | 30 | not used | one extruder: no wipe tower in either |
| `wipe_tower_extra_flow` | `wipe_tower_extra_flow` | 100% | 100% | not used | one extruder: no wipe tower in either |
| `wipe_tower_extra_spacing` | `wipe_tower_extra_spacing` | 100% | 100% | not used | one extruder: no wipe tower in either |
| `wipe_tower_extruder` | — | 0 |  | not used | one extruder: no wipe tower in either |
| `wipe_tower_no_sparse_layers` | `wipe_tower_no_sparse_layers` | 0 | 0 | not used | one extruder: no wipe tower in either |
| `wipe_tower_width` | — | 60 |  | not used | one extruder: no wipe tower in either |
| `wiping_volumes_matrix` | — | 0 |  | not used | one extruder: no wipe tower in either |
| `wiping_volumes_use_custom_matrix` | — | 0 |  | not used | one extruder: no wipe tower in either |
| `xy_size_compensation` | `xy_contour_compensation` | 0 | 0 | match |  |
| `z_offset` | `z_offset` | 0 | 0 | not used | 0 in both |
