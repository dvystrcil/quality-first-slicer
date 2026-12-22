"""Unit tests for tools/slice-timing/gui/perf_report.py: cutting a perf record of one GUI reslice
into the export phases the slicer's log names, and reading perf report's flat output. perf itself is
a stub here (PERF=<shell script>), so the tests run without a profiler or a slicer."""

import datetime as dt
import importlib.util
import json
import os
import tempfile
import unittest
from pathlib import Path

GUI = Path(__file__).resolve().parents[1] / "tools" / "slice-timing" / "gui"
spec = importlib.util.spec_from_file_location("slice_timing_perf_report", GUI / "perf_report.py")
REP = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(REP)


def line(sec, text):
    t = dt.datetime(2026, 12, 21, 19, 0, 0) + dt.timedelta(seconds=sec)
    return f"[info]\t{t:%Y-%m-%d %H:%M:%S.%f}[Thread 0x1]:{text}"


SEG = [line(0.0, "Exporting G-code..."), line(0.05, "SeamPlacer: gather_seam_candidates: start"),
       line(0.10, "SeamPlacer: raycast visibility of 5 triangles: start"),
       line(0.30, "SeamPlacer: raycast visibility of 5 triangles: end"),
       line(0.45, "SeamPlacer: calculate_candidates_visibility : end"),
       line(0.50, "Exported layer 1 print_z 0.2"), line(1.00, "Exported layer 2 print_z 0.4"),
       line(1.02, "Start processing gcode"), line(1.05, "Finished processing gcode"),
       line(1.06, "Exporting G-code finished")]
T0 = dt.datetime(2026, 12, 21, 19, 0, 0).timestamp()

FLAT = """# Samples: 4K of event 'cpu/cycles/P'
#
# Overhead  Symbol
# ........  ......
#
    46.88%  [.] bool Slic3r::AABBTreeIndirect::detail::intersect_ray_recursive_first_hit<A, B>(C const&)
     3.50%  [.] Slic3r::inner_offset(std::vector<Slic3r::ExPolygon> const&, double)
     0.90%  [k] 0xffffffffb1a0f3c2
"""
CHILDREN = """# Overhead  Self  Symbol
    65.72%     0.00%  [.] tbb::detail::r1::rml::private_worker::run()
     8.63%     0.03%  [.] Slic3r::AvoidCrossingPerimeters::travel_to(Slic3r::GCode const&, Slic3r::Point const&, bool*)
"""


class Windows(unittest.TestCase):
    def test_phase_windows_in_epoch_seconds(self):
        w = REP.windows(SEG)
        self.assertAlmostEqual(w["export"][0], T0, places=5)
        self.assertAlmostEqual(w["export"][1] - T0, 1.06, places=5)
        for name, (a, b) in {"setup": (0, 0.5), "seam": (0.05, 0.45), "raycast": (0.10, 0.30),
                             "layers": (0.5, 1.0), "finalize": (1.02, 1.05)}.items():
            self.assertAlmostEqual(w[name][0] - T0, a, places=5, msg=name)
            self.assertAlmostEqual(w[name][1] - T0, b, places=5, msg=name)

    def test_debug_log_has_no_layer_windows(self):
        w = REP.windows([l for l in SEG if "Exported layer" not in l])
        self.assertNotIn("layers", w)
        self.assertNotIn("setup", w)
        self.assertIn("seam", w)

    def test_time_argument_has_microseconds(self):
        self.assertEqual(REP.time_arg((1766372400.5, 1766372401.25)), "1766372400.500000,1766372401.250000")


class Parse(unittest.TestCase):
    def test_flat_self_report(self):
        rows = REP.parse_report(FLAT)
        self.assertEqual(rows[0], {"pct": 46.88, "sym": "bool Slic3r::AABBTreeIndirect::detail::intersect_ray_recursive_first_hit<A, B>(C const&)"})
        self.assertEqual([r["pct"] for r in rows], [46.88, 3.5, 0.9])

    def test_trailing_dash_columns_of_a_time_window_are_dropped(self):
        # perf report --time adds two empty columns ("-") after the symbol
        text = "     9.92%  [.] Slic3r::inner_offset(std::vector<Slic3r::ExPolygon> const&, double)          -      -     \n"
        self.assertEqual(REP.parse_report(text)[0]["sym"], "Slic3r::inner_offset(std::vector<Slic3r::ExPolygon> const&, double)")
        self.assertEqual(REP.parse_report("     1.00%  [.] Slic3r::Point::operator-(Slic3r::Point const&)\n")[0]["sym"],
                         "Slic3r::Point::operator-(Slic3r::Point const&)")

    def test_very_long_symbol_lines_parse_fast(self):
        # Orca's export reports hold template names of 18 000 characters
        import time
        sym = "tbb::start_for<" + "Slic3r::X<int, " * 1500 + ">(A)"
        t = time.time()
        # perf pads every line to the longest symbol, so short ones end in ~18 000 spaces
        pad = " " * 18000
        rows = REP.parse_report(f"    65.72%     0.00%  [.] {sym}   -      -   \n" * 10
                                + f"     1.00%     1.00%  [.] Slic3r::f(){pad}-      -   \n" * 10)
        self.assertLess(time.time() - t, 1.0)
        self.assertEqual(rows[0]["sym"], sym)
        self.assertEqual(rows[-1]["sym"], "Slic3r::f()")

    def test_clip_cuts_every_line_for_the_saved_reports(self):
        self.assertEqual(REP.clip("ab\n" + "x" * 500 + "\n", 400), "ab\n" + "x" * 400 + "\n")

    def test_children_report_keeps_both_columns(self):
        rows = REP.parse_report(CHILDREN)
        self.assertEqual(rows[1], {"pct": 8.63, "self": 0.03,
                                   "sym": "Slic3r::AvoidCrossingPerimeters::travel_to(Slic3r::GCode const&, Slic3r::Point const&, bool*)"})

    def test_short_name_drops_arguments_and_templates(self):
        self.assertEqual(REP.short("bool Slic3r::AABBTreeIndirect::detail::intersect_ray_recursive_first_hit<A, B<C>>(C const&)"),
                         "Slic3r::AABBTreeIndirect::detail::intersect_ray_recursive_first_hit")
        self.assertEqual(REP.short("Slic3r::GCode::extrude_perimeters[abi:cxx11](Slic3r::Print const&)"),
                         "Slic3r::GCode::extrude_perimeters")
        self.assertEqual(REP.short("tbb::detail::d1::start_for<X, Slic3r::SeamPlacerImpl::raycast_visibility(A)::$_0>::run(B)"),
                         "tbb::detail::d1::start_for::run")
        self.assertEqual(REP.short("0xffffffffb1a0f3c2"), "0xffffffffb1a0f3c2")
        self.assertEqual(REP.short("Slic3r::CoolingBuffer::parse_layer_gcode(std::string const&, std::vector<float>&) const"),
                         "Slic3r::CoolingBuffer::parse_layer_gcode")
        self.assertEqual(REP.short("Slic3r::FirstIntersectionVisitor::operator()(long, long)"),
                         "Slic3r::FirstIntersectionVisitor::operator()")
        self.assertEqual(REP.short("std::enable_if<X, double>::type Slic3r::foo<A>(B) const"), "Slic3r::foo")
        self.assertEqual(REP.short("Slic3r::(anonymous namespace)::GCodeFileWriter::append(char const*)"),
                         "Slic3r::{anon}::GCodeFileWriter::append")


class Aggregate(unittest.TestCase):
    def run_(self, model, rep, pcts):
        return {"variant": "base", "model": model, "slicer": "orca", "rep": rep, "mode": "gcode",
                "phases": {"layers": {"window_ms": 500, "cpu_ms": 1000,
                                      "children": [{"pct": p, "self": 0.0, "sym": s} for s, p in pcts]}}}

    def test_median_share_per_model_phase_and_function(self):
        runs = [self.run_("medium", 1, [("Slic3r::A::f(int)", 20.0), ("Slic3r::B::g()", 5.0)]),
                self.run_("medium", 2, [("Slic3r::A::f(int)", 10.0)]),
                self.run_("medium", 3, [("Slic3r::A::f(int)", 30.0), ("Slic3r::B::g()", 7.0)]),
                self.run_("large", 1, [("Slic3r::A::f(int)", 50.0)])]
        agg = REP.aggregate(runs, "children")
        self.assertEqual(agg[("medium", "layers")]["Slic3r::A::f"], {"median_pct": 20.0, "runs": 3})
        # a function under the report's percent limit in a run counts as 0 there
        self.assertEqual(agg[("medium", "layers")]["Slic3r::B::g"], {"median_pct": 5.0, "runs": 2})
        self.assertEqual(agg[("large", "layers")]["Slic3r::A::f"]["median_pct"], 50.0)


class MakeSymfs(unittest.TestCase):
    def test_only_the_merged_app_binary_no_library_links(self):
        # Links to the app's lib/ and the runtime's /usr broke perf's DWARF unwinding (callers of
        # GCode::process_layer vanished from every children report), so symfs holds the binary alone.
        with tempfile.TemporaryDirectory() as d:
            bin_ = Path(d) / "bin"
            bin_.mkdir()
            (bin_ / "flatpak").write_text('#!/bin/bash\nif [ "$1" = info ] && [ "$2" = --show-runtime ]; then echo rt/x/50; '
                                          f'else echo "{d}/$3"; fi\n')
            (bin_ / "eu-unstrip").write_text('#!/bin/bash\necho "$@" > "$(dirname "$0")/unstrip-args"; touch "$2"\n')
            for f in bin_.iterdir():
                f.chmod(0o755)
            old = os.environ["PATH"]
            os.environ["PATH"] = f"{bin_}:{old}"
            try:
                REP.make_symfs(Path(d) / "symfs", "orca")
            finally:
                os.environ["PATH"] = old
            symfs = Path(d) / "symfs"
            self.assertTrue((symfs / "app/bin/orca-slicer").is_file())
            self.assertEqual(sorted(p.relative_to(symfs).as_posix() for p in symfs.rglob("*")),
                             ["app", "app/bin", "app/bin/orca-slicer"])
            args = (bin_ / "unstrip-args").read_text().split()
            self.assertEqual(args[2:], [f"{d}/com.orcaslicer.OrcaSlicer/files/bin/orca-slicer",
                                        f"{d}/com.orcaslicer.OrcaSlicer.Debug/files/bin/orca-slicer.debug"])


class Cli(unittest.TestCase):
    def test_reaggregate_rewrites_the_median_without_running_perf(self):
        with tempfile.TemporaryDirectory() as d:
            out = Path(d) / "out"
            out.mkdir()
            run = Aggregate.run_(None, "medium", 1, [("Slic3r::A::f(int)", 20.0)])
            (out / "perf-summary.json").write_text(json.dumps({"freq": 999, "runs": [run]}))
            # the saved text report wins over the summary's copy: B is in the report only
            (out / "base-medium-orca-1-gcode.layers.children.txt").write_text(
                "    20.00%     1.00%  [.] Slic3r::A::f(int)\n     9.00%     0.10%  [.] Slic3r::B::g()\n")
            old = os.environ.get("PERF")
            os.environ["PERF"] = "/nonexistent/perf"  # any perf call would fail
            try:
                import contextlib, io
                with contextlib.redirect_stdout(io.StringIO()):
                    self.assertEqual(REP.main([d, "--symfs", d, "--out", str(out), "--reaggregate"]), 0)
            finally:
                os.environ.pop("PERF") if old is None else os.environ.__setitem__("PERF", old)
            summary = json.loads((out / "perf-summary.json").read_text())
            self.assertEqual(summary["median"]["children"]["medium layers"]["Slic3r::A::f"]["median_pct"], 20.0)
            self.assertEqual(summary["median"]["children"]["medium layers"]["Slic3r::B::g"]["median_pct"], 9.0)

    def test_writes_reports_per_phase_and_a_summary(self):
        with tempfile.TemporaryDirectory() as d:
            w = Path(d) / "base"
            (w / "logs").mkdir(parents=True)
            (w / "logs" / "medium-orca-1-orca.log").write_text("\n".join(SEG[:1] + SEG[-1:] + SEG) + "\n")  # first, then gcode
            (w / "logs" / "medium-orca-1-gcode.perf.data").write_text("")
            (w / "gui-runs.jsonl").write_text("".join(json.dumps(r) + "\n" for r in (
                {"model": "medium", "slicer": "orca", "rep": 1, "mode": "first", "rc": 0},
                {"model": "medium", "slicer": "orca", "rep": 1, "mode": "gcode", "rc": 0,
                 "perf_data": "medium-orca-1-gcode.perf.data", "perf_rc": 0, "perf_clock_offset": 1000.0})))
            stub = Path(d) / "perf"  # report: FLAT or CHILDREN; script: one line per sample
            stub.write_text('#!/bin/bash\necho "$@" >> "$(dirname "$0")/calls"\n'
                            f'if [ "$1" = script ]; then printf "1\\n2\\n3\\n4\\n"; exit 0; fi\n'
                            f'if [[ " $* " == *" --children "* ]]; then cat <<"X"\n{CHILDREN}X\nelse cat <<"X"\n{FLAT}X\nfi\n')
            stub.chmod(0o755)
            out = Path(d) / "out"
            env = dict(os.environ, PERF=str(stub))
            old = os.environ.copy()
            os.environ.update(env)
            try:
                import contextlib, io
                buf = io.StringIO()
                with contextlib.redirect_stdout(buf):
                    rc = REP.main([d, "--symfs", str(Path(d) / "symfs"), "--out", str(out)])
            finally:
                os.environ.clear()
                os.environ.update(old)
            self.assertEqual(rc, 0)
            self.assertTrue(buf.getvalue().rstrip().endswith("perf-report: OK"))
            self.assertTrue((out / "base-medium-orca-1-gcode.layers.self.txt").is_file())
            self.assertTrue((out / "base-medium-orca-1-gcode.layers.children.txt").is_file())
            summary = json.loads((out / "perf-summary.json").read_text())
            run = summary["runs"][0]
            self.assertEqual((run["variant"], run["model"], run["rep"], run["mode"]), ("base", "medium", 1, "gcode"))
            self.assertEqual(run["phases"]["layers"]["window_ms"], 500)
            self.assertEqual(run["phases"]["layers"]["samples"], 4)
            self.assertEqual(run["phases"]["layers"]["self"][0]["pct"], 46.88)
            self.assertIn("medium layers", summary["median"]["children"])
            calls = (Path(d) / "calls").read_text()
            self.assertIn("--symfs " + str(Path(d) / "symfs"), calls)
            a, b = REP.windows(SEG)["layers"]  # log wall clock -> perf's monotonic clock
            self.assertIn("--time " + REP.time_arg((a - 1000.0, b - 1000.0)), calls)

    def test_run_without_its_export_in_the_log_fails(self):
        with tempfile.TemporaryDirectory() as d:
            w = Path(d) / "base"
            (w / "logs").mkdir(parents=True)
            (w / "logs" / "medium-orca-1-orca.log").write_text("\n".join(SEG) + "\n")  # first only
            (w / "gui-runs.jsonl").write_text(json.dumps({"model": "medium", "slicer": "orca", "rep": 1, "mode": "first", "rc": 0}) + "\n"
                                              + json.dumps({"model": "medium", "slicer": "orca", "rep": 1, "mode": "gcode", "rc": 0,
                                                            "perf_data": "medium-orca-1-gcode.perf.data", "perf_rc": 0}) + "\n")
            with self.assertRaises(SystemExit) as e:
                REP.main([d, "--symfs", d, "--out", str(Path(d) / "out")])
            self.assertIn("medium-orca-1-gcode", str(e.exception))


if __name__ == "__main__":
    unittest.main()
