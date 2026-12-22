"""Unit tests for the GUI reslice timing tools (tools/slice-timing/gui/).

run_gui.py drives real GUIs, so only its pure helpers are tested here: parsing the slicers' log
timestamps and step lines, the per-mode step check and reading the config block of a G-code file.
summarize_gui.py is tested on rows shaped like the ones run_gui.py writes.
"""

import datetime as dt
import importlib.util
import json
import tempfile
import time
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


class ConfigBlock(unittest.TestCase):
    """The whole effective config a slice used, for the Prusa mirror audit (issue 81)."""

    def test_orca_block(self):
        text = ("G1 X1\n; not = config\n; CONFIG_BLOCK_START\n; reduce_crossing_wall = 1\n"
                "; filament_settings_id = \"E RPETG\"\n; empty =\n; CONFIG_BLOCK_END\n; after = x\n")
        self.assertEqual(RUN.config_block(text),
                         {"reduce_crossing_wall": "1", "filament_settings_id": '"E RPETG"', "empty": ""})

    def test_prusa_block(self):
        text = "; prusaslicer_config = begin\n; avoid_crossing_perimeters = 0\n; perimeters = 3\n; prusaslicer_config = end\n"
        self.assertEqual(RUN.config_block(text), {"avoid_crossing_perimeters": "0", "perimeters": "3"})

    def test_no_block(self):
        self.assertEqual(RUN.config_block("G1 X1\n; a = 1\n"), {})

    def test_prusa_rows_check_the_mirror(self):
        # rc 5 when Prusa's G-code shows a prusa_args.txt option that did not take effect
        cfg = dict(RUN.mirror_args(), avoid_crossing_perimeters="0")
        self.assertIn("avoid_crossing_perimeters: 1 asked, 0 in the G-code", RUN.mirror_misses("prusa", cfg))
        self.assertEqual(RUN.mirror_misses("prusa", RUN.mirror_args()), [])
        self.assertEqual(RUN.mirror_misses("orca", {}), [])
        # the options a mode changes on purpose (KEYS: wall speed 200 -> 150, perimeters 3 -> 4) are not misses
        self.assertEqual(RUN.mirror_misses("prusa", dict(RUN.mirror_args(), external_perimeter_speed="150",
                                                         perimeters="4")), [])

    def test_save_gcode_flag(self):
        self.assertTrue(RUN.parser().parse_args(["w", "--save-gcode"]).save_gcode)
        self.assertFalse(RUN.parser().parse_args(["w"]).save_gcode)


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


def olog(t, msg):
    """An Orca GUI log line at 2026-12-20 14:00:t."""
    return f"[debug]\t2026-12-20 14:00:{t:09.6f}[Thread 0x1]:{msg} Resident memory: 1MB"


def plog(t, msg):
    """A PrusaSlicer --loglevel log line at 2026-12-20 14:00:t."""
    return f"[2026-12-20 14:00:{t:09.6f}] [0x1] [debug]   {msg} Resident memory: 1MB"


class ExportPhases(unittest.TestCase):
    """The "Exporting G-code" step split by the log lines both slicers write inside it."""

    TRACE = [olog(1.0, "Exporting G-code..."), olog(1.25, "Exported layer 0 print_z 0.2"),
             olog(1.5, "Exported layer 1 print_z 0.4"), olog(2.0, "Exported layer 2 print_z 0.6"),
             olog(2.1, "Start processing gcode,"), olog(2.4, "Finished processing gcode to /tmp/x.gcode "),
             olog(2.45, "Exporting G-code finished")]

    def test_trace_log_gives_all_five_phases(self):
        self.assertEqual(RUN.export_phases(self.TRACE), {
            "export_ms": 1450, "setup_ms": 250, "layers_ms": 750, "tail_ms": 100,
            "generate_ms": 1100, "finalize_ms": 300, "write_ms": 50, "layers": 3})

    def test_debug_log_has_no_layer_lines(self):
        lines = [l for l in self.TRACE if "Exported layer" not in l]
        self.assertEqual(RUN.export_phases(lines), {
            "export_ms": 1450, "setup_ms": None, "layers_ms": None, "tail_ms": None,
            "generate_ms": 1100, "finalize_ms": 300, "write_ms": 50, "layers": 0})

    def test_prusa_lines_parse_the_same(self):
        lines = [plog(5.0, "Exporting G-code..."), plog(5.5, "Exported layer 0 print_z 0.2"),
                 plog(6.0, "Start processing gcode,"), plog(6.2, "Finished processing gcode,"),
                 plog(6.3, "Exporting G-code finished")]
        self.assertEqual(RUN.export_phases(lines), {
            "export_ms": 1300, "setup_ms": 500, "layers_ms": 0, "tail_ms": 500,
            "generate_ms": 1000, "finalize_ms": 200, "write_ms": 100, "layers": 1})

    def test_only_the_last_export_counts(self):
        # a log read across two slices: the phases belong to the second export
        early = [olog(0.1, "Exporting G-code..."), olog(0.2, "Exported layer 0 print_z 0.2"),
                 olog(0.3, "Start processing gcode,"), olog(0.4, "Finished processing gcode to a "),
                 olog(0.5, "Exporting G-code finished")]
        self.assertEqual(RUN.export_phases(early + self.TRACE)["export_ms"], 1450)
        self.assertEqual(RUN.export_phases(early + self.TRACE)["layers"], 3)

    def test_no_export_gives_none(self):
        self.assertIsNone(RUN.export_phases([olog(1.0, "Generating walls...")]))

    def test_unfinished_export_has_no_end_phases(self):
        p = RUN.export_phases(self.TRACE[:4])
        self.assertEqual((p["export_ms"], p["generate_ms"], p["finalize_ms"], p["layers"]), (None, None, None, 3))


class OrcaSet(unittest.TestCase):
    def test_parses_kind_key_value(self):
        self.assertEqual(RUN.parse_set("process:reduce_crossing_wall=0"), ("process", "reduce_crossing_wall", "0"))
        self.assertEqual(RUN.parse_set("machine:thumbnails="), ("machine", "thumbnails", ""))
        self.assertEqual(RUN.parse_set('filament:enable_pressure_advance=["0"]'),
                         ("filament", "enable_pressure_advance", ["0"]))

    def test_rejects_unknown_kind_and_missing_equals(self):
        for bad in ("printer:x=1", "process:x", "x=1"):
            with self.assertRaises(ValueError):
                RUN.parse_set(bad)

    def test_seed_applies_overrides_to_the_fixture_copy_only(self):
        with tempfile.TemporaryDirectory() as d:
            fx = Path(d) / "fx"
            for kind, body in (("machine", {"thumbnails": "32x32/PNG", "name": "m"}),
                               ("process", {"reduce_crossing_wall": "1"}), ("filament", {"x": ["1"]})):
                (fx / kind).mkdir(parents=True)
                (fx / kind / f"{kind}.json").write_text(json.dumps(body))
            seed = RUN.orca_seed(Path(d) / "w", fx, [("machine", "thumbnails", ""), ("process", "reduce_crossing_wall", "0")])
            m = json.loads((seed / "user/default/machine/machine.json").read_text())
            p = json.loads((seed / "user/default/process/process.json").read_text())
            self.assertEqual((m["thumbnails"], m["name"], p["reduce_crossing_wall"]), ("", "m", "0"))
            self.assertEqual(json.loads((fx / "machine/machine.json").read_text())["thumbnails"], "32x32/PNG")

    def test_seed_log_level(self):
        with tempfile.TemporaryDirectory() as d:
            fx = Path(d) / "fx"
            for kind in ("machine", "process", "filament"):
                (fx / kind).mkdir(parents=True)
            seed = RUN.orca_seed(Path(d) / "w", fx, [], log_level="trace")
            conf = json.loads((seed / "OrcaSlicer.conf").read_text())
            self.assertEqual(conf["app"]["log_severity_level"], "trace")


class PhaseSummary(unittest.TestCase):
    def prow(self, variant="base", rep=1, rc=0, gen=1000, fin=200, slicer="orca"):
        r = row(slicer=slicer, mode="gcode", rep=rep, rc=rc)
        r.update(variant=variant, phases={"export_ms": gen + fin + 10, "setup_ms": None, "layers_ms": None,
                                          "tail_ms": None, "generate_ms": gen, "finalize_ms": fin,
                                          "write_ms": 10, "layers": 0})
        return r

    def test_medians_per_variant_and_failed_left_out(self):
        rows = [self.prow(rep=1, gen=1000), self.prow(rep=2, gen=1400), self.prow(rep=3, gen=1200),
                self.prow(rep=4, rc=3, gen=9), self.prow(variant="no-thumbs", gen=700), row(mode="gcode")]
        p = SUM.phases(rows)
        self.assertEqual(p[("small", "orca", "base", "gcode")]["generate_ms"], 1200)
        self.assertEqual(p[("small", "orca", "base", "gcode")]["n"], 3)
        self.assertEqual(p[("small", "orca", "no-thumbs", "gcode")]["generate_ms"], 700)
        self.assertIsNone(p[("small", "orca", "base", "gcode")]["setup_ms"])
        self.assertEqual(len(p), 2)  # the row without phases is not a group

    def test_row_without_variant_is_base(self):
        r = self.prow()
        del r["variant"]
        self.assertIn(("small", "orca", "base", "gcode"), SUM.phases([r]))

    def test_cli_main_table_uses_base_rows_and_lists_every_variant_phase(self):
        rows = [self.prow(gen=1000), self.prow(variant="no-thumbs", gen=500)]
        rows[1]["wall_ms"] = 1
        with tempfile.TemporaryDirectory() as d:
            src = Path(d) / "runs.jsonl"
            src.write_text("\n".join(json.dumps(r) for r in rows) + "\n")
            out = Path(d) / "s.json"
            self.assertEqual(SUM.main([str(src), "--json", str(out)]), 0)
            data = json.loads(out.read_text())
            self.assertEqual([g["wall_ms"]["median"] for g in data["groups"]], [1000])
            self.assertEqual(sorted(p["variant"] for p in data["export_phases"]), ["base", "no-thumbs"])


if __name__ == "__main__":
    unittest.main()


class PerfRecord(unittest.TestCase):
    """--perf: perf record attached to the slicer's own process around one Ctrl+R. The recorder is
    tested with a stub perf (a shell script), so no real profiler runs."""

    def test_app_pid_is_the_slicer_binary_not_bwrap_or_webkit(self):
        procs = [("10", "/usr/bin/bwrap"), ("12", "/usr/libexec/webkitgtk-6.0/WebKitWebProcess"),
                 ("11", "/app/bin/orca-slicer")]
        self.assertEqual(RUN.app_pid("orca", procs), "11")
        self.assertEqual(RUN.app_pid("prusa", [("20", "/app/bin/prusa-slicer")]), "20")
        self.assertIsNone(RUN.app_pid("orca", [("10", "/usr/bin/bwrap")]))

    def test_app_pid_takes_the_lowest_of_several(self):
        self.assertEqual(RUN.app_pid("orca", [("300", "/app/bin/orca-slicer"), ("29", "/app/bin/orca-slicer")]), "29")

    def test_record_command(self):
        self.assertEqual(RUN.perf_cmd("11", Path("o/x.data")),
                         ["perf", "record", "-F", "999", "--call-graph", "dwarf,16384", "-k", "CLOCK_MONOTONIC",
                          "-p", "11", "-o", "o/x.data"])
        self.assertEqual(RUN.perf_cmd("11", Path("x.data"), perf="/p/perf", freq=499)[:4], ["/p/perf", "record", "-F", "499"])

    def test_recorder_stops_on_sigint_and_keeps_the_data(self):
        with tempfile.TemporaryDirectory() as d:
            stub = Path(d) / "perf"
            # creates its -o file at start and fills it when interrupted, as perf record does
            stub.write_text('#!/bin/bash\nout=${@: -1}\ntrap \'echo data > "$out"; exit 0\' INT\n'
                            ': > "$out"\nwhile :; do sleep 0.05; done\n')
            stub.chmod(0o755)
            out = Path(d) / "x.data"
            rec = RUN.PerfRecorder("1", out, perf=str(stub))
            self.assertTrue(rec.wait_started(timeout=5))
            self.assertEqual(rec.stop(), 0)
            self.assertEqual(out.read_text(), "data\n")
            # realtime - monotonic, so perf's sample times convert to the log's wall clock
            self.assertAlmostEqual(rec.clock_offset, time.time() - time.monotonic(), places=1)
            self.assertTrue(out.with_suffix(".log").is_file())

    def test_recorder_start_fails_when_perf_exits(self):
        with tempfile.TemporaryDirectory() as d:
            stub = Path(d) / "perf"
            stub.write_text("#!/bin/bash\necho 'perf_event_paranoid setting is 4' >&2\nexit 255\n")
            stub.chmod(0o755)
            rec = RUN.PerfRecorder("1", Path(d) / "x.data", perf=str(stub))
            self.assertFalse(rec.wait_started(timeout=5))
            self.assertEqual(rec.stop(), 255)
            self.assertIn("paranoid", (Path(d) / "x.log").read_text())

    def test_perf_modes_must_be_slice_modes(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(SystemExit) as e:
                RUN.main([d, "--modes", "first,gcode", "--perf", "perimeters"])
            self.assertIn("--perf", str(e.exception))
