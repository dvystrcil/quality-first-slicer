"""Unit tests for tools/slice-timing/gui/export_log_phases.py: every export in a saved GUI log,
split into run_gui.py's phases plus the seam placer's share of the setup phase."""

import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

GUI = Path(__file__).resolve().parents[1] / "tools" / "slice-timing" / "gui"
SPEC = importlib.util.spec_from_file_location("slice_timing_export_log", GUI / "export_log_phases.py")
MOD = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(MOD)


def olog(t, msg):
    return f"[debug]\t2026-12-20 14:00:{t:09.6f}[Thread 0x1]:{msg}"


def plog(t, msg):
    return f"[2026-12-20 14:00:{t:09.6f}] [0x1] [debug]   {msg}"


def export(t, log=olog, seam=True):
    """One export starting at t: seam placer 0.1-0.6 s in (raycast 0.2-0.5), layers, post-pass."""
    ls = [log(t, "Exporting G-code...")]
    if seam:
        ls += [log(t + 0.1, "SeamPlacer: gather occlusion meshes: start"),
               log(t + 0.2, "SeamPlacer: raycast visibility of 30000 samples over 15978 triangles: end"),
               log(t + 0.5, "SeamPlacer: raycast visibility of 30000 samples over 15978 triangles: end"),
               log(t + 0.6, "SeamPlacer: align_seam_points : end")]
    ls += [log(t + 0.7, "Exported layer 0 print_z 0.2"), log(t + 1.0, "Exported layer 1 print_z 0.4"),
           log(t + 1.1, "Start processing gcode,"), log(t + 1.3, "Finished processing gcode,"),
           log(t + 1.3, "Exporting G-code finished")]
    return ls


class Exports(unittest.TestCase):
    def test_splits_a_log_into_its_exports(self):
        lines = ["noise"] + export(1.0) + [olog(5.0, "Generating walls...")] + export(10.0)
        segs = MOD.exports(lines)
        self.assertEqual(len(segs), 2)
        self.assertIn("Exporting G-code...", segs[1][0])
        self.assertIn("Exporting G-code finished", segs[1][-1])

    def test_unfinished_export_is_dropped(self):
        self.assertEqual(len(MOD.exports(export(1.0) + export(10.0)[:3])), 1)


class SeamSplit(unittest.TestCase):
    def test_orca_seam_and_raycast_ms(self):
        p = MOD.phases_with_seams(export(1.0))
        self.assertEqual((p["seam_ms"], p["raycast_ms"], p["setup_ms"], p["export_ms"]), (500, 300, 700, 1300))

    def test_prusa_lines_parse_the_same(self):
        p = MOD.phases_with_seams(export(2.0, plog))
        self.assertEqual((p["seam_ms"], p["raycast_ms"], p["layers_ms"]), (500, 300, 300))

    def test_no_seam_lines(self):
        p = MOD.phases_with_seams(export(1.0, seam=False))
        self.assertEqual((p["seam_ms"], p["raycast_ms"]), (None, None))


class Cli(unittest.TestCase):
    def test_rows_per_export_and_mode_names(self):
        with tempfile.TemporaryDirectory() as d:
            logs = Path(d) / "base" / "logs"
            logs.mkdir(parents=True)
            (logs / "medium-orca-1-orca.log").write_text("\n".join(export(1.0) + export(10.0)) + "\n")
            (logs / "medium-orca-1.log").write_text("gtk noise\n")  # Orca's stdout: no exports
            (logs / "large-prusa-2.log").write_text("\n".join(export(3.0, plog)) + "\n")
            out = Path(d) / "phases.jsonl"
            self.assertEqual(MOD.main([d, "--out", str(out)]), 0)
            rows = [json.loads(l) for l in out.read_text().splitlines()]
            got = sorted((r["variant"], r["model"], r["slicer"], r["rep"], r["mode"]) for r in rows)
            self.assertEqual(got, [("base", "large", "prusa", 2, "first"),
                                   ("base", "medium", "orca", 1, "first"), ("base", "medium", "orca", 1, "gcode")])
            self.assertTrue(all(r["seam_ms"] == 500 for r in rows))


if __name__ == "__main__":
    unittest.main()
