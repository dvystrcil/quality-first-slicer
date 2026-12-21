"""Unit tests for the GUI reslice timing tools (tools/slice-timing/gui/).

run_gui.py drives real GUIs, so only its pure helpers are tested here: parsing the slicers' log
timestamps and step lines, the per-mode step check and reading the config block of a G-code file.
summarize_gui.py is tested on rows shaped like the ones run_gui.py writes.
"""

import datetime as dt
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

GUI = Path(__file__).resolve().parents[1] / "tools" / "slice-timing" / "gui"


def load(name, file):
    spec = importlib.util.spec_from_file_location(name, GUI / file)
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(mod)
    return mod


RUN = load("slice_timing_run_gui", "run_gui.py")
SUM = load("slice_timing_summarize_gui", "summarize_gui.py")

ORCA_LINE = "[info]\t2026-12-20 14:47:24.026552[Thread 0x00007f8317fff6c0]:Starting the slicing process. Resident memory: 1MB"
PRUSA_LINE = "[2026-12-20 14:49:29.465304] [0x00007532bbdfe6c0] [info]    Starting the slicing process. Resident memory: 592MB"


class LogTime(unittest.TestCase):
    def test_orca_and_prusa_stamps_parse_to_local_epoch(self):
        want = dt.datetime(2026, 12, 20, 14, 47, 24, 26552).timestamp()
        self.assertAlmostEqual(RUN.log_time(ORCA_LINE), want, places=6)
        want = dt.datetime(2026, 12, 20, 14, 49, 29, 465304).timestamp()
        self.assertAlmostEqual(RUN.log_time(PRUSA_LINE), want, places=6)

    def test_line_without_stamp(self):
        self.assertIsNone(RUN.log_time("Gtk-Message: 14:47:47.294: Failed to load module"))


class Steps(unittest.TestCase):
    def test_step_names_from_both_slicers(self):
        lines = [
            "[2026-12-20 14:50:11.266517] [0x1] [info]    Generating perimeters... Resident memory: 668MB",
            "[info]\t2026-12-20 14:45:53.1[Thread 0x1]:Generating walls... Resident memory: 1MB",
            "[info]\t2026-12-20 14:45:53.1[Thread 0x1]:Exporting G-code... Resident memory: 1MB",
            "[2026-12-20 14:52:17.360131] [0x1] [info]    Exporting G-code finished Resident memory: 335MB",
        ]
        self.assertEqual(RUN.steps_of(lines), ["Generating perimeters", "Generating walls", "Exporting G-code"])

    def test_gcode_mode_must_not_redo_perimeters(self):
        self.assertTrue(RUN.check("gcode", ["Exporting G-code"]))
        self.assertFalse(RUN.check("gcode", ["Generating walls", "Exporting G-code"]))
        self.assertFalse(RUN.check("gcode", []))

    def test_perimeters_mode_must_not_reslice_the_mesh(self):
        self.assertTrue(RUN.check("perimeters", ["Generating perimeters", "Exporting G-code"]))
        self.assertFalse(RUN.check("perimeters", ["Slicing volumes", "Generating perimeters", "Exporting G-code"]))

    def test_first_slice_computes_everything(self):
        self.assertTrue(RUN.check("first", ["Slicing volumes", "Generating walls", "Exporting G-code"]))
        self.assertFalse(RUN.check("first", ["Exporting G-code"]))


class GcodeConfig(unittest.TestCase):
    def test_reads_options_from_the_config_block(self):
        text = "G1 X1\n; CONFIG_BLOCK_START\n; outer_wall_speed = 150\n; wall_loops = 4\n"
        self.assertEqual(RUN.gcode_config(text, ("outer_wall_speed", "wall_loops")),
                         {"outer_wall_speed": "150", "wall_loops": "4"})

    def test_missing_option_is_none_and_prefix_does_not_match(self):
        text = "; perimeters_speed = 9\n; external_perimeter_speed = 200\n"
        self.assertEqual(RUN.gcode_config(text, ("external_perimeter_speed", "perimeters")),
                         {"external_perimeter_speed": "200", "perimeters": None})


def row(model="small", slicer="orca", mode="first", rep=1, rc=0, wall=1000, engine=900, preview=None, sha="a"):
    return {"model": model, "slicer": slicer, "mode": mode, "rep": rep, "rc": rc, "wall_ms": wall,
            "engine_ms": engine, "preview_ms": preview, "gcode_sha": sha}


class FlatpakInfo(unittest.TestCase):
    TEXT = """
OrcaSlicer - Get even more perfect prints!

          ID: com.orcaslicer.OrcaSlicer
         Ref: app/com.orcaslicer.OrcaSlicer/x86_64/stable
     Version: 2.5.4
      Commit: 0123abcd
     Runtime: org.gnome.Platform/x86_64/48
"""

    def test_reads_version_and_commit(self):
        self.assertEqual(RUN.flatpak_info(self.TEXT), {"version": "2.5.4", "commit": "0123abcd"})

    def test_missing_fields_are_question_marks(self):
        self.assertEqual(RUN.flatpak_info("[Application]\nname=x\n"), {"version": "?", "commit": "?"})


class Summary(unittest.TestCase):
    def test_medians_per_metric_and_failed_left_out(self):
        rows = [row(rep=1, wall=300, engine=200, preview=320), row(rep=2, wall=100, engine=90, preview=150),
                row(rep=3, wall=200, engine=150, preview=None), row(rep=4, rc=3, wall=5, engine=5)]
        g = SUM.summarize(rows)[("small", "orca", "first")]
        self.assertEqual((g["n"], g["failed"]), (4, 1))
        self.assertEqual(g["wall_ms"], {"median": 200, "min": 100, "max": 300})
        self.assertEqual(g["engine_ms"]["median"], 150)
        self.assertEqual(g["preview_ms"], {"median": 235.0, "min": 150, "max": 320})

    def test_metric_with_no_values_is_none(self):
        g = SUM.summarize([row(slicer="prusa", preview=None)])[("small", "prusa", "first")]
        self.assertIsNone(g["preview_ms"])

    def test_distinct_gcode_counts_successful_rows(self):
        rows = [row(rep=1, sha="a"), row(rep=2, sha="b"), row(rep=3, sha="a"), row(rep=4, rc=1, sha="c")]
        self.assertEqual(SUM.summarize(rows)[("small", "orca", "first")]["distinct_gcode"], 2)

    def test_reslice_share_of_first_slice(self):
        rows = [row(mode="first", wall=2000), row(mode="gcode", wall=500), row(mode="perimeters", wall=1500)]
        self.assertEqual(SUM.reslice_share(SUM.summarize(rows)), {("small", "orca"): {"gcode": 0.25, "perimeters": 0.75}})

    def test_orca_over_prusa_per_mode(self):
        rows = [row(slicer="orca", mode="gcode", wall=600), row(slicer="prusa", mode="gcode", wall=300)]
        self.assertEqual(SUM.orca_over_prusa(SUM.summarize(rows)), {("small", "gcode"): 2.0})

    def test_cli_writes_json_and_marker(self):
        with tempfile.TemporaryDirectory() as d:
            src = Path(d) / "gui-runs.jsonl"
            src.write_text("\n".join(json.dumps(r) for r in [row(), row(slicer="prusa", wall=800)]) + "\n")
            out = Path(d) / "gui-summary.json"
            self.assertEqual(SUM.main([str(src), "--json", str(out)]), 0)
            data = json.loads(out.read_text())
            self.assertEqual([g["slicer"] for g in data["groups"]], ["orca", "prusa"])
            self.assertEqual(data["orca_over_prusa"], [{"model": "small", "mode": "first", "ratio": 1.25}])


if __name__ == "__main__":
    unittest.main()
