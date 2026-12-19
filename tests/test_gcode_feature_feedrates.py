"""Unit tests for tools/gcode-feature-feedrates.py.

The fixtures are tiny hand-written G-code files in the two dialects the tool
reads: OrcaSlicer (";TYPE:Outer wall") and PrusaSlicer (";TYPE:External perimeter").
"""

import importlib.util
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "tools" / "gcode-feature-feedrates.py"
SPEC = importlib.util.spec_from_file_location("gcode_feature_feedrates", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(MODULE)

ORCA = """\
; HEADER_BLOCK_START
; estimated printing time (normal mode) = 1m 2s
M83
G1 X0 Y0 F12000
;LAYER_CHANGE
;Z:0.2
G1 Z0.2 F600
;TYPE:Inner wall
G1 X10 Y0 E0.5 F6000
;TYPE:Outer wall
G1 F12000
G1 X10 Y10 E0.5
G1 X0 Y10 E0.5 F6000
G1 X0 Y0 F18000
;LAYER_CHANGE
;Z:0.4
G1 Z0.4
;TYPE:Outer wall
G1 X10 Y0 E0.5 F3000
G1 X10 Y10 E-0.8
G1 X0 Y10 F3000
"""

PRUSA = """\
M82
G92 E0
;LAYER_CHANGE
;Z:0.2
;TYPE:External perimeter
G1 X20 Y0 E1.0 F9000
G1 X20 Y20 E2.0
G1 X0 Y20 E2.0
G92 E0
G1 X0 Y0 E0.5
; estimated printing time (normal mode) = 3m 4s
"""

ARC = """\
M83
;LAYER_CHANGE
;Z:0.2
G1 X10 Y0 F600
;TYPE:Outer wall
G3 X-10 Y0 I-10 J0 E1 F6000
"""


def run(text, feature):
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "x.gcode"
        path.write_text(text)
        return MODULE.analyse(path, [feature])


class FeedrateTests(unittest.TestCase):
    def test_orca_per_layer_outer_wall_feed_rates(self):
        result = run(ORCA, "Outer wall")
        layers = result["layers"]
        self.assertEqual([layer["z"] for layer in layers], [0.2, 0.4])
        first = layers[0]
        # 10 mm at F12000 (200 mm/s, modal F set on its own line) + 10 mm at F6000 (100 mm/s)
        self.assertEqual(first["moves"], 2)
        self.assertAlmostEqual(first["length_mm"], 20.0)
        self.assertAlmostEqual(first["min_mm_s"], 100.0)
        self.assertAlmostEqual(first["max_mm_s"], 200.0)
        # length-weighted mean of 200 and 100 over equal lengths
        self.assertAlmostEqual(first["mean_mm_s"], 150.0)

    def test_retraction_and_travel_are_not_extrusion(self):
        second = run(ORCA, "Outer wall")["layers"][1]
        # only the first move extrudes; E-0.8 is a retraction, the last move has no E
        self.assertEqual(second["moves"], 1)
        self.assertAlmostEqual(second["max_mm_s"], 50.0)

    def test_other_feature_is_ignored(self):
        layers = run(ORCA, "Inner wall")["layers"]
        self.assertEqual(layers[0]["moves"], 1)
        self.assertAlmostEqual(layers[0]["mean_mm_s"], 100.0)
        self.assertEqual(layers[1]["moves"], 0)
        self.assertIsNone(layers[1]["mean_mm_s"])

    def test_layer_time_sums_every_move_at_its_feed(self):
        first = run(ORCA, "Outer wall")["layers"][0]
        # Z 0.2 mm @10 mm/s + 10 mm @100 + 10 mm @200 + 10 mm @100 + travel 10 mm @300
        expected = 0.2 / 10 + 10 / 100 + 10 / 200 + 10 / 100 + 10 / 300
        self.assertAlmostEqual(first["naive_time_s"], expected, places=6)

    def test_prusa_absolute_e_with_g92_reset(self):
        result = run(PRUSA, "External perimeter")
        layer = result["layers"][0]
        # E 1.0 -> 2.0 -> 2.0 (no extrusion on the third move) -> G92 -> 0.5
        self.assertEqual(layer["moves"], 3)
        self.assertAlmostEqual(layer["length_mm"], 60.0)
        self.assertAlmostEqual(layer["mean_mm_s"], 150.0)
        self.assertEqual(result["estimated_time_lines"], ["; estimated printing time (normal mode) = 3m 4s"])

    def test_arc_length_from_center_offset(self):
        layer = run(ARC, "Outer wall")["layers"][0]
        # half circle of radius 10, counter-clockwise from (10,0) to (-10,0)
        self.assertAlmostEqual(layer["length_mm"], 3.141592653589793 * 10, places=6)

    def test_parse_duration(self):
        self.assertEqual(MODULE.parse_duration("1h 2m 3s"), 3723)
        self.assertEqual(MODULE.parse_duration("1d 0h 0m 1s"), 86401)
        self.assertEqual(MODULE.parse_duration("45s"), 45)


if __name__ == "__main__":
    unittest.main()
