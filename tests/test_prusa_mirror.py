"""Tests for tools/base-comparison-slice/mirror_audit.py: does prusa_args.txt really mirror the owner's
Orca preset (issue 81)? The unit tests use small configs. The last class runs the audit on the committed
effective configs (audit/slicing-speed/mirror/) with prusa_args.txt laid over Prusa's, so a change to
prusa_args.txt that breaks the mirror fails here."""

import importlib.util
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("mirror_audit", ROOT / "tools" / "base-comparison-slice" / "mirror_audit.py")
MA = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(MA)


class Args(unittest.TestCase):
    def test_options_flags_and_negations(self):
        text = "--perimeters 3\n--fill-density 15%\n--cooling\n--no-automatic-extrusion-widths\n--bed-shape 0,0 235,0\n"
        self.assertEqual(MA.args_config(text), {"perimeters": "3", "fill_density": "15%", "cooling": "1",
                                                "automatic_extrusion_widths": "0", "bed_shape": "0,0 235,0"})


class ArgsMisses(unittest.TestCase):
    def test_lists_options_the_slice_did_not_use(self):
        args = {"avoid_crossing_perimeters": "1", "perimeters": "3", "bed_shape": "0,0 235,0", "fill_density": "15%"}
        cfg = {"avoid_crossing_perimeters": "0", "perimeters": "3", "bed_shape": "0x0,235x0", "fill_density": "15%"}
        self.assertEqual(MA.args_misses(args, cfg), ["avoid_crossing_perimeters: 1 asked, 0 in the G-code"])

    def test_an_option_missing_from_the_config_is_a_miss(self):
        self.assertEqual(MA.args_misses({"wipe": "1"}, {}), ["wipe: 1 asked, None in the G-code"])


class Norm(unittest.TestCase):
    def test_same_value_in_both_spellings(self):
        for a, b in (("0.20", "0.2"), ("1", "1"), ('"gyroid"', "gyroid"), ("255,255", "255"), ("15%", "15%"),
                     ("15150", "15150.0"), ("0.9571", "0.957099")):  # 4 significant digits, as prusa_args writes them
            self.assertTrue(MA.same(a, b), (a, b))

    def test_different_values(self):
        for a, b in (("1", "0"), ("15%", "20%"), ("gyroid", "grid"), ("0.42", "0.45"), ("0.957", "0.9867"),
                     ("0.4", "0.41")):
            self.assertFalse(MA.same(a, b), (a, b))


class EffectiveOrca(unittest.TestCase):
    def test_filament_overrides_replace_the_printer_values_unless_nil(self):
        # Orca applies a filament's retraction overrides (m_filament_retract_keys) on top of the
        # printer's: the G-code retracted 0.4 mm at F1200 with the printer saying 0.8 at 40 mm/s.
        cfg = {"retraction_length": "0.8", "filament_retraction_length": "0.4", "retraction_speed": "40",
               "filament_retraction_speed": "20", "wipe": "1", "filament_wipe": "0", "z_hop": "0",
               "filament_z_hop": "nil", "print_flow_ratio": "0.97", "filament_flow_ratio": "0.9867"}
        eff = MA.effective_orca(cfg)
        self.assertEqual((eff["retraction_length"], eff["retraction_speed"], eff["wipe"], eff["z_hop"]),
                         ("0.4", "20", "0", "0"))
        # GCode.cpp: effective flow = geometric x print_flow_ratio x filament_flow_ratio
        self.assertAlmostEqual(float(eff["filament_flow_ratio"]), 0.97 * 0.9867, places=6)
        self.assertEqual(cfg["retraction_length"], "0.8")  # the input is not changed


class Audit(unittest.TestCase):
    def test_every_prusa_key_gets_a_status(self):
        orca = {"outer_wall_speed": "200", "reduce_crossing_wall": "1", "layer_height": "0.2", "fan_mover": "1"}
        prusa = {"external_perimeter_speed": "200", "avoid_crossing_perimeters": "0", "layer_height": "0.20",
                 "support_material_speed": "60", "extra_perimeters": "1", "mystery_option": "1"}
        rows = {r["prusa_key"]: r for r in MA.audit(orca, prusa)}
        self.assertEqual(rows["external_perimeter_speed"]["status"], "match")
        self.assertEqual(rows["external_perimeter_speed"]["orca_key"], "outer_wall_speed")
        self.assertEqual(rows["layer_height"]["status"], "match")
        self.assertEqual(rows["avoid_crossing_perimeters"]["status"], "mismatch")
        self.assertEqual(rows["support_material_speed"]["status"], "not used")
        self.assertEqual(rows["extra_perimeters"]["status"], "no equivalent")
        self.assertEqual(rows["mystery_option"]["status"], "unmapped")

    def test_gate_names_mismatches_without_a_decision_and_unmapped_keys(self):
        rows = [{"prusa_key": "a", "status": "mismatch"}, {"prusa_key": "b", "status": "match"},
                {"prusa_key": "c", "status": "unmapped"}, {"prusa_key": "d", "status": "accepted"}]
        self.assertEqual(MA.gate(rows), ["a: mismatch", "c: unmapped"])

    def test_a_decision_turns_a_mismatch_into_accepted(self):
        orca = {"resolution": "0.006"}
        prusa = {"gcode_resolution": "0.0125"}
        row = MA.audit(orca, prusa, decisions={"gcode_resolution": "reason"})[0]
        self.assertEqual((row["status"], row["decision"]), ("accepted", "reason"))


class CommittedMirror(unittest.TestCase):
    """The real check: the owner's effective Orca config against Prusa's, with prusa_args.txt on top."""

    def test_prusa_args_mirror_the_orca_preset(self):
        d = ROOT / "audit" / "slicing-speed" / "mirror"
        orca = json.loads((d / "orca-config.json").read_text())
        prusa = json.loads((d / "prusa-config.json").read_text())
        prusa.update(MA.args_config((ROOT / "tools" / "base-comparison-slice" / "prusa_args.txt").read_text()))
        self.assertEqual(MA.gate(MA.audit(MA.effective_orca(orca), prusa, decisions=MA.DECISIONS)), [])

    def test_avoid_crossing_walls_is_on_in_both(self):
        args = MA.args_config((ROOT / "tools" / "base-comparison-slice" / "prusa_args.txt").read_text())
        self.assertEqual(args.get("avoid_crossing_perimeters"), "1")


if __name__ == "__main__":
    unittest.main()
